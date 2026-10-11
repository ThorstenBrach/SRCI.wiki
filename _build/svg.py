"""SVG drawings of the wiki: function block symbols and signal-time diagrams.

All drawings sit on a light card (rounded rectangle with its own background), so they stay
readable in the light and in the dark theme of GitHub. Colors and fonts are defined once here.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

from library import Library, Var

FONT = "Segoe UI, Helvetica, Arial, sans-serif"
MONO = "Consolas, Menlo, monospace"
INK = "#1f2328"
MUTED = "#59636e"
LINE = "#d1d9e0"
CARD = "#ffffff"
ACCENT = "#0969da"  # inputs / PLC
ACCENT2 = "#1a7f37"  # outputs / RC
WARN = "#cf222e"
FILL = "#f6f8fa"
CHAR = 6.9  # average width of a 12 px character


def text_width(s: str, size: float = 12) -> float:
    return len(s) * CHAR * size / 12


def mono_width(s: str, size: float = 11) -> float:
    """Width of text in the monospace font (about 0.62 em per character)."""
    return len(s) * 0.62 * size


def card(width: float, height: float, body: str, title: str = "") -> str:
    t = f"<title>{escape(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.0f} {height:.0f}" font-family="{FONT}">{t}'
        f'<rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{height - 1:.0f}" rx="8" fill="{CARD}" stroke="{LINE}"/>'
        f"{body}</svg>\n"
    )


# ---------------------------------------------------------------- function block symbol

INPUT_ORDER = ["Execute", "Enable", "Name", "ExecMode", "Priority", "ProcessingMode", "AbortingMode", "SequenceFlag"]
OUTPUT_FIRST = ["Done", "Enabled", "Valid", "Busy", "CommandBuffered", "Active", "CommandAborted", "CommandInterrupted"]
OUTPUT_LAST = ["Error", "ErrorID", "ErrorIdEnum", "ErrorAddTxt", "WarningID", "WarningIdEnum", "InfoID", "InfoIdEnum"]


def order_inputs(vs: list[Var]) -> list[Var]:
    rank = {n: i for i, n in enumerate(INPUT_ORDER)}
    own = [v for v in vs if v.name not in rank and v.name != "ParCmd"]
    par = [v for v in vs if v.name == "ParCmd"]
    return sorted((v for v in vs if v.name in rank), key=lambda v: rank[v.name]) + own + par


def order_outputs(vs: list[Var]) -> list[Var]:
    first = {n: i for i, n in enumerate(OUTPUT_FIRST)}
    last = {n: i for i, n in enumerate(OUTPUT_LAST)}
    head = sorted((v for v in vs if v.name in first), key=lambda v: first[v.name])
    tail = sorted((v for v in vs if v.name in last), key=lambda v: last[v.name])
    out = [v for v in vs if v.name == "OutCmd"]
    mid = [v for v in vs if v.name not in first and v.name not in last and v.name != "OutCmd"]
    return head + mid + out + tail


def short_type(t: str) -> str:
    return t.replace("RobotLibraryConstants.", "").replace("RobotLibraryParameter.", "")


def fb_symbol(lib: Library, name: str) -> str:
    """Symbol of a function block: inputs left, outputs right, VAR_IN_OUT across."""
    iface = [v for v in lib.interface(name) if not v.internal]
    ins = order_inputs([v for v in iface if v.section == "input"])
    outs = order_outputs([v for v in iface if v.section == "output"])
    inouts = [v for v in iface if v.section == "inout"]

    row = 20
    in_w = max([text_width(v.name) for v in ins + inouts] + [40])
    out_w = max([text_width(v.name) for v in outs + inouts] + [40])
    in_t = max([mono_width(short_type(v.type)) for v in ins + inouts] + [30])
    out_t = max([mono_width(short_type(v.type)) for v in outs] + [30])
    box_w = max(in_w + out_w + 50, text_width(name, 14) + 40)
    pin = 22
    pad = 14
    box_x = pad + in_t + 8 + pin
    rows = max(len(ins), len(outs)) + len(inouts)
    head = 34
    box_h = head + rows * row + 10
    width = box_x + box_w + pin + 8 + out_t + pad
    height = box_h + 2 * pad + 4

    s = [
        f'<rect x="{box_x}" y="{pad}" width="{box_w:.0f}" height="{box_h}" rx="4" fill="{FILL}" stroke="{INK}" stroke-width="1.4"/>',
        f'<text x="{box_x + box_w / 2:.0f}" y="{pad + 22}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">{escape(name)}</text>',
        f'<line x1="{box_x}" y1="{pad + head - 4}" x2="{box_x + box_w:.0f}" y2="{pad + head - 4}" stroke="{LINE}"/>',
    ]
    y0 = pad + head + 10
    for i, v in enumerate(ins):
        y = y0 + i * row
        s.append(f'<line x1="{box_x - pin}" y1="{y}" x2="{box_x}" y2="{y}" stroke="{ACCENT}" stroke-width="1.4"/>')
        s.append(f'<text x="{box_x + 6}" y="{y + 4}" font-size="12" fill="{INK}">{escape(v.name)}</text>')
        s.append(
            f'<text x="{box_x - pin - 6}" y="{y + 4}" text-anchor="end" font-size="11" fill="{MUTED}" font-family="{MONO}">{escape(short_type(v.type))}</text>'
        )
    for i, v in enumerate(outs):
        y = y0 + i * row
        x1 = box_x + box_w
        s.append(f'<line x1="{x1:.0f}" y1="{y}" x2="{x1 + pin:.0f}" y2="{y}" stroke="{ACCENT2}" stroke-width="1.4"/>')
        s.append(f'<text x="{x1 - 6:.0f}" y="{y + 4}" text-anchor="end" font-size="12" fill="{INK}">{escape(v.name)}</text>')
        s.append(
            f'<text x="{x1 + pin + 6:.0f}" y="{y + 4}" font-size="11" fill="{MUTED}" font-family="{MONO}">{escape(short_type(v.type))}</text>'
        )
    yi = y0 + max(len(ins), len(outs)) * row
    for i, v in enumerate(inouts):
        y = yi + i * row
        x1 = box_x + box_w
        s.append(f'<line x1="{box_x - pin}" y1="{y}" x2="{box_x}" y2="{y}" stroke="{INK}" stroke-width="1.4"/>')
        s.append(f'<line x1="{x1:.0f}" y1="{y}" x2="{x1 + pin:.0f}" y2="{y}" stroke="{INK}" stroke-width="1.4"/>')
        s.append(f'<line x1="{box_x + 6 + text_width(v.name)}" y1="{y}" x2="{x1 - 6 - text_width(v.name):.0f}" y2="{y}" stroke="{MUTED}" stroke-dasharray="3 3"/>')
        s.append(f'<text x="{box_x + 6}" y="{y + 4}" font-size="12" fill="{INK}">{escape(v.name)}</text>')
        s.append(f'<text x="{x1 - 6:.0f}" y="{y + 4}" text-anchor="end" font-size="12" fill="{INK}">{escape(v.name)}</text>')
        s.append(
            f'<text x="{box_x - pin - 6}" y="{y + 4}" text-anchor="end" font-size="11" fill="{MUTED}" font-family="{MONO}">{escape(short_type(v.type))}</text>'
        )
    return card(width, height, "".join(s), f"Function block {name}")


# ---------------------------------------------------------------- signal-time diagrams
#
# Text format (JSON, close to WaveDrom):
#   {"title": "...", "cycles": 16,
#    "signals": [
#       {"name": "Execute", "wave": "01......0......."},          0 / 1 / . (hold) / x (undefined)
#       {"name": "ErrorID", "wave": "=......=..", "data": ["0", "16#8E03"]},   = : bus value
#       {"section": "RC"} ],                                       separator with a label
#    "marks": [{"at": 4, "label": "RC accepts"}],                   vertical dashed lines
#    "animate": true}                                               time cursor sweeping over the diagram


@dataclass
class _Seg:
    start: int
    end: int
    kind: str  # 0 | 1 | x | =
    label: str = ""


def _segments(wave: str, data: list[str]) -> list[_Seg]:
    segs: list[_Seg] = []
    di = 0
    for i, c in enumerate(wave):
        if c == "." and segs:
            segs[-1].end = i + 1
            continue
        kind = c if c in "01x" else "="
        label = ""
        if kind == "=":
            label = data[di] if di < len(data) else ""
            di += 1
        segs.append(_Seg(i, i + 1, kind, label))
    return segs


def timing(spec: dict) -> str:
    cycles = int(spec.get("cycles") or max(len(s.get("wave", "")) for s in spec["signals"]))
    names = [s.get("name", "") for s in spec["signals"]]
    left = 20 + max(text_width(n) for n in names if n) + 16
    cw = float(spec.get("cell", 34))
    rh = 30
    sig_h = 18
    top = 46 if spec.get("title") else 18
    marks = spec.get("marks", [])
    rows = spec["signals"]
    width = left + cycles * cw + 24
    height = top + len(rows) * rh + (30 if marks else 12)
    s: list[str] = []
    if spec.get("title"):
        s.append(f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">{escape(spec["title"])}</text>')
    # grid
    for c in range(cycles + 1):
        x = left + c * cw
        s.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{top + len(rows) * rh}" stroke="{LINE}" stroke-width="0.6"/>')
    for r, sig in enumerate(rows):
        y = top + r * rh
        if "section" in sig:
            s.append(f'<text x="20" y="{y + 19}" font-size="11" font-weight="600" fill="{MUTED}">{escape(sig["section"])}</text>')
            x_line = max(left, 20 + text_width(sig["section"], 11) + 8)
            s.append(f'<line x1="{x_line:.0f}" y1="{y + 15}" x2="{left + cycles * cw:.0f}" y2="{y + 15}" stroke="{MUTED}" stroke-dasharray="2 4"/>')
            continue
        color = {"in": ACCENT, "out": ACCENT2}.get(sig.get("dir", "out"), ACCENT2)
        s.append(f'<text x="20" y="{y + 20}" font-size="12" fill="{INK}">{escape(sig["name"])}</text>')
        hi, lo = y + 6, y + 6 + sig_h
        segs = _segments(sig.get("wave", ""), sig.get("data", []))
        path: list[str] = []
        prev_level: float | None = None
        for seg in segs:
            x0, x1 = left + seg.start * cw, left + seg.end * cw
            if seg.kind in "01":
                lvl = hi if seg.kind == "1" else lo
                if prev_level is None:
                    path.append(f"M{x0:.1f},{lvl}")
                elif prev_level != lvl:
                    path.append(f"L{x0 + 3:.1f},{lvl}")
                else:
                    path.append(f"L{x0:.1f},{lvl}")
                path.append(f"L{x1:.1f},{lvl}")
                prev_level = lvl
                if seg.kind == "1":
                    s.append(f'<rect x="{x0 + (3 if prev_level else 0):.1f}" y="{hi}" width="{x1 - x0:.1f}" height="{sig_h}" fill="{color}" opacity="0.08"/>')
            else:
                if path:
                    s.append(f'<path d="{"".join(path)}" fill="none" stroke="{color}" stroke-width="1.8"/>')
                    path = []
                prev_level = None
                m = (hi + lo) / 2
                fill = "url(#hatch)" if seg.kind == "x" else ("#ffffff" if seg.label in ("", "0") else "#fff8c5")
                s.append(
                    f'<path d="M{x0 + 3:.1f},{hi} L{x1 - 3:.1f},{hi} L{x1:.1f},{m} L{x1 - 3:.1f},{lo} L{x0 + 3:.1f},{lo} L{x0:.1f},{m} Z" '
                    f'fill="{fill}" stroke="{color}" stroke-width="1.4"/>'
                )
                if seg.label:
                    s.append(
                        f'<text x="{(x0 + x1) / 2:.1f}" y="{m + 4}" text-anchor="middle" font-size="11" font-family="{MONO}" fill="{INK}">{escape(seg.label)}</text>'
                    )
        if path:
            s.append(f'<path d="{"".join(path)}" fill="none" stroke="{color}" stroke-width="1.8"/>')
    yb = top + len(rows) * rh
    for i, mk in enumerate(marks):
        x = left + float(mk["at"]) * cw
        s.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{yb + 4}" stroke="{WARN}" stroke-width="1" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{x + 3:.1f}" y="{yb + 18 + (i % 2) * 0}" font-size="11" fill="{WARN}">{escape(mk["label"])}</text>')
    if spec.get("animate"):
        dur = cycles * 0.45
        s.append(
            f'<line x1="{left}" y1="{top - 8}" x2="{left}" y2="{yb + 2}" stroke="{WARN}" stroke-width="2" opacity="0.7">'
            f'<animate attributeName="x1" from="{left}" to="{left + cycles * cw:.1f}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" from="{left}" to="{left + cycles * cw:.1f}" dur="{dur:.1f}s" repeatCount="indefinite"/></line>'
        )
    defs = (
        '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="6" stroke="{MUTED}" stroke-width="1"/></pattern></defs>'
    )
    return card(width, height, defs + "".join(s), spec.get("title", "Signal-time diagram"))


def timing_file(path: Path) -> str:
    return timing(json.loads(path.read_text(encoding="utf-8")))
