"""Build the SRCI wiki from the PLC library and the hand-written texts.

    python _build/build_wiki.py --library ../SRCI/RobotLibrary.xml           # write the wiki
    python _build/build_wiki.py --library ../SRCI/RobotLibrary.xml --check   # exit 1 if out of date

Sources
  RobotLibrary.xml      interfaces, data types, defaults, comments (PLCopen XML of the library)
  _build/data/spec.json profiles, M/O of the parameters and command types of the specification
  _src/pages/*.md.tpl       hand-written pages (concepts, getting started, ...), copied with placeholders
  _src/fb/<FB>.md.tpl       hand-written part of a function block page: text above the line
                        `<!-- parameters -->` comes before the parameter tables, the rest after them
  _src/timing/*.json    signal-time diagrams (format: see svg.timing)

Placeholders in hand-written text
  {{timing NAME}}       signal-time diagram _src/timing/NAME.json -> images/timing/NAME.svg
  {{figure NAME}}       drawing figures.NAME() -> images/figures/NAME.svg
  {{fb NAME}}           link to a function block page
  {{type NAME}}         link to the page of a data type
  {{version}}           "library X.Y.Z, specification 1.5.9"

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
SKIP_FB = re.compile(r"_ToDo$|[^B]$")  # placeholders and blocks without the FB suffix


def wiki_link(page: str, text: str | None = None, anchor: str = "") -> str:
    return f"[{text or page}]({page}{'#' + anchor if anchor else ''})"


def cell(text: str) -> str:
    """Text for a Markdown table cell: one line, bullets as line breaks."""
    t = text.replace("|", "\\|").replace("[", "\\[").replace("<", "&lt;").replace(">", "&gt;").strip()
    t = re.sub(r"\n\s*[•\-]\s*", "<br>• ", t)
    t = re.sub(r"\s*\n\s*", " ", t)
    return t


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
        self.written: set[Path] = set()
        self.version = library.version()

    # ------------------------------------------------------------ helpers

    def write(self, rel: str, text: str) -> None:
        path = self.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        self.written.add(path)

    def spec_name(self, fb: str) -> str:
        return re.sub(r"^MC_|FB$", "", fb)

    def profile(self, fb: str) -> str:
        return self.profile_of.get(self.spec_name(fb).lower(), "")

    def type_link(self, t: str) -> str:
        base = re.sub(r"^(ARRAY\[.*?\] OF |POINTER TO |REFERENCE TO )", "", t)
        base_name = re.sub(r"\(.*\)$", "", base)
        prefix = t[: len(t) - len(base)]
        shown = svg.short_type(t)
        if base_name in self.type_page:
            return f"{prefix}[{svg.short_type(base)}]({self.type_page[base_name]})"
        if base_name in self.local_types:
            return f"{prefix}[{base}]({self.local_types[base_name]}#{base.lower()})"
        if base_name.upper() in ELEMENTARY:
            return f"{prefix}[{svg.short_type(base)}](Reference-ElementaryDataTypes)"
        return f"`{shown}`"

    def default(self, v: Var) -> str:
        if v.init:
            return f"`{v.init.replace('RobotLibraryConstants.', '')}`"
        t = self.lib.types.get(v.type)
        if t is not None and t.kind == "enum" and t.values:
            zero = next((e for e in t.values if e.value.strip() == "0"), t.values[0])
            return f"`{zero.name}` *(implicit)*"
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
                return f"library V{self.version}, specification V{SPEC_VERSION}"
            raise ValueError(f"unknown placeholder {m.group(0)}")

        return re.sub(r"\{\{(timing|figure|fb|type|version|profiles)\s*([^}]*)\}\}", repl, text)

    def profile_tables(self) -> str:
        by_spec = {self.spec_name(fb.name).lower(): fb for fb in self.fbs}
        by_spec.setdefault("softswitchtcp", next((f for f in self.fbs if f.name == "MC_SoftSwitchTcpFB"), None))
        out: list[str] = []
        for profile, names in self.spec["profiles"].items():
            out += [f'<a id="{profile.lower()}"></a>', "", f"## {profile}", "", "| Function | Block | Description |", "|---|---|---|"]
            for n in names:
                fb = by_spec.get(n.lower())
                if fb is None:
                    out.append(f"| {n} | *not in the library yet* | |")
                else:
                    out.append(f"| {n} | [{fb.name}]({self.fb_page[fb.name]}) | {cell(fb.doc)} |")
            out.append("")
        return "\n".join(out)

    # ------------------------------------------------------------ tables

    def var_doc(self, v: Var) -> str:
        t = self.lib.types.get(v.type)
        if v.name == "ParCmd" and t is not None:
            return f"Parameters of the command, see [ParCmd](#{t.name.lower()})"
        if v.name == "OutCmd" and t is not None:
            return f"Results of the command, see [OutCmd](#{t.name.lower()})"
        return cell(v.doc)

    def var_table(self, vs: list[Var], mo: dict[str, str], defaults: bool = True) -> list[str]:
        if defaults:
            out = ["| Name | Type | Default | M/O | Description |", "|---|---|---|:-:|---|"]
        else:
            out = ["| Name | Type | M/O | Description |", "|---|---|:-:|---|"]
        for v in vs:
            default = f" {self.default(v)} |" if defaults else ""
            out.append(f"| **{v.name}** | {self.type_link(v.type)} |{default} {mo.get(v.name, '')} | {self.var_doc(v)} |")
        return out

    def member_table(self, t: DataType, mo: dict[str, str] | None = None, defaults: bool = True) -> list[str]:
        mo = mo or {}
        if defaults:
            out = ["| Member | Type | Default | M/O | Description |", "|---|---|---|:-:|---|"]
        else:
            out = ["| Member | Type | M/O | Description |", "|---|---|:-:|---|"]
        for v in self.lib.members(t.name):
            default = f" {self.default(v)} |" if defaults else ""
            out.append(f"| **{v.name}** | {self.type_link(v.type)} |{default} {mo.get(v.name, '')} | {cell(v.doc)} |")
        return out

    # ------------------------------------------------------------ pages

    def fb_page_text(self, fb: Pou) -> str:
        name = fb.name
        group = fb.folder[2]
        iface = self.lib.interface(name)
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
            parts = self.expand(hand.read_text(encoding="utf-8")).split("<!-- parameters -->", 1)
            above, below = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")

        facts = [f"**Group:** {GROUP_TITLES.get(group, group)}"]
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
            " · ".join(facts),
            "",
            f"*{fb.doc.strip().rstrip('.')}.*" if fb.doc else "",
            "",
            f"![{name}](images/fb/{name}.svg)",
            "",
        ]
        if above:
            lines += [above, ""]
        lines += [
            "## Parameters",
            "",
            "The names are the same in Structured Text and in Python "
            f"(`{name}().ParCmd.…`). M/O: mandatory or optional for the robot controller according to the "
            "specification; *(implicit)*: start value of an enumeration without initial value.",
            "",
        ]
        if ins:
            lines += ["### Inputs", "", *self.var_table(ins, mo), ""]
        if inouts:
            lines += ["### In-outs", "", *self.var_table(inouts, mo, defaults=False), ""]
        if outs:
            lines += ["### Outputs", "", *self.var_table(outs, mo, defaults=False), ""]
        for v in visible:
            t = self.lib.types.get(v.type)
            if v.name in ("ParCmd", "OutCmd") and t is not None and t.kind == "struct":
                members = self.lib.members(t.name)
                lines += [f'<a id="{t.name.lower()}"></a>', "", f"### {v.name}: {t.name}", ""]
                if members:
                    lines += [*self.member_table(t, mo, defaults=v.name == "ParCmd"), ""]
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
        if below:
            lines += [below, ""]
        lines += ["---", f"<sub>Generated for {self.expand('{{version}}')}.</sub>", ""]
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
        lines += ["---", f"<sub>Generated for {self.expand('{{version}}')}.</sub>", ""]
        return "\n".join(lines)

    def enum_page(self, t: DataType) -> str:
        hand = ROOT / "_src" / "types" / f"{t.name}.md.tpl"
        lines = [
            f"# {t.name}",
            "",
            "<!-- GENERATED by _build/build_wiki.py - edit _src/types/, not this page -->",
            "",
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
            "| Value | Name | Description |",
            "|--:|---|---|",
            *[f"| {e.value} | **{e.name}** | {cell(e.doc)} |" for e in t.values],
            "",
            f"In Python: `from srci.types import {t.name}`, e.g. `{t.name}.{t.values[0].name}`."
            if t.values
            else "",
            "",
            "---",
            f"<sub>Generated for {self.expand('{{version}}')}.</sub>",
            "",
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
        section("Concepts", "Concepts-")
        lines += ["**Function blocks**", ""]
        groups: dict[str, list[Pou]] = {}
        for fb in self.fbs:
            groups.setdefault(fb.folder[2], []).append(fb)
        for g in GROUP_TITLES:
            if g not in groups:
                continue
            lines.append(f"<details><summary>{GROUP_TITLES[g]}</summary>\n")
            lines += [f"- [{fb.name}]({self.fb_page[fb.name]})" for fb in groups[g]]
            lines.append("\n</details>\n")
        section("Reference", "Reference-")
        lines += ["- [Structures](Reference-Structures)", "- [Enumerations](Reference-Enumerations)", ""]
        section("Python", "Python-")
        vendors = [p for p in pages if p.startswith("RobotSpecificInformation-")]
        lines += ["**Robot vendors**", "", "- [Overview](Introduction-RobotVendors)", "", "<details><summary>Vendor pages</summary>\n"]
        lines += [f"- [{(ROOT / '_src' / 'pages' / f'{p}.md.tpl').read_text(encoding='utf-8').splitlines()[0].lstrip('# ')}]({p})" for p in vendors]
        lines += ["\n</details>", ""]
        return "\n".join(lines)

    def index_pages(self) -> None:
        structs = sorted((t for t in self.lib.types.values() if self.type_page.get(t.name, "").startswith("Structures-")), key=lambda t: t.name)
        enums = sorted((t for t in self.lib.types.values() if self.type_page.get(t.name, "").startswith("Enumerations-")), key=lambda t: t.name)
        self.write(
            "Reference-Structures.md",
            "\n".join(
                ["# Structures", "", "| Structure | Description |", "|---|---|"]
                + [f"| [{t.name}]({self.type_page[t.name]}) | {cell(t.doc.splitlines()[0] if t.doc else '')} |" for t in structs]
                + [""]
            ),
        )
        self.write(
            "Reference-Enumerations.md",
            "\n".join(
                ["# Enumerations", "", "| Enumeration | Base type | Values |", "|---|---|--:|"]
                + [f"| [{t.name}]({self.type_page[t.name]}) | `{t.base}` | {len(t.values)} |" for t in enums]
                + [""]
            ),
        )
        rows = ["# Function blocks", "", "| Function block | Group | Profile | Description |", "|---|---|---|---|"]
        for fb in self.fbs:
            rows.append(
                f"| [{fb.name}]({self.fb_page[fb.name]}) | {GROUP_TITLES.get(fb.folder[2], fb.folder[2])} | {self.profile(fb.name)} | {cell(fb.doc)} |"
            )
        self.write("Reference-FunctionBlocks.md", "\n".join(rows + [""]))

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
            f"SRCI Robot Library · {self.expand('{{version}}')} · [Home](Home) · "
            "[Issues](https://github.com/ThorstenBrach/SRCI/issues)\n",
        )


GENERATED_DIRS = ("images/fb", "images/timing", "images/figures")


def generated_files(root: Path) -> set[Path]:
    files = {p for p in root.glob("*.md")}
    for d in GENERATED_DIRS:
        files |= set((root / d).rglob("*.svg"))
    return files


def check_links(root: Path) -> list[str]:
    """Links between wiki pages and to images must point to existing files."""
    pages = {p.stem for p in root.glob("*.md")}
    problems = []
    for page in sorted(root.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        for target in re.findall(r"(?<!\\)\[[^\]]*\]\(([^)\s]+)\)", text) + re.findall(r'src="([^"]+)"', text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            name = target.split("#", 1)[0]
            if name.startswith("images/"):
                if not (root / name).exists():
                    problems.append(f"{page.name}: missing image {name}")
            elif name not in pages:
                problems.append(f"{page.name}: link to missing page {name}")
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
        problems = check_links(ROOT)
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
    problems += check_links(ROOT)
    for p in problems:
        print(p)
    print(f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
