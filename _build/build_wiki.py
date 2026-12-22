"""Build the SRCI wiki from the PLC library and the hand-written texts.

    python _build/build_wiki.py --library ../SRCI_CLIENT_PLC_DEV/client/RobotLibrary.xml           # write the wiki
    python _build/build_wiki.py --library ../SRCI_CLIENT_PLC_DEV/client/RobotLibrary.xml --check   # exit 1 if out of date

Sources
  RobotLibrary.xml      interfaces, data types, defaults, comments (PLCopen XML of the library)
  _build/data/spec.json profiles, M/O of the parameters and command types of the specification
  _src/pages/*.md.tpl       hand-written pages (concepts, getting started, ...), copied with placeholders
  _src/fb/<FB>.md.tpl       hand-written part of a function block page: text above the line
                        `<!-- parameters -->` comes before the parameter tables, the rest after them
  _src/timing/*.json    signal-time diagrams (format: see svg.timing)
  _src/summaries.json   short description of every function block (own words)
  _src/functions.json   descriptions of the library functions that are not described by their name

Placeholders in hand-written text
  {{timing NAME}}       signal-time diagram _src/timing/NAME.json -> images/timing/NAME.svg
  {{figure NAME}}       drawing figures.NAME() -> images/figures/NAME.svg
  {{fb NAME}}           link to a function block page
  {{type NAME}}         link to the page of a data type
  {{version}}           "specification V1.5.9" (the version of the SRCI specification)
  {{libversion}}        version of the PLC library, e.g. 1.5.8.0 (from PLCLibraryVersion)
  {{clientversion}}     version of the Python client generated from it, e.g. 1.5.8
  {{cppversion}}        current release of the C++ client (CPP_VERSION below)
  {{constants GVL}}     table of a global variable list of the library (constants, library parameters)
  {{functions FOLDER}}  table of the library functions of a folder (Check, Common, Convert, String, Swap)
  {{errors KIND R...}}  table of the error / warning / info IDs (KIND error|warning|info) whose code
                        starts with one of the hex prefixes R (e.g. 8D), or "low" for codes below 16#100
  <!-- st INSTANCE -->   ST example of the block of the page (only in _src/fb): declaration,
  ...                   central call and a step chain that starts the block correctly; the lines
  <!-- done -->         before <!-- done --> set the parameters, the lines after it run on Done
  ...                   (Execute blocks) or while the block works (Enable blocks)
  <!-- /st -->

Everything in the wiki root except _build/, _src/ and .git is generated; hand-written text only
lives in _src/. The sources end with .md.tpl, so that the GitHub wiki does not show them as pages.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import figures  # noqa: E402
import svg  # noqa: E402
from library import DataType, Library, Pou, Var  # noqa: E402

SPEC_VERSION = "1.5.9"
CPP_VERSION = "1.5.8"  # C++ client: library version + own fourth digit; update with each C++ release
ELEMENTARY = {
    "BOOL", "BYTE", "WORD", "DWORD", "LWORD", "SINT", "USINT", "INT", "UINT", "DINT", "UDINT", "LINT", "ULINT",
    "REAL", "LREAL", "TIME", "LTIME", "DATE", "TOD", "DT", "STRING", "WSTRING",
}  # fmt: skip
GROUP_TITLES = {
    "General": "General",
    "BasicMove": "Basic move",
    "AdvancedMove": "Advanced move",
    "Read": "Read",
    "Write": "Write",
    "Trigger": "Trigger",
    "Calculation": "Calculation",
    "Additional": "Additional",
    "WorkAreas": "Work areas",
    "Spline": "Spline",
    "SuperImposing": "Superimposing",
    "SearchHardstop": "Search hard stop",
    "ConveyorTracking": "Conveyor tracking",
    "ForceControl": "Force control",
}
# data type categories (third folder level of the library), in sidebar order; None = internal
STRUCT_CATEGORIES = {
    "Cartesian": "Cartesian positions and forces",
    "Joint": "Joint positions and currents",
    "Axis": "Axes",
    "Dynamics": "Dynamics",
    "Data": "Tool, frame, load and other data",
    "Common": "Common",
    "DatenAndTime": "Date and time",
    "Miscellaneous": "Miscellaneous",
    "AxesGroup": "Axes group (internal)",
    "Telegram": "Telegram (internal)",
}
ENUM_CATEGORIES = {
    "Mode": "Modes",
    "State": "States",
    "Type": "Types",
    "Flag": "Sequence flag",
    "Level": "Levels",
    "ArmConfig": "Arm configuration",
    "Events": "Error, warning and info IDs",
    "Miscellaneous": "Miscellaneous",
}
SKIP_FB = re.compile(r"_ToDo$|[^B]$")  # placeholders and blocks without the FB suffix


def wiki_link(page: str, text: str | None = None, anchor: str = "") -> str:
    return f"[{text or page}]({page}{'#' + anchor if anchor else ''})"


def clean(text: str) -> str:
    """Library comment without notes about fixes of the library (ST-FIX ...)."""
    text = re.sub(r"\(?ST-FIX F\d+[^)\n]*\)?", "", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def cell(text: str) -> str:
    """Text for a Markdown table cell: one line, bullets as line breaks."""
    t = text.replace("|", "\\|").replace("[", "\\[").replace("<", "&lt;").replace(">", "&gt;").strip()
    t = re.sub(r"\n\s*[•\-]\s*", "<br>• ", t)
    t = re.sub(r"\s*\n\s*", " ", t)
    return t


# Column widths: GitHub ignores CSS in wiki pages (and shrinks images in narrow cells), so every
# column header carries a row of non-breaking spaces that sets the minimum width of the column.
# All tables of one page use the same count per column title, so columns with the same title
# line up from table to table; the description takes the rest of the page width.
NBSP_PX = 4.4  # width of a non-breaking space in the wiki font (16 px)
PAGE_WIDTH = 740  # px of cell content (page width minus cell padding) for a four-column table


def _font(name: str, size: float) -> "ImageFont.FreeTypeFont | None":
    for folder in ("/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts"):
        try:
            return ImageFont.truetype(f"{folder}/{name}", size)  # type: ignore[no-any-return]
        except (OSError, NameError):
            continue
    return None


try:
    from PIL import ImageFont

    FONTS = {
        "text": _font("LiberationSans-Regular.ttf", 16) or _font("arial.ttf", 16),
        "bold": _font("LiberationSans-Bold.ttf", 16) or _font("arialbd.ttf", 16),
        "code": _font("DejaVuSansMono.ttf", 13.6) or _font("consola.ttf", 13.6),
    }
except ImportError:  # without Pillow: average character widths
    FONTS = {}


def text_px(md: str) -> float:
    """Width of one line of a table cell in the wiki font (Arial metrics, a little generous)."""
    width = 0.0
    for part in re.split(r"(`[^`]*`|\*\*[^*]*\*\*)", md):
        if not part:
            continue
        if part.startswith("`"):
            kind, text, extra = "code", part.strip("`"), 11.0
        elif part.startswith("**"):
            kind, text, extra = "bold", plain(part), 0.0
        else:
            kind, text, extra = "text", plain(part), 0.0
        font = FONTS.get(kind)
        size = font.getlength(text) if font else len(text) * {"code": 8.2, "bold": 9.4, "text": 8.6}[kind]
        width += size * 1.10 + extra
    return width


def plain(md: str) -> str:
    """Visible text of a Markdown cell (for width estimates)."""
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    t = re.sub(r"<[^>]+>|[*`]|\\", "", t).replace("&nbsp;", " ")
    return t


def header(title: str, width: float) -> str:
    """Column title padded with non-breaking spaces on both sides of its longest line, so that the
    column gets its width without an extra (empty) header line."""
    # The padding made the columns too wide in the narrow wiki content area (next to the sidebar),
    # so the description got squeezed. The browser's own table layout does better: one-line titles
    # without padding.
    return title.replace("<br>", " ")


def md_html(md: str) -> str:
    """Inline Markdown of a table cell as HTML (Markdown is not parsed inside an HTML table)."""
    codes: list[str] = []

    def keep(m: re.Match[str]) -> str:
        codes.append(m.group(1))
        return f"\x01{len(codes) - 1}\x01"

    s = re.sub(r"`([^`]*)`", keep, md)
    s = re.sub(r"(?<!\\)\[([^\]]*)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    s = s.replace("\\|", "|").replace("\\[", "&#91;")
    return re.sub(
        "\x01(\\d+)\x01", lambda m: "<code>" + codes[int(m.group(1))].replace("<", "&lt;").replace(">", "&gt;") + "</code>", s
    )


def html_table(cols: list[tuple[str, int | None]], rows: list[list[str]]) -> list[str]:
    """A table with fixed widths of the columns (all but the last), so that all tables of a kind
    line up on every page. GitHub keeps the width attribute of table cells, but not CSS; the
    last column takes the rest of the page."""
    # the last column gets the rest of the wiki content width (881 px at a 1280 px window, minus
    # 26 px padding per cell), so that also short tables span the whole width; on a smaller window
    # the browser shrinks the columns
    rest = max(160, 870 - sum(w or 0 for _, w in cols) - 27 * len(cols))
    cols = [(t, w if w else rest) for t, w in cols]
    head = "".join(f'<th width="{w}">{t}</th>' for t, w in cols)
    out = ["<table>", f"<tr>{head}</tr>"]
    narrow = [w <= 50 for _, w in cols]  # short columns (M/O) centered
    out += [
        "<tr>" + "".join(f'<td align="center">{md_html(c)}</td>' if n else f"<td>{md_html(c)}</td>" for c, n in zip(r, narrow)) + "</tr>"
        for r in rows
    ]
    return [*out, "</table>"]


class Columns:
    """Widths of the columns of all tables of one page."""

    def __init__(self) -> None:
        self.max: dict[str, float] = {}

    def see(self, col: str, md: str, cap: float = 1e9) -> None:
        # the longest line as the browser would show it without wrapping: then only the
        # description column has room to grow, and the other columns keep the same width
        w = min(cap, max((text_px(line) for line in md.split("<br>")), default=0.0))
        self.max[col] = max(self.max.get(col, 0.0), w)

    def widths(self, cols: list[str]) -> dict[str, float]:
        out = {c: max(self.max.get(c, 0.0), 40.0) for c in cols if c != "description"}
        if "mo" in out:
            out["mo"] = 36.0
        if "description" in cols:
            out["description"] = max(180.0, PAGE_WIDTH - sum(out.values()))
        return out


class Wiki:
    def __init__(self, library: Library, out: Path) -> None:
        self.lib = library
        self.out = out
        self.spec = json.loads((HERE / "data" / "spec.json").read_text(encoding="utf-8"))
        self.fbs = [p for p in library.function_blocks() if not SKIP_FB.search(p.name)]
        self.fb_page = {p.name: f"FunctionBlocks-{p.folder[2]}-{p.name}" for p in self.fbs}
        self.profile_of: dict[str, str] = {}
        for profile, names in self.spec["profiles"].items():
            for n in names:
                self.profile_of[n.lower()] = profile
        # data types: own page (Structures/Enumerations folders) or shown on the FB page
        self.type_page: dict[str, str] = {}
        self.local_types: dict[str, str] = {}  # type -> FB page that shows it
        for t in library.types.values():
            if t.folder[:2] == ("Library", "Enumerations") or t.kind == "enum":
                self.type_page[t.name] = f"Enumerations-{t.name}"
            elif t.folder[:2] == ("Library", "Structures") and "_internal" not in t.folder:
                self.type_page[t.name] = f"Structures-{t.name}"
        for fb in self.fbs:
            for v in library.interface(fb.name):
                if v.name in ("ParCmd", "OutCmd") and v.type in library.types:
                    self.local_types[v.type] = self.fb_page[fb.name]
        # navigation groups: page -> (index page, index title, group page, group title, member pages)
        self.fb_groups: dict[str, list[Pou]] = {}
        for fb in self.fbs:
            self.fb_groups.setdefault(fb.folder[2], []).append(fb)
        self.type_groups: dict[tuple[str, str], list[DataType]] = {}
        for t in sorted(library.types.values(), key=lambda t: t.name.lower()):
            page = self.type_page.get(t.name, "")
            if not page:
                continue
            kind = page.split("-")[0]
            cats = STRUCT_CATEGORIES if kind == "Structures" else ENUM_CATEGORIES
            cat = t.folder[2] if len(t.folder) > 2 and t.folder[2] in cats else "Miscellaneous"
            self.type_groups.setdefault((kind, cat), []).append(t)
        self.nav: dict[str, tuple[str, str, str, str, list[tuple[str, str]]]] = {}
        for g, fbs in self.fb_groups.items():
            members = [(fb.name, self.fb_page[fb.name]) for fb in fbs]
            for _, p in members:
                self.nav[p] = ("Reference-FunctionBlocks", "Function blocks", self.fb_group_page(g),
                               GROUP_TITLES.get(g, g), members)  # fmt: skip
        for (kind, cat), types in self.type_groups.items():
            members = [(t.name, self.type_page[t.name]) for t in types]
            cats = STRUCT_CATEGORIES if kind == "Structures" else ENUM_CATEGORIES
            for _, p in members:
                self.nav[p] = (f"Reference-{kind}", kind, self.type_group_page(kind, cat), cats[cat], members)
        self.written: set[Path] = set()
        self.version = library.version()
        self.summaries = json.loads((ROOT / "_src" / "summaries.json").read_text(encoding="utf-8"))
        self.remedies = json.loads((ROOT / "_src" / "remedies.json").read_text(encoding="utf-8"))
        self.function_docs = json.loads((ROOT / "_src" / "functions.json").read_text(encoding="utf-8"))
        self.problems: list[str] = [f"{fb.name}: no short description in _src/summaries.json" for fb in self.fbs if fb.name not in self.summaries]

    @staticmethod
    def fb_group_page(group: str) -> str:
        return f"FunctionBlocks-{group}"

    @staticmethod
    def type_group_page(kind: str, cat: str) -> str:
        return f"{kind}-Group-{cat}"

    def nav_top(self, page: str) -> list[str]:
        """Breadcrumb and previous/next page at the top of a generated page."""
        if page not in self.nav:
            return []
        index, index_title, group, group_title, members = self.nav[page]
        i = [p for _, p in members].index(page)
        parts = [f"[{index_title}]({index}) › [{group_title}]({group})"]
        if i > 0:
            parts.append(f"← [{members[i - 1][0]}]({members[i - 1][1]})")
        if i < len(members) - 1:
            parts.append(f"[{members[i + 1][0]}]({members[i + 1][1]}) →")
        return [" · ".join(parts), ""]

    def nav_bottom(self, page: str) -> list[str]:
        """All pages of the same group, the current one in bold."""
        if page not in self.nav:
            return []
        _, _, group, group_title, members = self.nav[page]
        links = [f"**{n}**" if p == page else f"[{n}]({p})" for n, p in members]
        return ["---", "", f"**More in [{group_title}]({group}):** " + " · ".join(links), ""]

    # ------------------------------------------------------------ helpers

    def write(self, rel: str, text: str) -> None:
        path = self.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        self.written.add(path)

    def spec_name(self, fb: str) -> str:
        return re.sub(r"^MC_|FB$", "", fb)

    def summary(self, fb: Pou) -> str:
        """Short description in own words (_src/summaries.json), else the comment of the library."""
        return self.summaries.get(fb.name) or fb.doc.strip()

    def profile(self, fb: str) -> str:
        return self.profile_of.get(self.spec_name(fb).lower(), "")

    def type_link(self, t: str) -> str:
        base = re.sub(r"^(ARRAY\[.*?\] OF |POINTER TO |REFERENCE TO )", "", t)
        base_name = re.sub(r"\(.*\)$", "", base)
        prefix = svg.short_type(t[: len(t) - len(base)])
        if prefix.startswith("ARRAY"):
            prefix = prefix.rstrip() + "<br>"  # element type on its own line: narrower column
        shown = svg.short_type(t)
        if base_name in self.type_page:
            return f"{prefix}[{svg.short_type(base)}]({self.type_page[base_name]})"
        if base_name in self.local_types:
            return f"{prefix}[{base}]({self.local_types[base_name]}#{base.lower()})"
        if base_name.upper() in ELEMENTARY:
            # STRING(RobotLibraryConstants.X): the constant is fixed, show its value
            m = re.fullmatch(r"(\w+)\(RobotLibraryConstants\.(\w+)\)", base)
            value = self.lib.constant("RobotLibraryConstants", m.group(2)) if m else ""
            shown_base = f"{m.group(1)}({value})" if m and value else svg.short_type(base)
            return f"{prefix}[{shown_base}](Reference-ElementaryDataTypes)"
        return f"`{shown}`"

    def start_value(self, v: Var, value: str) -> str:
        """A value set in FB_init; enumeration values without their type prefix like declared defaults."""
        t = self.lib.types.get(v.type)
        if t is not None and t.kind in ("enum", "alias") and "." in value:
            return value.rsplit(".", 1)[1]
        return value

    def default(self, v: Var) -> str:
        if v.init:
            init = v.init.replace("RobotLibraryConstants.", "")
            # enumeration values without their type prefix (TurnModeEnum.FREE -> FREE), also in structures
            init = re.sub(r"\b(\w+)\.(\w+)\b", lambda m: m.group(2) if m.group(1) in self.lib.types else m.group(0), init)
            return f"`{init}`"
        t = self.lib.types.get(v.type)
        if t is not None and t.kind == "enum" and t.values:
            zero = next((e for e in t.values if e.value.strip() == "0"), t.values[0])
            return f"`{zero.name}`&nbsp;¹"
        return ""

    def mo_map(self, fb: str) -> dict[str, str]:
        iface = self.spec["interfaces"].get(self.spec_name(fb)) or self.spec["interfaces"].get(
            self.spec_name(fb).replace("Tcp", "TCP"), {}
        )
        return {n: mo for n, _, mo in iface.get("inputs", []) + iface.get("outputs", [])}

    def expand(self, text: str) -> str:
        def repl(m: re.Match[str]) -> str:
            kind, arg = m.group(1), m.group(2).strip()
            if kind == "timing":
                src = ROOT / "_src" / "timing" / f"{arg}.json"
                self.write(f"images/timing/{arg}.svg", svg.timing_file(src))
                spec = json.loads(src.read_text(encoding="utf-8"))
                return f"![{spec.get('title', arg)}](images/timing/{arg}.svg)"
            if kind == "figure":
                drawing = getattr(figures, arg)()
                self.write(f"images/figures/{arg}.svg", drawing)
                return f"![{arg}](images/figures/{arg}.svg)"
            if kind == "fb":
                return wiki_link(self.fb_page[arg], arg)
            if kind == "type":
                return self.type_link(arg)
            if kind == "profiles":
                return self.profile_tables()
            if kind == "version":
                return f"specification V{SPEC_VERSION}"
            if kind == "libversion":  # RobotLibrary 1.5.8.0
                return f"{self.lib.version()}.0"
            if kind == "cppversion":
                return CPP_VERSION
            if kind == "clientversion":  # srci-client 1.5.8: the version of the library it is generated from
                return self.lib.version()
            if kind == "constants":
                return self.constants_table(arg)
            if kind == "functions":
                return self.functions_table(arg)
            if kind == "errors":
                return self.errors_table(*arg.split())
            raise ValueError(f"unknown placeholder {m.group(0)}")

        return re.sub(r"\{\{(timing|figure|fb|type|version|libversion|clientversion|cppversion|profiles|constants|functions|errors)\s*([^}]*)\}\}", repl, text)

    def profile_tables(self) -> str:
        by_spec = {self.spec_name(fb.name).lower(): fb for fb in self.fbs}
        by_spec.setdefault("softswitchtcp", next((f for f in self.fbs if f.name == "MC_SoftSwitchTcpFB"), None))
        tables: list[tuple[str, list[tuple[str, str, str]]]] = []
        cols = Columns()
        for profile, names in self.spec["profiles"].items():
            rows = []
            for n in names:
                fb = by_spec.get(n.lower())
                block = f"[{fb.name}]({self.fb_page[fb.name]})" if fb else "*not in the library yet*"
                rows.append((n, block, cell(self.summary(fb)) if fb else ""))
                cols.see("function", n)
                cols.see("block", block)
            tables.append((profile, rows))
        w = cols.widths(["function", "block", "description"])
        out: list[str] = []
        for profile, rows in tables:
            out += [
                f'<a id="{profile.lower()}"></a>',
                "",
                f"## {profile}",
                "",
                *html_table([("Function", 220), ("Block", 260), ("Description", None)], [list(r) for r in rows]),
                "",
            ]
        return "\n".join(out)

    # ------------------------------------------------------------ reference tables (constants, functions, IDs)

    def constants_table(self, gvl: str) -> str:
        g = self.lib.gvls[gvl]
        rows = []
        cols = Columns()
        for v in g.vars:
            value = f"`{v.init.replace('RobotLibraryConstants.', '')}`" if v.init else ""
            row = {"name": f"**{v.name}**", "type": self.type_link(v.type), "value": value, "description": cell(clean(v.doc))}
            cols.see("name", row["name"])
            cols.see("type", row["type"])
            cols.see("value", row["value"], cap=260)
            rows.append(row)
        w = cols.widths(["name", "type", "value", "description"])
        head = [("Name", 260), ("Type", 150), ("Value", 150), ("Description", None)]
        return "\n".join(html_table(head, [[r["name"], r["type"], r["value"], r["description"]] for r in rows]))

    def function_doc(self, f: Pou) -> str:
        if f.name in self.function_docs:
            return self.function_docs[f.name]
        args = [v for v in f.own if v.section == "input"]
        if f.name.endswith("_TO_STRING") and args:
            t = args[0].type
            link = self.type_link(t) if t in self.type_page or t in self.lib.types else f"`{t}`"
            return f"The value of {link} as text, e.g. `NAME (0)`."
        m = re.fullmatch(r"Is(\w+)Equal", f.name)
        if m and args:
            return f"TRUE if both {self.type_link(args[0].type)} values are equal; with `IgnoreTimestamp` the time stamps are not compared."
        if f.name.startswith("Swap") and args:
            return f"The {self.type_link(args[0].type)} value with its byte order reversed (telegram byte order)."
        return cell(clean(f.doc))

    def functions_table(self, folder: str) -> str:
        fns = sorted(
            (p for p in self.lib.pous.values() if p.kind == "function" and p.folder[:3] == ("Library", "Functions", folder)),
            key=lambda p: p.name.lower(),
        )
        rows = []
        cols = Columns()
        for f in fns:
            args = ", ".join(f"{v.name}: {svg.short_type(v.type)}" for v in f.own if v.section in ("input", "inout"))
            sig = f"`{f.name}({args})`" + (f"<br>→ {self.type_link(f.return_type)}" if f.return_type else "")
            row = {"function": sig, "description": self.function_doc(f)}
            cols.see("function", sig, cap=380)
            rows.append(row)
            if not row["description"]:
                self.problems.append(f"{f.name}: function without description (_src/functions.json)")
        w = cols.widths(["function", "description"])
        return "\n".join(html_table([("Function", 380), ("Description", None)], [[r["function"], r["description"]] for r in rows]))

    ID_ENUMS = {"error": "RobotLibraryErrorIdEnum", "warning": "RobotLibraryWarningIdEnum", "info": "RobotLibraryInfoIdEnum"}

    @staticmethod
    def code_value(text: str) -> int:
        t = text.strip()
        return int(t[3:], 16) if t.upper().startswith("16#") else int(t)

    @staticmethod
    def split_id_doc(name: str, doc: str) -> tuple[str, str, str]:
        """(origin, meaning, where) from the comment of an ID in the library."""
        text = doc.replace("\r", "")
        if "corresponding description." in text:  # the first value carries the introduction of the table
            text = text.split("corresponding description.", 1)[1]
        lines = [ln.strip() for ln in text.split("\n") if ln.strip() and ln.strip() not in ("START", "END")]
        lines = [ln for ln in lines if not ln.startswith("ST-FIX") and "-----" not in ln]  # notes, section rulers
        lines = [ln for ln in lines if not re.fullmatch(r"(?i)(client|server) (error|warning|info)ids", ln)]  # table titles
        where = [ln for ln in lines if re.match(r"(Commands?\b|Command \")", ln) or re.search(r"\bcommands\.?$", ln)]
        rest = " ".join(ln for ln in lines if ln not in where)
        m_all = re.search(r"\s+All [Cc]ommands\.?$", rest)
        if m_all:
            rest, where = rest[: m_all.start()], [*where, "all blocks"]
        origin = ""
        m = re.match(r"(Client|Server)\s+(.*)", rest, flags=re.S)
        if m:
            origin, rest = m.group(1), m.group(2)
        rest = re.sub(r"^(Program|Parameter) fault\s*:\s*", "", rest).strip()
        rest = re.sub(r"\s+", " ", rest)
        if not rest:
            words = re.sub(r"^(ERR|ERROR|WARN|INFO)_|_0x[0-9A-F]+$", "", name).replace("_", " ").lower()
            rest = words[:1].upper() + words[1:]
        where_text = " ".join(where)
        where_text = re.sub(r"^Commands using the parameter ", "blocks with ", where_text)
        where_text = re.sub(r"^Commands?:?\s*", "", where_text)
        where_text = re.sub(r"(?i)^all commands\.?$", "all blocks", where_text)
        return origin, rest, where_text

    def remedy_cell(self, name: str) -> str:
        """What to do as table cell: escape the text first, then expand the placeholders (links)."""
        text = self.remedies["codes"].get(name)
        if text is None:
            text = next((r["text"] for r in self.remedies["rules"] if re.search(r["match"], name)), "")
        if not text:
            return ""
        protected = re.sub(r"\{\{[^}]*\}\}", lambda m: m.group(0).replace("[", "\x00"), text)
        out = cell(protected).replace("\x00", "[")
        out = re.sub(r"\\\[([^\]]*)\]\(([^)]+)\)", r"[\1](\2)", out)  # Markdown links of the text stay links
        return self.expand(out)

    def remedy(self, name: str) -> str:
        """What to do for an ID (_src/remedies.json): by name, else the first matching rule."""
        text = self.remedies["codes"].get(name)
        if text is None:
            text = next((r["text"] for r in self.remedies["rules"] if re.search(r["match"], name)), "")
        return self.expand(text) if text else ""

    KIND_TITLES = {"error": "Error", "warning": "Warning", "info": "Info"}

    def fb_ids(self, fb: Pou, params: set[str]) -> list[tuple[int, str, str, str, str]]:
        """IDs that the library names for this block: (code, kind, shown code, name, meaning).

        An ID belongs to a block when its comment names the command of the block ("MoveLinear-
        Absolute"), a parameter of its ParCmd ("blocks with ToolNo") or, for motion blocks, the
        motion commands. IDs of all blocks are listed on the page Error IDs only.
        """
        cmd = self.spec_name(fb.name)
        motion = fb.name.startswith("MC_Move")
        found = []
        for kind, enum_name in self.ID_ENUMS.items():
            for e in self.lib.types[enum_name].values:
                code = self.code_value(e.value)
                if code == 0:
                    continue
                origin, meaning, where = self.split_id_doc(e.name, e.doc)
                names = set(re.findall(r'"(\w+)"', where))
                hit = (
                    (where.startswith("blocks with ") and names & params)
                    or (not where.startswith("blocks with ") and cmd in names)
                    or (motion and where.lower().startswith("motion commands"))
                )
                if not hit:
                    continue
                hexcode = f"{code:04X}" if code > 0xFF else f"{code:02X}"
                shown = f"16#{hexcode}" if code > 0xFF or e.value.startswith("16#") else str(code)
                found.append((code, kind, shown, e.name, meaning))
        return sorted(found)

    def fb_ids_section(self, fb: Pou, params: set[str]) -> list[str]:
        ids = self.fb_ids(fb, params)
        lines = ["## Errors, warnings and infos", ""]
        if not ids:
            return lines + [
                "This block has no IDs of its own. The IDs that every block can report (axes group not",
                "ready, timeout, refused by the robot, ...) are listed on [Error IDs](Reference-ErrorIDs).",
                "",
            ]
        lines += [
            "IDs that the library or the robot reports especially for this block. The IDs that every",
            "block can report are listed on [Error IDs](Reference-ErrorIDs).",
            "",
        ]
        table = html_table([("Code", 80), ("Meaning", 340), ("What to do", None)], [])[:-1]
        for _, kind, shown, name, meaning in ids:
            todo = self.remedy_cell(name)
            text = f"*{self.KIND_TITLES[kind]}:* " + cell(meaning.rstrip(".") + ".")
            table.append(f'<tr><td rowspan="2">{md_html(f"`{shown}`")}</td>'
                         f'<td colspan="2">{md_html(f"`{name}`")}</td></tr>')  # fmt: skip
            table.append(f"<tr><td>{md_html(text)}</td><td>{md_html(todo)}</td></tr>")
        if len(ids) <= 10:
            return lines + [*table, "</table>", ""]
        kinds = ", ".join(f"{sum(1 for i in ids if i[1] == k)} {self.KIND_TITLES[k].lower()}s"
                          for k in self.KIND_TITLES if any(i[1] == k for i in ids))  # fmt: skip
        return lines + [f"<details><summary>Show the {len(ids)} IDs ({kinds})</summary>", "", *table, "</table>", "",
                        "</details>", ""]  # fmt: skip

    def errors_table(self, kind: str, *ranges: str) -> str:
        enum = self.lib.types[self.ID_ENUMS[kind]]
        rows = []
        for e in enum.values:
            code = self.code_value(e.value)
            if code == 0:
                continue
            hexcode = f"{code:04X}" if code > 0xFF else f"{code:02X}"
            if not any((r == "low" and code <= 0xFF) or (r != "low" and code > 0xFF and hexcode.startswith(r.upper())) for r in ranges):
                continue
            origin, meaning, where = self.split_id_doc(e.name, e.doc)
            shown = f"16#{hexcode}" if code > 0xFF or e.value.startswith("16#") else str(code)
            rows.append((code, shown, e.name, origin, meaning, where))
        rows.sort()
        cols = Columns()
        for _, shown, name, origin, _, _ in rows:
            cols.see("code", f"`{shown}`")
            cols.see("name", f"`{name}`", cap=330)
        with_remedy = kind in ("error", "warning")
        head: list[tuple[str, int | None]] = [("Code", 80), ("Meaning", 340 if with_remedy else None)]
        if with_remedy:
            head.append(("What to do", None))
        table = html_table(head, [])[:-1]  # header row only
        for _, shown, name, origin, meaning, where in rows:
            text = (f"*{origin}:* " if origin else "") + cell(meaning.rstrip(".") + ".")
            if where:
                text += f"<br>*{cell(where)}*"
            cells = [text]
            if with_remedy:
                todo = self.remedy_cell(name)
                if not todo:
                    self.problems.append(f"{name}: no remedy in _src/remedies.json")
                cells.append(todo)
            # the names are up to 78 characters long: they get a line of their own over the text
            # columns, so that the columns keep the same width in every table
            table.append(f'<tr><td rowspan="2">{md_html(f"`{shown}`")}</td>'
                         f'<td colspan="{len(cells)}">{md_html(f"`{name}`")}</td></tr>')  # fmt: skip
            table.append("<tr>" + "".join(f"<td>{md_html(c)}</td>" for c in cells) + "</tr>")
        if not rows:
            self.problems.append(f"{{{{errors {kind} {' '.join(ranges)}}}}}: no IDs in this range")
        return "\n".join([*table, "</table>"])

    # ------------------------------------------------------------ tables

    def var_doc(self, v: Var) -> str:
        t = self.lib.types.get(v.type)
        if v.name == "ParCmd" and t is not None:
            return f"Parameters of the command, see [ParCmd](#{t.name.lower()})"
        if v.name == "OutCmd" and t is not None:
            return f"Results of the command, see [OutCmd](#{t.name.lower()})"
        return cell(v.doc)

    PARAM_COLS = ["name", "type", "mo", "description"]
    # the same widths in every parameter and member table of the wiki (98 % of the names and types fit)
    PARAM_HEAD = [("Name", 180), ("Type = default", 235), ("M/O", 40), ("Description", None)]

    def param_rows(self, vs: list[Var], mo: dict[str, str], defaults: bool = True, member: bool = False) -> list[dict[str, str]]:
        rows = []
        for v in vs:
            m = mo.get(v.name, "")
            d = self.default(v) if defaults else ""
            rows.append(
                {
                    "name": f"**{v.name}**",
                    "mo": m,
                    "type": self.type_link(v.type) + (f"<br>= {d}" if d else ""),
                    "description": cell(v.doc) if member else self.var_doc(v),
                }
            )
        return rows

    def see_rows(self, cols: Columns, rows: list[dict[str, str]]) -> None:
        pass  # fixed widths, nothing to measure

    def table(self, rows: list[dict[str, str]], widths: dict[str, float] | None = None) -> list[str]:
        return html_table(self.PARAM_HEAD, [[r[c] for c in self.PARAM_COLS] for r in rows])

    def member_table(self, t: DataType, mo: dict[str, str] | None = None) -> list[str]:
        return self.table(self.param_rows(self.lib.members(t.name), mo or {}, member=True))

    # ------------------------------------------------------------ signal-time diagrams per block

    STATUS = ["Busy", "Enabled", "CommandBuffered", "ParameterAccepted", "Active", "Initialized",
              "Synchronized", "Valid", "Done"]  # fmt: skip

    @staticmethod
    def _wave(n: int, on: int, off: int | None) -> str:
        """0 before ``on``, 1 from ``on`` to ``off`` (exclusive), 0 after."""
        off = n if off is None else off
        return "".join("1" if on <= i < off else "0" for i in range(n))

    def fb_timing(self, fb: Pou) -> str:
        """Standard case and error case of one block, drawn with its own outputs."""
        name = fb.name
        vs = {v.name for v in self.lib.interface(name) if not v.internal}
        enable = "Enable" in vs
        start = "Enable" if enable else "Execute"
        status = [n for n in self.STATUS if n in vs]
        n = 20
        if enable:
            fall = 15  # falling edge of Enable
            done_at = 11 if "Done" in vs else None
            end = (done_at if done_at else fall + 1)  # outputs of the function end here
            times = {
                "Busy": (1, done_at or fall + 1),
                "Enabled": (2, fall + 1),
                "CommandBuffered": (2, fall + 1),
                "ParameterAccepted": (2, fall + 1),
                "Initialized": (5, fall + 1),
                "Synchronized": (8, fall + 1),
                "Active": (3, end),
                "Valid": (4, end),
                "Done": (done_at or n, fall + 1),
            }
            first = "rising edge: connection to the RC starts" if "Initialized" in vs else "rising edge: command is sent"
            marks = [{"at": 1, "label": first}, {"at": fall, "label": "falling edge: function ends"}]
        else:
            fall = 15  # falling edge of Execute (held until after Done)
            done_at = 11
            times = {
                "Busy": (1, done_at),
                "CommandBuffered": (2, fall + 1),
                "ParameterAccepted": (2, fall + 1),
                "Active": (3, done_at),
                "Valid": (done_at, fall + 1),
                "Done": (done_at, fall + 1),
            }
            marks = [{"at": 1, "label": "rising edge: command is sent"}, {"at": done_at, "label": "command completed"}]
        signals: list[dict[str, object]] = [
            {"name": start, "dir": "in", "wave": self._wave(n, 1, fall)},
            {"section": "outputs"},
        ]
        for s_name in status:
            on, off = times.get(s_name, (n, n))
            signals.append({"name": s_name, "wave": self._wave(n, on, off)})
        signals.append({"name": "Error", "wave": "0" * n})
        kind = "Enable" if enable else "Execute"
        normal = {"title": f"{name}: normal case", "cycles": n, "animate": True, "signals": signals, "marks": marks}

        # error case: the robot controller rejects the command
        err_at, efall = 4, 12
        esignals: list[dict[str, object]] = [
            {"name": start, "dir": "in", "wave": self._wave(n, 1, efall)},
            {"section": "outputs"},
        ]
        for s_name in status:
            if s_name == "Busy":
                wave = self._wave(n, 1, err_at)
            elif s_name in ("Initialized", "Synchronized", "Active", "Valid", "Done", "Enabled"):
                wave = "0" * n
            else:  # CommandBuffered / ParameterAccepted: the command may have been received
                wave = "0" * n
            esignals.append({"name": s_name, "wave": wave})
        esignals.append({"name": "Error", "wave": self._wave(n, err_at, efall)})
        esignals.append({"name": "ErrorID", "wave": "=" + "." * (err_at - 1) + "=" + "." * (efall - err_at - 1) + "=" + "." * (n - efall - 1),
                         "data": ["0", "error code", "0"]})  # fmt: skip
        error = {
            "title": f"{name}: the robot controller rejects the command",
            "cycles": n,
            "animate": True,
            "signals": esignals,
            "marks": [{"at": err_at, "label": "RC answers with an error"}, {"at": efall, "label": f"falling edge of {start} resets Error"}],
        }
        self.write(f"images/timing/fb/{name}.svg", svg.timing(normal))
        self.write(f"images/timing/fb/{name}_error.svg", svg.timing(error))
        if "ProcessingMode" in vs:
            note = (
                "With `ProcessingMode` *continuous* the block behaves like an Enable block while `Execute` "
                "stays TRUE: changed parameters are sent again (`ParameterAccepted`)."
            )
        else:
            note = ""
        lines = [
            "## Signal-time diagrams",
            "",
            f"How the outputs of {name} follow `{start}`. Each column is one cycle; the general rules, "
            "buffering, abort and interruption are explained in "
            f"[Function block behavior](Concepts-FunctionBlockBehavior#{kind.lower()}-behavior).",
            "",
            f"![{name}: normal case](images/timing/fb/{name}.svg)",
            "",
            f"![{name}: error](images/timing/fb/{name}_error.svg)",
            "",
        ]
        if note:
            lines += [note, ""]
        return "\n".join(lines)

    # ------------------------------------------------------------ pages

    def st_example(self, fb: str, inst: str, body: str) -> str:
        """Structured Text example: the block is called centrally in every cycle, the program only
        sets the inputs (Execute / Enable) in a step chain and waits for the result."""
        names = {v.name for v in self.lib.interface(fb) if not v.internal}
        enable = self.lib.behavior(fb) == "Enable"
        start = "Enable" if enable else "Execute"
        par, _, done = body.strip("\n").partition("<!-- done -->")
        par_lines = [ln.strip() for ln in par.strip().splitlines() if ln.strip()]
        done_lines = [ln.strip() for ln in done.strip().splitlines() if ln.strip()]
        w = max(len(inst), len("AxesGroup"), len("Step"))
        ind = lambda lines, n: "".join(" " * n + ln + "\n" for ln in lines)  # noqa: E731

        def aligned(lines: list[str]) -> list[str]:
            rows = [ln.split(":=", 1) for ln in lines]
            w = max((len(a.rstrip()) for a, *_ in rows if _), default=0)
            return [f"{a.rstrip().ljust(w)} := {r[0].strip()}" if (r := rest) else a for a, *rest in rows]

        decl = (
            "VAR_GLOBAL\n"
            f"  {'AxesGroup'.ljust(w)} : AxesGroup;\n"
            f"  {inst.ljust(w)} : {fb};\n"
            "END_VAR\n\n"
            "// central call of all blocks of this robot, in every cycle, before the RobotTask\n"
            f"{inst}(AxesGroup := AxesGroup);\n"
        )
        end = "CommandAborted" if "CommandAborted" in names else ""
        if enable:
            ok = next((o for o in ("Enabled", "Valid", "Active") if o in names), "Busy")
            chain = (
                "CASE Step OF\n"
                "  10: // start: only when the block is free\n"
                f"      IF (( NOT {inst}.Busy  ) AND\n"
                f"          ( NOT {inst}.Error ))\n"
                "      THEN\n"
                + ind(aligned(par_lines + [f"{inst}.Enable := TRUE;"]), 8)
                + "        Step := 20;\n"
                "      END_IF\n\n"
                f"  20: // working: {inst}.{ok}\n"
                f"      IF ( {inst}.Error )\n"
                "      THEN\n"
                f"        {inst}.Enable := FALSE;\n"
                f"        Step := 900;                // error handling, see {inst}.ErrorID\n"
                f"      ELSIF ( {inst}.{ok} )\n"
                "      THEN\n"
                + ind(done_lines, 8)
                + "        IF ( StopRequest )        // your condition to end\n"
                "        THEN\n"
                f"          {inst}.Enable := FALSE;\n"
                "          Step := 30;\n"
                "        END_IF\n"
                "      END_IF\n\n"
                "  30: // wait until the block has finished\n"
                f"      IF ( NOT {inst}.Busy )\n"
                "      THEN\n"
                "        Step := 40;\n"
                "      END_IF\n"
                "END_CASE\n"
            )
        else:
            fail = (
                f"(( {inst}.Error{' ' * (len(end) - 5)} ) OR\n             ( {inst}.{end} ))" if end else f"( {inst}.Error )"
            )
            chain = (
                "CASE Step OF\n"
                "  10: // start: only when the block is free\n"
                f"      IF (( NOT {inst}.Busy  ) AND\n"
                f"          ( NOT {inst}.Error ))\n"
                "      THEN\n"
                + ind(aligned(par_lines + [f"{inst}.Execute := TRUE;"]), 8)
                + "        Step := 20;\n"
                "      END_IF\n\n"
                "  20: // wait for the result, then reset Execute\n"
                f"      IF ( {inst}.Done )\n"
                "      THEN\n"
                + ind(done_lines, 8)
                + f"        {inst}.Execute := FALSE;\n"
                "        Step := 30;\n"
                f"      ELSIF {fail}\n"
                "      THEN\n"
                f"        {inst}.Execute := FALSE;\n"
                f"        Step := 900;                // error handling, see {inst}.ErrorID\n"
                "      END_IF\n"
                "END_CASE\n"
            )
        return (
            "### Structured Text\n\n"
            f"The block is called at one central place in every cycle (see "
            f"[RobotTask and initialization](Concepts-RobotTask#rules-for-the-plc-program)); the program only "
            f"sets its inputs and `{start}` and evaluates the outputs.\n\n"
            f"```iecst\n{decl}```\n\n```iecst\n{chain}```"
        )

    def fb_page_text(self, fb: Pou) -> str:
        name = fb.name
        group = fb.folder[2]
        iface = self.lib.interface(name)
        start = self.lib.start_values(name)
        for v in iface:
            if v.name in start:
                v.init = self.start_value(v, start[v.name])
        visible = [v for v in iface if not v.internal]
        ins = svg.order_inputs([v for v in visible if v.section == "input"])
        outs = svg.order_outputs([v for v in visible if v.section == "output"])
        inouts = [v for v in visible if v.section == "inout"]
        mo = self.mo_map(name)
        profile = self.profile(name)
        behavior = self.lib.behavior(name)
        cmd = self.spec["command_types"].get(self.spec_name(name))
        self.write(f"images/fb/{name}.svg", svg.fb_symbol(self.lib, name))

        hand = ROOT / "_src" / "fb" / f"{name}.md.tpl"
        above, below = "", ""
        if hand.exists():
            src = re.sub(
                r"<!-- st (\w+) -->\n(.*?)<!-- /st -->",
                lambda m: self.st_example(name, m.group(1), m.group(2)),
                hand.read_text(encoding="utf-8"),
                flags=re.S,
            )
            parts = self.expand(src).split("<!-- parameters -->", 1)
            above, below = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")

        facts = [f"**Group:** [{GROUP_TITLES.get(group, group)}]({self.fb_group_page(group)})"]
        if profile:
            facts.append(f"**Profile:** {wiki_link('Concepts-Profiles', profile, profile.lower())}")
        if behavior:
            facts.append(
                f"**Behavior:** {wiki_link('Concepts-FunctionBlockBehavior', behavior, behavior.lower() + '-behavior')}"
            )
        if cmd is not None:
            facts.append(f"**Command type:** {cmd}")
        lines = [
            f"# {name}",
            "",
            "<!-- GENERATED by _build/build_wiki.py from the PLC library and _src/ - edit _src/, not this page -->",
            "",
            *self.nav_top(self.fb_page[name]),
            " · ".join(facts),
            "",
            f"*{self.summary(fb).rstrip('.')}.*" if self.summary(fb) else "",
            "",
            f"![{name}](images/fb/{name}.svg)",
            "",
        ]
        if above:
            lines += [above, ""]
        lines += [
            "## Parameters",
            "",
            "The names are the same in Structured Text, Python and C++ "
            f"(`{name}().ParCmd.…`). Below the type: the start value of the block (¹ an enumeration without "
            "initial value starts with its value 0). M/O: mandatory or optional for the robot controller "
            "according to the specification.",
            "",
        ]
        tables: list[tuple[str, list[dict[str, str]], str]] = []  # title, rows, anchor
        if ins:
            tables.append(("Inputs", self.param_rows(ins, mo), ""))
        if inouts:
            tables.append(("In-outs", self.param_rows(inouts, mo, defaults=False), ""))
        if outs:
            tables.append(("Outputs", self.param_rows(outs, mo, defaults=False), ""))
        for v in visible:
            t = self.lib.types.get(v.type)
            if v.name in ("ParCmd", "OutCmd") and t is not None and t.kind == "struct":
                members = self.lib.members(t.name)
                for m in members:
                    if f"{v.name}.{m.name}" in start:
                        m.init = self.start_value(m, start[f"{v.name}.{m.name}"])
                rows = self.param_rows(members, mo, defaults=v.name == "ParCmd", member=True)
                tables.append((f"{v.name}: {t.name}", rows, t.name.lower()))
        cols = Columns()
        for _, rows, _ in tables:
            self.see_rows(cols, rows)
        widths = cols.widths(self.PARAM_COLS)
        for title, rows, anchor in tables:
            if anchor:
                lines += [f'<a id="{anchor}"></a>', ""]
            lines += [f"### {title}", ""]
            if rows:
                lines += [*self.table(rows, widths), ""]
            else:
                lines += ["*No members: the command has no parameters / results.*", ""]
        internal = [v.name for v in iface if v.internal]
        if internal:
            lines += [
                "<details><summary>Internal interface</summary>",
                "",
                "Used by the library itself (logging, telegram data); leave unconnected: "
                + ", ".join(f"`{n}`" for n in internal)
                + ".",
                "",
                "</details>",
                "",
            ]
        lines += [self.fb_timing(fb), ""]
        par = next((self.lib.types.get(v.type) for v in visible if v.name == "ParCmd"), None)
        params = {m.name for m in self.lib.members(par.name)} if par is not None and par.kind == "struct" else set()
        lines += self.fb_ids_section(fb, params | {v.name for v in ins})
        if below:
            lines += [below, ""]
        lines += self.nav_bottom(self.fb_page[name])
        return "\n".join(lines)

    def struct_page(self, t: DataType) -> str:
        users = sorted(
            {
                self.fb_page[fb.name]
                for fb in self.fbs
                for v in self.lib.interface(fb.name)
                if v.type == t.name
            }
        )
        hand = ROOT / "_src" / "types" / f"{t.name}.md.tpl"
        lines = [
            f"# {t.name}",
            "",
            "<!-- GENERATED by _build/build_wiki.py - edit _src/types/, not this page -->",
            "",
            *self.nav_top(self.type_page[t.name]),
            f"**Structure** · folder `{'/'.join(t.folder[1:])}`",
            "",
        ]
        if t.doc:
            lines += [cell(t.doc), ""]
        if hand.exists():
            lines += [self.expand(hand.read_text(encoding="utf-8")).strip(), ""]
        lines += ["## Members", "", *self.member_table(t), ""] if self.lib.members(t.name) else ["*No members.*", ""]
        if users:
            lines += ["## Used by", "", ", ".join(f"[{u.split('-')[-1]}]({u})" for u in users), ""]
        lines += self.nav_bottom(self.type_page[t.name])
        return "\n".join(lines)

    def value_doc(self, t: DataType, e: "EnumValue") -> str:
        """Description of an enumeration value; error/warning/info IDs without the table texts of the library."""
        if t.name not in self.ID_ENUMS.values():
            return cell(e.doc)
        origin, meaning, where = self.split_id_doc(e.name, e.doc)
        text = (f"*{origin}:* " if origin else "") + cell(meaning)
        return text + (f"<br>*{cell(where)}*" if where else "")

    def enum_page(self, t: DataType) -> str:
        hand = ROOT / "_src" / "types" / f"{t.name}.md.tpl"
        target = self.lib.types.get(t.base)
        if not t.values and target is not None and target.values:  # second name of an enumeration
            return "\n".join([
                f"# {t.name}",
                "",
                "<!-- GENERATED by _build/build_wiki.py - edit _src/types/, not this page -->",
                "",
                *self.nav_top(self.type_page[t.name]),
                f"**Second name** of the enumeration {self.type_link(t.base)}",
                "",
                f"`{t.name}` has the same values as `{t.base}`. The library needs it where a parameter has the",
                f"name of its type: in `{t.base} : {t.base} := {t.name}.{target.values[0].name}` the name `{t.base}`",
                f"would mean the parameter, not the type. In your program you can use `{t.base}` as usual.",
                "",
                *([self.expand(hand.read_text(encoding="utf-8")).strip(), ""] if hand.exists() else []),
                "## Values",
                "",
                *html_table([("Value", 80), ("Name", 300), ("Description", None)],
                            [[e.value, f"**{e.name}**", cell(e.doc)] for e in target.values]),  # fmt: skip
                "",
                f"In Python and C++ there is only `{t.base}`: `from srci.types import {t.base}` or `srci::{t.base}`.",
                "",
                *self.nav_bottom(self.type_page[t.name]),
            ])
        lines = [
            f"# {t.name}",
            "",
            "<!-- GENERATED by _build/build_wiki.py - edit _src/types/, not this page -->",
            "",
            *self.nav_top(self.type_page[t.name]),
            f"**Enumeration** of `{t.base}`",
            "",
        ]
        if t.doc:
            lines += [cell(t.doc), ""]
        if hand.exists():
            lines += [self.expand(hand.read_text(encoding="utf-8")).strip(), ""]
        lines += [
            "## Values",
            "",
            *html_table([("Value", 80), ("Name", 300), ("Description", None)],
                        [[e.value, f"**{e.name}**", self.value_doc(t, e)] for e in t.values]),  # fmt: skip
            "",
            f"In Python: `from srci.types import {t.name}`, e.g. `{t.name}.{t.values[0].name}`. "
            f"In C++: `srci::{t.name}` (`srci/enums.hpp`), e.g. `{t.name}::{t.values[0].name}`."
            if t.values
            else "",
            "",
            *self.nav_bottom(self.type_page[t.name]),
        ]
        return "\n".join(lines)

    def sidebar(self) -> str:
        pages = sorted(p.name.removesuffix(".md.tpl") for p in (ROOT / "_src" / "pages").glob("*.md.tpl"))
        lines = ["**[Home](Home)**", ""]

        def section(title: str, prefix: str) -> None:
            items = [p for p in pages if p.startswith(prefix)]
            if items:
                lines.append(f"**{title}**")
                lines.append("")
                for p in items:
                    first = (ROOT / "_src" / "pages" / f"{p}.md.tpl").read_text(encoding="utf-8").splitlines()[0]
                    lines.append(f"- [{first.lstrip('# ').strip()}]({p})")
                lines.append("")

        section("Getting started", "GettingStarted-")
        section("Guides", "Guide-")
        section("Concepts", "Concepts-")
        # function blocks and data types: one link per group (a GitHub sidebar cannot keep groups open)
        lines += ["**[Function blocks](Reference-FunctionBlocks)**", ""]
        for g in GROUP_TITLES:
            if g not in self.fb_groups:
                continue
            lines.append(f"<details><summary>{GROUP_TITLES[g]} ({len(self.fb_groups[g])})</summary>\n")
            lines += [f"- [{fb.name}]({self.fb_page[fb.name]})" for fb in self.fb_groups[g]]
            lines.append("\n</details>\n")
        for kind, cats in (("Structures", STRUCT_CATEGORIES), ("Enumerations", ENUM_CATEGORIES)):
            lines += [f"**[{kind}](Reference-{kind})**", ""]
            for c, title in cats.items():
                types = self.type_groups.get((kind, c))
                if not types:
                    continue
                lines.append(f"<details><summary>{title} ({len(types)})</summary>\n")
                lines += [f"- [{t.name}]({self.type_page[t.name]})" for t in types]
                lines.append("\n</details>\n")
        # reference: the hand-written reference pages in a fixed order
        lines += ["**Reference**", ""]
        order = ["Reference-ElementaryDataTypes", "Reference-Constants", "Reference-Functions", "Reference-ErrorIDs"]
        refs = [p for p in pages if p.startswith("Reference-")]
        for p in sorted(refs, key=lambda p: (order.index(p) if p in order else len(order), p)):
            first = (ROOT / "_src" / "pages" / f"{p}.md.tpl").read_text(encoding="utf-8").splitlines()[0]
            lines.append(f"- [{first.lstrip('# ').strip()}]({p})")
        lines.append("")
        section("Python", "Python-")
        section("C++", "Cpp-")
        section("Teach pendant (HMI)", "HMI-")
        section("TCP/IP bridge", "Bridge-")
        helps = [p for p in ("Troubleshooting", "FAQ", "Glossary") if p in pages]
        if helps:
            lines += ["**Help**", "", *[f"- [{p}]({p})" for p in helps], ""]
        vendors = [p for p in pages if p.startswith("RobotSpecificInformation-")]
        lines += ["**Robot vendors**", "", "- [Overview](Introduction-RobotVendors)", "", "<details><summary>Vendor pages</summary>\n"]
        lines += [f"- [{(ROOT / '_src' / 'pages' / f'{p}.md.tpl').read_text(encoding='utf-8').splitlines()[0].lstrip('# ')}]({p})" for p in vendors]
        lines += ["\n</details>", ""]
        return "\n".join(lines)

    def type_rows(self, kind: str, types: list[DataType]) -> list[str]:
        if kind == "Structures":
            return html_table(
                [("Structure", 300), ("Description", None)],
                [[f"[{t.name}]({self.type_page[t.name]})", cell(t.doc.splitlines()[0] if t.doc else "")] for t in types],
            )
        def values(t: DataType) -> str:
            names = [e.name for e in t.values]
            shown = ", ".join(names[:6]) + (f", … ({len(names)})" if len(names) > 6 else "")
            return shown or f"alias of `{t.base}`"

        return html_table(
            [("Enumeration", 300), ("Base type", 100), ("Values", None)],
            [[f"[{t.name}]({self.type_page[t.name]})", f"`{t.base}`", values(t)] for t in types],
        )

    def fb_rows(self, fbs: list[Pou], group: bool) -> list[str]:
        return html_table(
            [("Function block", 300), ("Profile", 90), ("Description", None)],
            [[f"[{fb.name}]({self.fb_page[fb.name]})", self.profile(fb.name), cell(self.summary(fb))] for fb in fbs],
        )

    def index_pages(self) -> None:
        note = "<!-- GENERATED by _build/build_wiki.py - do not edit -->"
        for kind, cats in (("Structures", STRUCT_CATEGORIES), ("Enumerations", ENUM_CATEGORIES)):
            index = [f"# {kind}", "", note, ""]
            index.append(
                "Grouped like the folders of the library. Groups marked *internal* are used by the library itself "
                "(telegram, command register); an application does not need them."
                if kind == "Structures"
                else "Grouped like the folders of the library. In Python all enumerations are in `srci.types`, in C++ in `srci/enums.hpp`."
            )
            index.append("")
            for cat, title in cats.items():
                types = self.type_groups.get((kind, cat))
                if not types:
                    continue
                page = self.type_group_page(kind, cat)
                index += [f"## [{title}]({page})", "", *self.type_rows(kind, types), ""]
                others = [f"[{t}]({self.type_group_page(kind, c)})" if c != cat else f"**{t}**"
                          for c, t in cats.items() if (kind, c) in self.type_groups]  # fmt: skip
                self.write(
                    f"{page}.md",
                    "\n".join([f"# {kind}: {title}", "", note, "", f"[{kind}](Reference-{kind}) › {title}", "",
                               *self.type_rows(kind, types), "", "---", "", f"**All groups:** " + " · ".join(others), ""]),
                )  # fmt: skip
            self.write(f"Reference-{kind}.md", "\n".join(index))
        index = ["# Function blocks", "", note, ""]
        groups = [g for g in GROUP_TITLES if g in self.fb_groups]
        for g in groups:
            fbs = self.fb_groups[g]
            index += [f"## [{GROUP_TITLES[g]}]({self.fb_group_page(g)})", "", *self.fb_rows(fbs, False), ""]
            others = [f"[{GROUP_TITLES[o]}]({self.fb_group_page(o)})" if o != g else f"**{GROUP_TITLES[o]}**" for o in groups]
            self.write(
                f"{self.fb_group_page(g)}.md",
                "\n".join([f"# Function blocks: {GROUP_TITLES[g]}", "", note, "",
                           f"[Function blocks](Reference-FunctionBlocks) › {GROUP_TITLES[g]}", "",
                           *self.fb_rows(fbs, False), "", "---", "", "**All groups:** " + " · ".join(others), ""]),
            )  # fmt: skip
        self.write("Reference-FunctionBlocks.md", "\n".join(index))

    # ------------------------------------------------------------ all

    def build(self) -> None:
        for fb in self.fbs:
            self.write(f"{self.fb_page[fb.name]}.md", self.fb_page_text(fb))
        for t in self.lib.types.values():
            page = self.type_page.get(t.name)
            if page and page.startswith("Structures-"):
                self.write(f"{page}.md", self.struct_page(t))
            elif page:
                self.write(f"{page}.md", self.enum_page(t))
        for src in sorted((ROOT / "_src" / "pages").glob("*.md.tpl")):
            self.write(src.name.removesuffix(".tpl"), self.expand(src.read_text(encoding="utf-8")))
        self.index_pages()
        self.write("_Sidebar.md", self.sidebar())
        self.write(
            "_Footer.md",
            f"SRCI Robot Library · valid for SRCI {self.expand('{{version}}')}\n\n"
            "This project is made with :heart: for automation :gear: and robotics :robot:\n",
        )


GENERATED_DIRS = ("images/fb", "images/timing", "images/figures")


def generated_files(root: Path) -> set[Path]:
    files = {p for p in root.glob("*.md")}
    for d in GENERATED_DIRS:
        files |= set((root / d).rglob("*.svg"))
    return files


def github_anchor(heading: str) -> str:
    """Anchor that GitHub gives a heading: lower case, no punctuation, blanks as hyphens."""
    text = re.sub(r"`|\*\*|\*|<[^>]+>", "", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def page_anchors(text: str) -> set[str]:
    anchors: set[str] = set()
    seen: dict[str, int] = {}
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        m = re.match(r"#{1,6}\s+(.*)", line)
        if m and not in_code:
            a = github_anchor(m.group(1))
            n = seen.get(a, 0)
            seen[a] = n + 1
            anchors.add(a if n == 0 else f"{a}-{n}")
    anchors |= set(re.findall(r'<a (?:id|name)="([^"]+)"', text))
    return anchors


def check_links(root: Path) -> list[str]:
    """Links between wiki pages and to images must point to existing files."""
    pages = {p.stem for p in root.glob("*.md")}
    anchors = {p.stem: page_anchors(p.read_text(encoding="utf-8")) for p in root.glob("*.md")}
    problems = []
    for page in sorted(root.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        targets = re.findall(r"(?<!\\)\[[^\]]*\]\(([^)\s]+)\)", text) + re.findall(r'src="([^"]+)"', text)
        for target in targets + re.findall(r'href="([^"]+)"', text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            name, _, anchor = target.partition("#")
            if anchor and (name or page.stem) in anchors and anchor.lower() not in anchors[name or page.stem]:
                problems.append(f"{page.name}: link to missing anchor {target}")
            if not name:
                continue
            if name.startswith("images/"):
                if not (root / name).exists():
                    problems.append(f"{page.name}: missing image {name}")
            elif name not in pages:
                problems.append(f"{page.name}: link to missing page {name}")
    return problems


# The wiki is public: no internal finding numbers, fix markers, private test suites or repositories.
# The vendor names are written with a character class so that this file does not contain them itself.
INTERNAL = re.compile(
    r"ST-FIX|(?<![#\w])F\d{2,3}\b(?![-\d])|Si[e]mens|Si[m]atic|SRCI_INTERNAL|SRCI_CLIENT_PY_DEV|SRCI_CLIENT_PLC_DEV"
    r"|SRCI[-_]SDK[-_]Private|srci_sdk_sim|SRCI_TEST_CASES|SRCI_ROBOT_ACCEPTANCE|SDK-[A-Z]{2,4}-\d{3}"
)


def check_internal(root: Path) -> list[str]:
    """Pages and hand-written sources must not name internal findings or private material."""
    problems = []
    sources = list(root.glob("*.md")) + list((root / "_src").rglob("*.tpl")) + list((root / "_src").rglob("*.json"))
    for page in sorted(sources):
        for no, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            m = INTERNAL.search(line)
            if m:
                problems.append(f"{page.relative_to(root)}:{no}: internal reference '{m.group(0)}'")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--library", type=Path, required=True, help="RobotLibrary.xml of the SRCI repository")
    ap.add_argument("--check", action="store_true", help="only check that the wiki is up to date")
    args = ap.parse_args(argv)
    lib = Library(args.library)
    if not args.check:
        for p in generated_files(ROOT):
            p.unlink()
        wiki = Wiki(lib, ROOT)
        wiki.build()
        print(f"{len(wiki.written)} files written")
        problems = wiki.problems + check_links(ROOT) + check_internal(ROOT)
        for p in problems:
            print(p)
        return 1 if problems else 0
    with tempfile.TemporaryDirectory() as tmp:
        wiki = Wiki(lib, Path(tmp))
        wiki.build()
        new = {p.relative_to(tmp) for p in generated_files(Path(tmp))}
        old = {p.relative_to(ROOT) for p in generated_files(ROOT)}
        problems = [f"missing or extra: {p}" for p in sorted(new ^ old)]
        problems += [f"out of date: {p}" for p in sorted(new & old) if not filecmp.cmp(Path(tmp) / p, ROOT / p, shallow=False)]
        problems += wiki.problems
    problems += check_links(ROOT) + check_internal(ROOT)
    for p in problems:
        print(p)
    print(f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
