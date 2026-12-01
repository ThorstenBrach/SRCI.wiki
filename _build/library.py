"""Read the SRCI Robot Library from its PLCopen XML export (``RobotLibrary.xml``).

Only what the wiki needs: data types (structures, enumerations, aliases), function blocks with
their inherited interface, functions, global variable lists (constants, parameters) and the
folder of every object in the library project.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

NS = "{http://www.plcopen.org/xml/tc6_0200}"
PROJECT_STRUCTURE = "http://www.3s-software.com/plcopenxml/projectstructure"
ENUM_DOC = "http://www.3s-software.com/plcopenxml/enumvaluedocumentation"

# interface variables of the base blocks that are only used inside the library
INTERNAL = {"InternalLogger", "ExternalLogger", "LogLevel", "CommandData", "ResponseData"}


@dataclass
class Var:
    name: str
    type: str
    init: str = ""
    doc: str = ""
    section: str = ""  # input | output | inout
    inherited_from: str = ""

    @property
    def internal(self) -> bool:
        return self.name in INTERNAL


@dataclass
class EnumValue:
    name: str
    value: str
    doc: str = ""


@dataclass
class DataType:
    name: str
    kind: str  # struct | enum | alias
    folder: tuple[str, ...] = ()
    doc: str = ""
    members: list[Var] = field(default_factory=list)
    values: list[EnumValue] = field(default_factory=list)
    base: str = ""  # enum base type / alias target
    extends: str = ""  # base structure


@dataclass
class Pou:
    name: str
    kind: str  # functionBlock | function
    folder: tuple[str, ...] = ()
    doc: str = ""
    extends: str = ""
    own: list[Var] = field(default_factory=list)
    return_type: str = ""
    fb_init: dict[str, str] = field(default_factory=dict)  # plain assignments in FB_init (start values)


@dataclass
class Gvl:
    name: str
    constant: bool
    vars: list[Var] = field(default_factory=list)


def _text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    raw = "".join(el.itertext())
    lines = [ln.rstrip() for ln in raw.replace("\r", "").split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    # documentation comments start with one blank (`/// text`)
    return "\n".join(ln[1:] if ln.startswith(" ") else ln for ln in lines).strip()


HEADER = re.compile(r"-{20,}.*?(?:Object:|Copyright).*-{20,}\s*", re.S)

# Notes about corrections of the library (`ST-FIX F35: ...`, `ST-FIX W02: ...`) are internal: the
# public wiki shows the description only, without the note and without bare references to tables.
_FIX = r"ST-FIX\s+[FW]\d+[a-z]?"
_PURE_REF = re.compile(r"(?i)^\(?((see\s+)?(spec(ification)?|table|chapter|section|fig\.?)\s*[\d.\-]+[\w ,.\-]*?)\)?\.?$")


def strip_internal(text: str) -> str:
    """Library comment without the internal notes about corrections of the library."""
    out = []
    for line in text.replace("\r", "").split("\n"):
        if re.match(r"\s*(//\s*)?ST-FIX\s+W\d+", line):  # notes for the transpiler: no user content
            continue
        ln = re.sub(rf"\(\s*{_FIX}[^)]*\)", "", line)  # (ST-FIX F12 ...)
        ln = re.sub(rf"{_FIX}\s*:\s*", "", ln)  # ST-FIX F12: text -> text
        ln = re.sub(rf"[;,]?\s*{_FIX}\b[^.\n]*\.?", "", ln)  # trailing ... ST-FIX F12
        ln = re.sub(r"\s*\((missing|not) in the library[^)]*\)", "", ln)
        if _PURE_REF.match(ln.strip()):  # only a reference to the specification is left
            continue
        out.append(re.sub(r"(?<=\S) {2,}", " ", ln).rstrip())
    return "\n".join(out).strip()


def _doc(el: ET.Element | None) -> str:
    return strip_internal(_text(el))


def clean_doc(text: str) -> str:
    """Documentation without the file header of the library sources (Object, Author, Copyright)."""
    return HEADER.sub("", text).strip()


def type_name(t: ET.Element | None) -> str:
    """ST notation of a <type> element."""
    if t is None or len(t) == 0:
        return ""
    e = t[0]
    tag = e.tag.replace(NS, "")
    if tag == "derived":
        return e.get("name", "")
    if tag in ("string", "wstring"):
        length = e.get("length")
        return f"{tag.upper()}({length})" if length else tag.upper()
    if tag == "array":
        dims = ", ".join(f"{d.get('lower')}..{d.get('upper')}" for d in e.findall(NS + "dimension"))
        return f"ARRAY[{dims}] OF {type_name(e.find(NS + 'baseType'))}"
    if tag == "pointer":
        return f"POINTER TO {type_name(e.find(NS + 'baseType'))}"
    if tag == "reference":
        return f"REFERENCE TO {type_name(e.find(NS + 'baseType'))}"
    return tag


def value_text(v: ET.Element | None) -> str:
    """ST notation of an <initialValue>."""
    if v is None or len(v) == 0:
        return ""
    e = v[0]
    tag = e.tag.replace(NS, "")
    if tag == "simpleValue":
        return e.get("value", "")
    if tag == "structValue":
        parts = [f"{m.get('member')} := {value_text(m)}" for m in e.findall(NS + "value")]
        return "(" + ", ".join(parts) + ")"
    if tag == "arrayValue":
        parts = []
        for m in e.findall(NS + "value"):
            rep = m.get("repetitionValue")
            parts.append(f"{rep}({value_text(m)})" if rep else value_text(m))
        return "[" + ", ".join(parts) + "]"
    return ""


ATTRIBUTES = "http://www.3s-software.com/plcopenxml/attributes"


def _var(v: ET.Element, section: str) -> Var:
    t = type_name(v.find(NS + "type"))
    attrs = {a.get("Name"): a.get("Value") for a in v.iter(NS + "Attribute")}
    if "variable_length_array" in attrs and t.startswith("POINTER TO "):
        # ARRAY[*] OF X: the PLCopen export writes a pointer with this attribute; such arrays are
        # only allowed in VAR_IN_OUT, the export lists them with the inputs
        dims = ", ".join(["*"] * int(attrs.get("Dimensions") or 1))
        t = f"ARRAY[{dims}] OF {t.removeprefix('POINTER TO ')}"
        if section == "input":
            section = "inout"
    return Var(
        name=v.get("name", ""),
        type=t,
        init=value_text(v.find(NS + "initialValue")),
        doc=_doc(v.find(NS + "documentation")),
        section=section,
    )


SECTIONS = {"inputVars": "input", "outputVars": "output", "inOutVars": "inout"}


class Library:
    def __init__(self, path: Path) -> None:
        root = ET.parse(path).getroot()
        self.folders = self._folders(root)
        self.types: dict[str, DataType] = {}
        self.pous: dict[str, Pou] = {}
        self.gvls: dict[str, Gvl] = {}
        for dt in root.iter(NS + "dataType"):
            self._data_type(dt)
        for pou in root.iter(NS + "pou"):
            self._pou(pou)
        for gv in root.iter(NS + "globalVars"):
            name = gv.get("name", "")
            if name:
                self.gvls[name] = Gvl(
                    name, gv.get("constant") == "true", [_var(v, "global") for v in gv.findall(NS + "variable")]
                )

    # ------------------------------------------------------------ parsing

    @staticmethod
    def _folders(root: ET.Element) -> dict[str, tuple[str, ...]]:
        folders: dict[str, tuple[str, ...]] = {}
        data = root.find(f".//{NS}addData/{NS}data[@name='{PROJECT_STRUCTURE}']")
        if data is None:
            return folders

        def walk(e: ET.Element, path: tuple[str, ...]) -> None:
            for c in e:
                tag = c.tag.replace(NS, "")
                if tag == "Folder":
                    walk(c, (*path, c.get("Name", "")))
                elif tag == "Object":
                    folders[c.get("Name", "")] = path
                    walk(c, path)

        walk(data[0], ())
        return folders

    def _data_type(self, dt: ET.Element) -> None:
        name = dt.get("name", "")
        base = dt.find(NS + "baseType")
        if base is None or len(base) == 0:
            return
        b = base[0]
        tag = b.tag.replace(NS, "")
        doc = clean_doc(_doc(dt.find(NS + "documentation")))
        folder = self.folders.get(name, ())
        if tag == "struct":
            members = [_var(v, "member") for v in b.findall(NS + "variable")]
            ext = dt.find(f".//{NS}Inheritance/{NS}Extends")
            self.types[name] = DataType(
                name, "struct", folder, doc, members=members, extends=(ext.text or "").strip() if ext is not None else ""
            )
        elif tag == "enum":
            docs: dict[str, str] = {}
            ed = dt.find(f".//{NS}data[@name='{ENUM_DOC}']")
            if ed is not None:
                for ev in ed.iter(NS + "EnumValue"):
                    n = ev.find(NS + "Name")
                    d = ev.find(NS + "Documentation")
                    if n is not None:
                        docs[(n.text or "").strip()] = _doc(d)
            values = [
                EnumValue(v.get("name", ""), v.get("value", ""), docs.get(v.get("name", ""), ""))
                for v in b.iter(NS + "value")
            ]
            base_type = type_name(b.find(NS + "baseType")) or "INT"
            self.types[name] = DataType(name, "enum", folder, doc, values=values, base=base_type)
        else:
            self.types[name] = DataType(name, "alias", folder, doc, base=type_name(base))

    def _pou(self, pou: ET.Element) -> None:
        name = pou.get("name", "")
        kind = pou.get("pouType", "")
        if kind not in ("functionBlock", "function"):
            return
        iface = pou.find(NS + "interface")
        own: list[Var] = []
        ret = ""
        if iface is not None:
            rt = iface.find(NS + "returnType")
            ret = type_name(rt) if rt is not None else ""
            for sec in iface:
                section = SECTIONS.get(sec.tag.replace(NS, ""))
                if section:
                    own += [_var(v, section) for v in sec.findall(NS + "variable")]
        ext = pou.find(f".//{NS}Inheritance/{NS}Extends")
        fb_init: dict[str, str] = {}
        for m in pou.iter(NS + "Method"):
            if m.get("name") == "FB_init":
                body = _text(m.find(f"{NS}body/{NS}ST"))
                body = re.sub(r"\(\*.*?\*\)", "", body, flags=re.S)
                depth = 0
                for line in body.splitlines():
                    line = line.split("//", 1)[0].strip()
                    if re.match(r"(IF|FOR|WHILE|CASE|REPEAT)\b", line):
                        depth += 1
                    elif re.match(r"END_(IF|FOR|WHILE|CASE|REPEAT)\b", line):
                        depth -= 1
                    elif depth == 0:
                        a = re.fullmatch(r"([A-Za-z_][\w.]*)\s*:=\s*([^;]+);", line)
                        if a:
                            fb_init[a.group(1)] = a.group(2).strip()
        self.pous[name] = Pou(
            name,
            kind,
            self.folders.get(name, ()),
            _doc(pou.find(NS + "documentation")) or _doc(iface.find(NS + "documentation") if iface is not None else None),
            (ext.text or "").strip() if ext is not None else "",
            own,
            ret,
            fb_init,
        )

    # ------------------------------------------------------------ queries

    def chain(self, name: str) -> list[Pou]:
        """The block and its bases, root base first."""
        out: list[Pou] = []
        pou = self.pous.get(name)
        while pou is not None:
            out.insert(0, pou)
            pou = self.pous.get(pou.extends) if pou.extends else None
        return out

    def interface(self, name: str) -> list[Var]:
        """All interface variables of a block including the inherited ones (own definition wins)."""
        merged: dict[str, Var] = {}
        for pou in self.chain(name):
            for v in pou.own:
                copy = Var(**{**v.__dict__})
                copy.inherited_from = pou.name if pou.name != name else ""
                merged[v.name] = copy
        return list(merged.values())

    def start_values(self, name: str) -> dict[str, str]:
        """Assignments of FB_init along the inheritance chain (the derived block wins)."""
        out: dict[str, str] = {}
        for pou in self.chain(name):
            out.update(pou.fb_init)
        return out

    def members(self, name: str) -> list[Var]:
        """Members of a structure including the inherited ones (base members first)."""
        t = self.types.get(name)
        if t is None:
            return []
        own = [Var(**{**m.__dict__}) for m in t.members]
        if t.extends:
            inherited = self.members(t.extends)
            for m in inherited:
                m.inherited_from = m.inherited_from or t.extends
            return inherited + own
        return own

    def behavior(self, name: str) -> str:
        names = {p.name for p in self.chain(name)}
        if "RobotLibraryBaseEnableFB" in names:
            return "Enable"
        if "RobotLibraryBaseExecuteFB" in names:
            return "Execute"
        return ""

    def function_blocks(self) -> list[Pou]:
        """The user function blocks (folder Library/POUs/<group>/..., not _internal)."""
        out = []
        for pou in self.pous.values():
            f = pou.folder
            if pou.kind == "functionBlock" and len(f) >= 3 and f[:2] == ("Library", "POUs") and f[2] != "_internal":
                out.append(pou)
        return sorted(out, key=lambda p: (p.folder[2], p.name))

    def constant(self, gvl: str, name: str) -> str:
        for v in self.gvls.get(gvl, Gvl(gvl, True)).vars:
            if v.name == name:
                return v.init
        return ""

    def version(self, name: str = "PLCLibraryVersion") -> str:
        text = self.constant("RobotLibraryConstants", name)
        nums = re.findall(r":=\s*(\d+)", text)
        return ".".join(nums) if nums else ""
