"""Figures of the block pages of the groups Read and Write, part C ({{figure fc_...}}).

- fc_tool_load_frame: side view - what ToolData, LoadData and FrameData describe and from where
  they are measured (flange, world).
- fc_system_data_copy: read with No. -1, the answer and the PLC copy of the RobotTask; a write that
  is accepted updates the copy, a refused one leaves it.
- fc_dynamics_chain: how a rate in % becomes a speed - motion block, default dynamics, reference
  dynamics, speed override - and what -1 (do not change) and 0 (minimal value) do in the write blocks.
- fc_registers: user data registers - Index[i] selects the register, the robot program uses it.
- fc_robot_io: analog inputs/outputs and digital outputs of the robot controller and the blocks
  that read and write them; byte/bit numbering of the digital outputs.
- fc_tcp_velocity: the TCP speed depends on ToolNo - linear motion and reorientation about the TCP.
- fc_sw_limits: joint limits of J1 in a top view and the write - restart sequence.
- fc_system_variable: addressing of a system parameter and decoding of its four raw bytes.

Same style as ``figures.py``: SVG with SMIL animations on a light card, 760 px wide, computed
geometry. The small helpers are copied (``figures.py`` imports this module, no import back).
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "fc_tool_load_frame",
    "fc_system_data_copy",
    "fc_dynamics_chain",
    "fc_registers",
    "fc_robot_io",
    "fc_tcp_velocity",
    "fc_sw_limits",
    "fc_system_variable",
]

W = 760
CARD_BG = "#ffffff"
GOLD = "#bf8700"
PURPLE = "#8250df"
PALE_GREEN = "#dafbe1"
PALE_RED = "#ffebe9"
PALE_BLUE = "#ddf4ff"
PALE_GOLD = "#fff8c5"
MONO = "Consolas, Menlo, monospace"


# ------------------------------------------------------------------ small helpers (style of figures.py)


def _show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0 and t1 >= 1.0:
        return ""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _op0(t0: float, t1: float) -> str:
    """Start opacity that matches _show (visible at t=0 only if t0 <= 0)."""
    return "1" if t0 <= 0.0 else "0"


def _t(x: float, y: float, s: str, size: float = 11, fill: str = INK, anchor: str = "start",
       bold: bool = False, mono: bool = False, italic: bool = False, extra: str = "", anim: str = "") -> str:
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    b = ' font-weight="600"' if bold else ""
    m = f' font-family="{MONO}"' if mono else ""
    i = ' font-style="italic"' if italic else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{b}{m}{i}{extra}>{escape(s)}{anim}</text>'


def _timed_text(x: float, y: float, s: str, t0: float, t1: float, dur: float, **kw) -> str:  # type: ignore[no-untyped-def]
    return _t(x, y, s, extra=f' opacity="{_op0(t0, t1)}"', anim=_show(t0, t1, dur), **kw)


def _box(x: float, y: float, w: float, h: float, stroke: str = LINE, fill: str = FILL, rx: float = 6, extra: str = "") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{extra}/>'


def _arrow(x1: float, y1: float, x2: float, y2: float, color: str = MUTED, width: float = 1.6, dash: str = "", head: float = 7) -> str:
    """Straight arrow with a drawn head (no markers, so several figures on one page never clash)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    px, py = -math.sin(ang) * head * 0.45, math.cos(ang) * head * 0.45
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{width}"{d}/>'
        f'<polygon points="{x2:.1f},{y2:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{color}"/>'
    )


def _packet(x0: float, y0: float, x1: float, y1: float, t0: float, t1: float, dur: float, label: str, color: str) -> str:
    """A small labelled message that travels from (x0, y0) to (x1, y1) between t0 and t1."""
    w = len(label) * 6.2 + 14
    body = (
        f'<rect x="{-w / 2:.1f}" y="-10" width="{w:.1f}" height="20" rx="10" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>'
        f'<text x="0" y="4" text-anchor="middle" font-size="11" fill="{color}" font-family="{MONO}">{escape(label)}</text>'
    )
    return (
        f'<g opacity="0">{body}'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;{t0:.4f};{t1:.4f};{min(1.0, t1 + 0.002):.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{x0:.1f},{y0:.1f};{x0:.1f},{y0:.1f};{x1:.1f},{y1:.1f};{x1:.1f},{y1:.1f}" '
        f'keyTimes="0;{t0:.4f};{t1:.4f};1" dur="{dur}s" repeatCount="indefinite"/></g>'
    )


def _flash(x: float, y: float, w: float, h: float, t0: float, t1: float, dur: float, color: str) -> str:
    """Coloured highlight of a cell between t0 and t1."""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="{color}" opacity="{_op0(t0, t1)}">{_show(t0, t1, dur)}</rect>'


def _profile(tau: float, ramp: float = 0.25) -> float:
    """Normalized distance s(t) of a trapezoidal velocity profile (t, s in 0..1)."""
    tau = max(0.0, min(1.0, tau))
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return 0.5 * vmax / ramp * tau * tau
    if tau < 1.0 - ramp:
        return 0.5 * vmax * ramp + vmax * (tau - ramp)
    r = 1.0 - tau
    return 1.0 - 0.5 * vmax / ramp * r * r


def _cursor(x0: float, x1: float, y0: float, y1: float, dur: float) -> str:
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.7">'
        f'<animate attributeName="x1" values="{x0};{x1}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0};{x1}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _reveal(x0: float, x1: float, y0: float, h: float, dur: float) -> str:
    """White cover that uncovers the area from left to right in step with the cursor."""
    w = x1 - x0
    return (
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{CARD_BG}">'
        f'<animate attributeName="x" from="{x0}" to="{x1}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="width" from="{w}" to="0" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )


def _axes(x: float, y: float, ang_deg: float, color: str, length: float = 34, xl: str = "x", zl: str = "z") -> str:
    """Small 2D coordinate system (side view): x to the right, z up, turned by ang_deg."""
    a = math.radians(ang_deg)
    ex = (math.cos(a), -math.sin(a))
    ez = (-math.sin(a), -math.cos(a))
    s = _arrow(x, y, x + length * ex[0], y + length * ex[1], color, 1.8, head=6)
    s += _arrow(x, y, x + length * ez[0], y + length * ez[1], color, 1.8, head=6)
    s += _t(x + (length + 7) * ex[0], y + (length + 7) * ex[1] + 4, xl, 10, color, "middle")
    s += _t(x + (length + 7) * ez[0], y + (length + 7) * ez[1] + 4, zl, 10, color, "middle")
    s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{color}"/>'
    return s


def _lines(x: float, y: float, rows: list[str], size: float = 11, fill: str = INK, step: float = 15, **kw) -> str:  # type: ignore[no-untyped-def]
    return "".join(_t(x, y + i * step, r, size, fill, **kw) for i, r in enumerate(rows))


# ------------------------------------------------------------------ tool, load and frame


def fc_tool_load_frame() -> str:
    """Side view of a robot with gripper over a table: ToolData, LoadData and FrameData."""
    s: list[str] = [
        _t(20, 30, "What tool, load and frame data describe, and where they are measured from", 14, INK, bold=True),
    ]
    floor = 360
    # floor
    s.append(f'<line x1="20" y1="{floor}" x2="740" y2="{floor}" stroke="{MUTED}" stroke-width="1.2"/>')
    for x in range(30, 740, 18):
        s.append(f'<line x1="{x}" y1="{floor}" x2="{x - 8}" y2="{floor + 8}" stroke="{LINE}"/>')
    # table with frame 1
    tx0, tx1, ty = 520, 730, 300
    s.append(_box(tx0, ty, tx1 - tx0, 10, MUTED, FILL, 2))
    for lx in (tx0 + 12, tx1 - 18):
        s.append(f'<rect x="{lx}" y="{ty + 10}" width="6" height="{floor - ty - 10}" fill="{LINE}" stroke="{MUTED}" stroke-width="0.8"/>')
    s.append(_box(640, ty - 26, 60, 26, MUTED, "#eaeef2", 3))
    s.append(_t(670, ty - 9, "part", 10, MUTED, "middle"))
    fx, fy = 545, ty
    # robot base and world frame
    bx = 170
    s.append(f'<rect x="{bx - 30}" y="{floor - 14}" width="60" height="14" rx="2" fill="#57606a"/>')
    s.append(_axes(bx - 70, floor - 2, 0, ACCENT2, 30))
    s.append(_t(bx - 70, floor + 22, "frame 0 (world)", 10, ACCENT2, "middle"))
    # FrameData vector world -> frame 1
    s.append(_arrow(bx - 70, floor - 2, fx, fy, ACCENT2, 1.6, "6 4", 8))
    s.append(_axes(fx, fy, 0, ACCENT2, 30))
    s.append(_t(fx + 6, fy + 24, "frame 1", 10, ACCENT2))
    s.append(_t(400, floor + 22, "FrameData of frame 1: origin and turn relative to ReferenceFrame (here 0)", 11, ACCENT2, "middle"))
    # target position given in frame 1
    s.append(f'<circle cx="670" cy="{ty - 26}" r="3.5" fill="none" stroke="{ACCENT2}" stroke-width="1.6"/>')
    s.append(f'<path d="M {fx} {fy - 4} L 670 {fy - 4} L 670 {ty - 30}" fill="none" stroke="{ACCENT2}" stroke-width="1" stroke-dasharray="2 3"/>')
    s.append(_t(612, ty - 40, "position with FrameNo 1", 10, ACCENT2, "middle"))
    # arm
    sh = (bx, floor - 60)
    el = (262, 168)
    wr = (420, 112)
    fl = (420, 150)
    s.append(f'<polyline points="{bx},{floor - 14} {sh[0]},{sh[1]} {el[0]},{el[1]} {wr[0]},{wr[1]} {fl[0]},{fl[1]}" fill="none" stroke="#8c959f" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>')
    for p in (sh, el, wr):
        s.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="9" fill="#ffffff" stroke="#57606a" stroke-width="2"/>')
    # flange plate
    s.append(f'<rect x="{fl[0] - 18}" y="{fl[1]}" width="36" height="5" fill="#57606a"/>')
    # gripper: housing and fingers
    s.append(_box(fl[0] - 16, fl[1] + 5, 32, 52, "#57606a", "#eaeef2", 3))
    s.append(f'<rect x="{fl[0] - 14}" y="{fl[1] + 57}" width="6" height="50" fill="#8c959f"/>')
    s.append(f'<rect x="{fl[0] + 8}" y="{fl[1] + 57}" width="6" height="50" fill="#8c959f"/>')
    tcp = (fl[0], fl[1] + 110)
    # flange frame
    s.append(_t(fl[0] - 24, fl[1] - 8, "flange", 10, MUTED, "end"))
    # TCP frame (tool z points away from the flange, i.e. down here)
    s.append(_arrow(tcp[0], tcp[1], tcp[0], tcp[1] + 30, ACCENT, 1.8, head=6))
    s.append(_arrow(tcp[0], tcp[1], tcp[0] + 30, tcp[1], ACCENT, 1.8, head=6))
    s.append(f'<circle cx="{tcp[0]}" cy="{tcp[1]}" r="3.5" fill="{ACCENT}"/>')
    s.append(_t(tcp[0] - 8, tcp[1] + 4, "TCP of tool 1", 11, ACCENT, "end", bold=True))
    s.append(_t(tcp[0] + 4, tcp[1] + 42, "z", 10, ACCENT))
    s.append(_t(tcp[0] + 36, tcp[1] + 4, "x", 10, ACCENT))
    # tool dimension
    dx = fl[0] + 40
    s.append(f'<line x1="{fl[0] + 20}" y1="{fl[1]}" x2="{dx + 6}" y2="{fl[1]}" stroke="{ACCENT}" stroke-width="0.8"/>')
    s.append(_arrow(dx, fl[1], dx, tcp[1], ACCENT, 2.2, head=8))
    s.append(_t(dx + 8, (fl[1] + tcp[1]) / 2 - 4, "ToolData.Z", 11, ACCENT, bold=True, mono=True))
    s.append(_t(dx + 8, (fl[1] + tcp[1]) / 2 + 10, "(and X, Y, Rx, Ry, Rz)", 10, ACCENT))
    # centre of gravity of the load
    cg = (fl[0], fl[1] + 34)
    r = 7
    s.append(f'<circle cx="{cg[0]}" cy="{cg[1]}" r="{r}" fill="#ffffff" stroke="{GOLD}" stroke-width="1.8"/>')
    s.append(f'<path d="M {cg[0]} {cg[1] - r} A {r} {r} 0 0 1 {cg[0] + r} {cg[1]} L {cg[0]} {cg[1]} Z" fill="{GOLD}"/>')
    s.append(f'<path d="M {cg[0]} {cg[1] + r} A {r} {r} 0 0 1 {cg[0] - r} {cg[1]} L {cg[0]} {cg[1]} Z" fill="{GOLD}"/>')
    lx = fl[0] - 36
    s.append(f'<line x1="{fl[0] - 20}" y1="{fl[1]}" x2="{lx - 6}" y2="{fl[1]}" stroke="{GOLD}" stroke-width="0.8"/>')
    s.append(f'<line x1="{cg[0] - r}" y1="{cg[1]}" x2="{lx - 6}" y2="{cg[1]}" stroke="{GOLD}" stroke-width="0.8" stroke-dasharray="2 2"/>')
    s.append(_arrow(lx, fl[1], lx, cg[1], GOLD, 2.2, head=7))
    s.append(_t(lx - 8, cg[1] + 6, "LoadData.Z", 11, GOLD, "end", bold=True, mono=True))
    s.append(_t(lx - 8, cg[1] + 20, "centre of gravity, Mass", 10, GOLD, "end"))
    # LoadNo link
    s.append(f'<path d="M {dx + 70} {fl[1] + 14} C {dx + 70} {fl[1] - 30}, {cg[0] + 40} {fl[1] - 40}, {cg[0] + 10} {cg[1] - 8}" fill="none" stroke="{GOLD}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    s.append(_t(dx + 76, fl[1] + 2, "ToolData.LoadNo = 1", 10, GOLD, mono=True))
    s.append(_t(dx + 76, fl[1] + 15, "points to load 1", 10, GOLD))

    # three explanation boxes
    by, bh, bw = 396, 98, 232
    cols = [
        (20, ACCENT, PALE_BLUE, "Tool: ToolData (ToolNo)", [
            "X/Y/Z, Rx/Ry/Rz: TCP from the flange",
            "LoadNo: the load of this tool",
            "ExternalTCP TRUE: tool fixed in the cell",
            "ToolNo 0 = the flange itself",
        ]),
        (264, GOLD, PALE_GOLD, "Load: LoadData (LoadNo)", [
            "Mass [kg] of gripper and part",
            "X/Y/Z: centre of gravity from flange",
            "Rx/Ry/Rz, Ix/Iy/Iz: inertia",
            "LoadNo 0 cannot be read",
        ]),
        (508, ACCENT2, PALE_GREEN, "Frame: FrameData (FrameNo)", [
            "X/Y/Z, Rx/Ry/Rz: origin and turn",
            "relative to ReferenceFrame",
            "positions with FrameNo n refer to it",
            "FrameNo 0 = world",
        ]),
    ]
    for x, color, pale, title, rows in cols:
        s.append(_box(x, by, bw, bh, color, pale))
        s.append(_t(x + 10, by + 19, title, 12, color, bold=True))
        s.append(_lines(x + 10, by + 38, rows, 11, INK, 15))
    s.append(_t(20, by + bh + 22, "Read with number -1: the tool, frame or load the robot uses now; ToolNoReturn, FrameNoReturn, LoadNoReturn tell which one.", 11, MUTED))
    return card(W, by + bh + 36, "".join(s), "Tool, load and frame data")


# ------------------------------------------------------------------ PLC copy of tools, frames, loads


def fc_system_data_copy() -> str:
    """Read with ToolNo -1 fills the PLC copy; an accepted write updates it, a refused one not."""
    dur = 15.0
    s: list[str] = [
        _t(20, 30, "Read and write keep the PLC copy of the RobotTask in step (tools; frames and loads alike)", 14, INK, bold=True),
    ]
    # columns
    bx, bw = 20, 250          # block
    rx, rw = 520, 220         # robot controller
    top = 52
    # block box with three phases
    s.append(_box(bx, top, bw, 140, ACCENT, PALE_BLUE))
    phases = [
        (0.00, 0.40, "MC_ReadToolDataFB", ["ParCmd.ToolNo := -1", "UpdateSystemData = TRUE"]),
        (0.40, 0.72, "MC_WriteToolDataFB", ["ParCmd.ToolNo := 2", "ParCmd.ToolData := new values"]),
        (0.72, 1.00, "MC_WriteToolDataFB", ["ParCmd.ToolNo := 4", "values the robot refuses"]),
    ]
    for t0, t1, name, rows in phases:
        g = _t(bx + 12, top + 22, name, 12, ACCENT, bold=True)
        g += _lines(bx + 12, top + 44, rows, 11, INK, 16, mono=True)
        s.append(f'<g opacity="{_op0(t0, t1)}">{g}{_show(t0, t1, dur)}</g>')
    # outputs of the block
    outs = [
        (0.24, 0.40, ["Done", "OutCmd.ToolNoReturn = 3", "OutCmd.ToolData = tool 3"], ACCENT2),
        (0.56, 0.72, ["Done"], ACCENT2),
        (0.86, 1.00, ["Error (robot refused)"], WARN),
    ]
    for t0, t1, rows, color in outs:
        g = _t(bx + 12, top + 92, rows[0], 11, color, bold=True)
        g += _lines(bx + 12, top + 106, rows[1:], 10, INK, 13, mono=True)
        s.append(f'<g opacity="0">{g}{_show(t0, t1, dur)}</g>')

    # robot controller with stored tools
    s.append(_box(rx, top, rw, 168, ACCENT2, PALE_GREEN))
    s.append(_t(rx + 12, top + 22, "Robot controller: stored tools", 12, ACCENT2, bold=True))
    row_h = 24
    for i in range(1, 6):
        y = top + 32 + (i - 1) * row_h
        s.append(f'<rect x="{rx + 12}" y="{y}" width="{rw - 24}" height="{row_h - 4}" rx="3" fill="#ffffff" stroke="{LINE}"/>')

    def rc_row(i: int) -> float:
        return top + 32 + (i - 1) * row_h
    # phase effects on the robot side
    s.append(_flash(rx + 12, rc_row(3), rw - 24, row_h - 4, 0.12, 0.24, dur, "#aceebb"))
    s.append(_flash(rx + 12, rc_row(2), rw - 24, row_h - 4, 0.50, 0.72, dur, "#aceebb"))
    s.append(_flash(rx + 12, rc_row(4), rw - 24, row_h - 4, 0.80, 0.94, dur, "#ffcecb"))
    for i in range(1, 6):
        s.append(_t(rx + 20, rc_row(i) + 14, f"tool {i}", 11, INK))
    s.append(_t(rx + rw - 18, rc_row(3) + 14, "in use", 10, ACCENT2, "end", bold=True))
    s.append(_timed_text(rx + 80, rc_row(2) + 14, "new values stored", 0.50, 0.72, dur, size=10, fill=ACCENT2))
    s.append(_timed_text(rx + 80, rc_row(4) + 14, "refused, unchanged", 0.80, 1.0, dur, size=10, fill=WARN))

    # messages between block and robot
    ya, yb = top + 50, top + 86
    s.append(f'<line x1="{bx + bw}" y1="{ya}" x2="{rx}" y2="{ya}" stroke="{LINE}" stroke-dasharray="3 3"/>')
    s.append(f'<line x1="{bx + bw}" y1="{yb}" x2="{rx}" y2="{yb}" stroke="{LINE}" stroke-dasharray="3 3"/>')
    s.append(_packet(bx + bw + 50, ya, rx - 50, ya, 0.04, 0.12, dur, "ToolNo -1", ACCENT))
    s.append(_packet(rx - 70, yb, bx + bw + 70, yb, 0.14, 0.24, dur, "3 + ToolData", ACCENT2))
    s.append(_packet(bx + bw + 70, ya, rx - 70, ya, 0.42, 0.50, dur, "ToolNo 2 + data", ACCENT))
    s.append(_packet(rx - 50, yb, bx + bw + 50, yb, 0.50, 0.56, dur, "accepted", ACCENT2))
    s.append(_packet(bx + bw + 70, ya, rx - 70, ya, 0.74, 0.80, dur, "ToolNo 4 + data", ACCENT))
    s.append(_packet(rx - 50, yb, bx + bw + 50, yb, 0.80, 0.86, dur, "error", WARN))

    # PLC copy
    cy = 250
    s.append(_box(20, cy, 720, 104, MUTED, FILL))
    s.append(_t(32, cy + 20, "PLC copy: ToolData of MC_RobotTaskFB (Python: client.program.tools, C++: client.program().tools)", 12, INK, bold=True))
    cw, cg = 128, 10
    cells_y = cy + 34
    for i in range(1, 6):
        x = 32 + (i - 1) * (cw + cg)
        s.append(f'<rect x="{x}" y="{cells_y}" width="{cw}" height="56" rx="4" fill="#ffffff" stroke="{LINE}"/>')
        s.append(_t(x + 8, cells_y + 16, f"ToolData[{i}]", 11, INK, mono=True))
    def cell_x(i: int) -> float:
        return 32 + (i - 1) * (cw + cg)
    # initial state: tools 1..4 available with old values (synchronized at start-up), 5 not
    for i in range(1, 6):
        x = cell_x(i)
        if i == 5:
            s.append(_t(x + 8, cells_y + 34, "Available FALSE", 10, MUTED, mono=True))
            continue
        old = _t(x + 8, cells_y + 34, "Available TRUE", 10, MUTED, mono=True) + _t(x + 8, cells_y + 48, "Data: old", 10, MUTED, mono=True)
        new_t = {3: 0.30, 2: 0.62}.get(i)
        if new_t is None:
            s.append(old)
        else:
            s.append(f'<g>{old}<animate attributeName="opacity" values="1;0;1" keyTimes="0;{new_t:.4f};0.9999" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></g>')
            label = "Data: tool 3" if i == 3 else "Data: ParCmd"
            new = _t(x + 8, cells_y + 34, "Available TRUE", 10, ACCENT2, mono=True, bold=True) + _t(x + 8, cells_y + 48, label, 10, ACCENT2, mono=True, bold=True)
            s.append(f'<g opacity="0">{new}{_show(new_t, 0.9999, dur)}</g>')
    s.append(_flash(cell_x(3) - 2, cells_y - 2, cw + 4, 60, 0.30, 0.36, dur, "#aceebb").replace('fill="#aceebb"', 'fill="none" stroke="#1a7f37" stroke-width="2.5"'))
    s.append(_flash(cell_x(2) - 2, cells_y - 2, cw + 4, 60, 0.62, 0.68, dur, "#aceebb").replace('fill="#aceebb"', 'fill="none" stroke="#1a7f37" stroke-width="2.5"'))
    s.append(_flash(cell_x(4) - 2, cells_y - 2, cw + 4, 60, 0.88, 0.96, dur, "#ffcecb").replace('fill="#ffcecb"', 'fill="none" stroke="#cf222e" stroke-width="2.5" stroke-dasharray="5 3"'))
    # copy arrows from the block to the cells
    s.append(_packet(bx + 125, top + 152, cell_x(3) + cw / 2, cells_y - 14, 0.25, 0.30, dur, "index ToolNoReturn = 3", ACCENT2))
    s.append(_packet(bx + 125, top + 152, cell_x(2) + cw / 2, cells_y - 14, 0.57, 0.62, dur, "index ToolNo = 2", ACCENT2))
    s.append(_timed_text(cell_x(4) + cw / 2, cells_y - 6, "copy unchanged", 0.88, 1.0, dur, size=11, fill=WARN, anchor="middle", bold=True))
    # notes
    ny = cy + 124
    s.append(_t(20, ny, "Read: the copy is written only with UpdateSystemData = TRUE and only when the read is Done.", 11, MUTED))
    s.append(_t(20, ny + 16, "No array element for the number: warning WARN_SAVE_TOOL_FAILED (WARN_SAVE_FRAME_FAILED, WARN_SAVE_LOAD_FAILED).", 11, MUTED))
    s.append(_t(20, ny + 32, "Write: the copy takes the values of ParCmd once the robot has accepted them (Done).", 11, MUTED))
    return card(W, ny + 46, "".join(s), "PLC copy of tools, frames and loads")


# ------------------------------------------------------------------ dynamics


def _vprofile(x0: float, y0: float, w: float, h: float, acc_frac: float, vtop: float) -> str:
    """Polyline of a trapezoidal velocity profile; acc_frac = share of time for each ramp."""
    pts = [(0.0, 0.0), (acc_frac, vtop), (1.0 - acc_frac, vtop), (1.0, 0.0)]
    return " ".join(f"{x0 + w * a:.1f},{y0 + h - h * v:.1f}" for a, v in pts)


def fc_dynamics_chain() -> str:
    """From VelocityRate in % to a speed in mm/s, and which block sets which step."""
    s: list[str] = [
        _t(20, 30, "How a rate in % becomes a speed: which block sets which step", 14, INK, bold=True),
    ]
    # stage columns
    stages = [
        (20, 150, "motion block", "MC_Move...FB", ACCENT),
        (196, 170, "default dynamics", "MC_Read/WriteRobot-", ACCENT2),
        (392, 170, "reference dynamics", "MC_Read/WriteRobot-", PURPLE),
        (588, 152, "speed override", "MC_ChangeSpeed-", GOLD),
    ]
    sub2 = ["ParCmd.VelocityRate", "DefaultDynamicsFB", "ReferenceDynamicsFB", "OverrideFB"]
    hy = 50
    for (x, w, title, blk, color), b2 in zip(stages, sub2):
        s.append(_box(x, hy, w, 44, color, "#ffffff"))
        s.append(_t(x + w / 2, hy + 16, title, 12, color, "middle", bold=True))
        s.append(_t(x + w / 2, hy + 31, blk if blk != "MC_Move...FB" else "MC_Move...FB", 10, MUTED, "middle", mono=True))
        s.append(_t(x + w / 2, hy + 42, b2 if blk != "MC_Move...FB" else "", 10, MUTED, "middle", mono=True))
    # rows
    rows = [
        ("VelocityRate = -1", "use default: 30 %", "x 1000 mm/s = 300 mm/s", "x 50 % = 150 mm/s", True),
        ("VelocityRate = 80 %", "not used", "x 1000 mm/s = 800 mm/s", "x 50 % = 400 mm/s", False),
    ]
    ry0 = 118
    for k, (a, b, c, d, uses_default) in enumerate(rows):
        y = ry0 + k * 44
        vals = [a, b, c, d]
        for (x, w, _, _, color), v in zip(stages, vals):
            muted = v == "not used"
            fill = FILL if muted else "#ffffff"
            s.append(_box(x, y, w, 30, LINE if muted else color, fill, 15))
            s.append(_t(x + w / 2, y + 19, v, 11, MUTED if muted else INK, "middle", mono=True))
        for i in range(3):
            x1 = stages[i][0] + stages[i][1]
            x2 = stages[i + 1][0]
            if i == 0 and not uses_default:
                xb = stages[2][0]
                s.append(f'<path d="M {x1 - 30} {y + 30} C {x1 - 20} {y + 46}, {xb + 10} {y + 46}, {xb + 24} {y + 33}" fill="none" stroke="{MUTED}" stroke-width="1.4"/>')
                s.append(f'<polygon points="{xb + 26},{y + 31} {xb + 17},{y + 33} {xb + 23},{y + 39}" fill="{MUTED}"/>')
                continue
            if i == 1 and not uses_default:
                continue
            s.append(_arrow(x1 + 2, y + 15, x2 - 2, y + 15, MUTED, 1.4, head=6))
    ny = ry0 + 2 * 44 + 18
    s.append(_t(20, ny, "The rate refers to the reference: 100 % = VelocityReference. Acceleration, deceleration and jerk work the same way", 11, MUTED))
    s.append(_t(20, ny + 15, "(AccelerationRate x AccelerationReference, ...). Start value of the override in MC_ChangeSpeedOverrideFB: 10 %.", 11, MUTED))

    # -1 / 0 panel of the write blocks
    py = ny + 34
    ph = 232
    s.append(_box(20, py, 720, ph, ACCENT2, PALE_BLUE))
    s.append(_t(32, py + 20, "Writing dynamics: -1 keeps a value, 0 sets the robot's minimal value", 12, ACCENT2, bold=True))
    s.append(_t(32, py + 36, "Only VelocityRate := 30.0 set in MC_WriteRobotDefaultDynamicsFB - the other three keep their start value -1.0:", 11, INK))
    gx, gw, gh = 52, 300, 90
    gy = py + 70
    panels = [
        (gx, "AccelerationRate, DecelerationRate, JerkRate = -1.0", "unchanged: normal ramps", ACCENT2, 0.12),
        (gx + 360, "set to 0.0 on purpose", "0 %: the robot's internal minimal value", WARN, 0.42),
    ]
    for x, head, note, color, ramp in panels:
        s.append(_t(x, gy - 16, head, 11, color, bold=True, mono=False))
        s.append(f'<line x1="{x}" y1="{gy + gh}" x2="{x + gw}" y2="{gy + gh}" stroke="{MUTED}"/>')
        s.append(f'<line x1="{x}" y1="{gy}" x2="{x}" y2="{gy + gh}" stroke="{MUTED}"/>')
        s.append(_t(x - 6, gy + 10, "v", 11, MUTED, "end"))
        s.append(_t(x + gw, gy + gh + 14, "t", 11, MUTED, "end"))
        s.append(f'<polyline points="{_vprofile(x, gy, gw * ((1.0 - 0.42) / (1.0 - ramp) if ramp < 0.2 else 1.0), gh, ramp, 0.8)}" fill="{FILL}" stroke="{color}" stroke-width="2"/>')
        s.append(_t(x + 8, gy + gh + 28, note, 11, color))
    s.append(_t(gx + 360 + gw, gy + 6, "very slow ramps,", 10, WARN, "end"))
    s.append(_t(gx + 360 + gw, gy + 19, "or the robot refuses 0", 10, WARN, "end"))
    s.append(_t(32, py + ph - 14, "MC_WriteRobotReferenceDynamicsFB alike. The data sets of the RobotTask (the PLC copy) start with 0.0 - see RobotTask.", 11, INK))
    return card(W, py + ph + 14, "".join(s), "From rate to speed")


# ------------------------------------------------------------------ user data registers


def fc_registers() -> str:
    """Write two registers, the robot program uses them and changes one, then read two."""
    dur = 14.0
    s: list[str] = [
        _t(20, 30, "Registers: Index[i] selects the register, Values[i] carries its value", 14, INK, bold=True),
    ]
    # PLC blocks (left)
    bx, bw = 20, 270
    ent_h = 18

    def block(y: float, name: str, cols: tuple[str, str], entries: list[tuple[str, str]], color: str) -> list[float]:
        h = 38 + ent_h * len(entries) + 8
        s.append(_box(bx, y, bw, h, color, PALE_BLUE if color == ACCENT else PALE_GREEN))
        s.append(_t(bx + 12, y + 18, name, 12, color, bold=True))
        s.append(_t(bx + 12, y + 34, "i", 10, MUTED, mono=True))
        s.append(_t(bx + 40, y + 34, cols[0], 10, MUTED, mono=True))
        s.append(_t(bx + 150, y + 34, cols[1], 10, MUTED, mono=True))
        ys = []
        for i, (a, b) in enumerate(entries):
            yy = y + 38 + i * ent_h
            ys.append(yy + ent_h / 2)
            s.append(f'<rect x="{bx + 8}" y="{yy}" width="{bw - 16}" height="{ent_h - 2}" rx="2" fill="#ffffff" stroke="{LINE}"/>')
            s.append(_t(bx + 12, yy + 12, str(i) if i < 3 else "...", 10, MUTED, mono=True))
            s.append(_t(bx + 40, yy + 12, a, 11, INK if a not in ("0", "") else MUTED, mono=True))
            if b:
                s.append(_t(bx + 150, yy + 12, b, 11, INK if b != "0" else MUTED, mono=True))
        return ys

    wy = 50
    w_rows = block(wy, "MC_WriteIntegersFB", ("ParCmd.Index", "ParCmd.Values"),
                   [("1", "42"), ("5", "7"), ("0", "0  (not used)"), ("0", "0")], ACCENT)
    ry = 196
    r_rows = block(ry, "MC_ReadIntegersFB", ("ParCmd.Index", "OutCmd.Values"),
                   [("5", ""), ("3", ""), ("0", ""), ("0", "")], ACCENT2)
    # read results appear
    for k, (yy, val) in enumerate(zip(r_rows[:2], ("7", "12"))):
        s.append(_timed_text(bx + 150, yy + 3, val, 0.74, 1.0, dur, size=11, fill=ACCENT2, mono=True, bold=True))
    s.append(_timed_text(bx + 150, r_rows[2] + 3, "0", 0.74, 1.0, dur, size=11, fill=MUTED, mono=True))

    # registers (middle)
    gx, gw = 380, 150
    gy = 50
    reg_h = 26
    s.append(_box(gx, gy, gw, 34 + 8 * reg_h + 6, ACCENT2, PALE_GREEN))
    s.append(_t(gx + gw / 2, gy + 20, "integer registers", 12, ACCENT2, "middle", bold=True))

    def reg_y(n: int) -> float:
        return gy + 30 + (n - 1) * reg_h

    initial = {1: "0", 2: "0", 3: "0", 4: "0", 5: "0", 6: "0", 7: "0", 8: "0"}
    changes = {1: [(0.22, "42")], 5: [(0.22, "7")], 3: [(0.52, "12")]}
    for n in range(1, 9):
        y = reg_y(n)
        s.append(f'<rect x="{gx + 8}" y="{y}" width="{gw - 16}" height="{reg_h - 4}" rx="3" fill="#ffffff" stroke="{LINE}"/>')
        s.append(_t(gx + 16, y + 15, f"{n}", 11, MUTED, mono=True))
        if n in changes:
            t_new, v_new = changes[n][0]
            s.append(_timed_text(gx + gw - 16, y + 15, initial[n], 0.0, t_new, dur, size=11, fill=MUTED, anchor="end", mono=True))
            s.append(_flash(gx + 8, y, gw - 16, reg_h - 4, t_new, t_new + 0.05, dur, "#aceebb"))
            s.append(_timed_text(gx + gw - 16, y + 15, v_new, t_new, 1.0, dur, size=11, fill=ACCENT2, anchor="end", mono=True, bold=True))
        else:
            s.append(_t(gx + gw - 16, y + 15, initial[n], 11, MUTED, "end", mono=True))
    s.append(_t(gx + gw / 2, reg_y(8) + reg_h + 18, "numbering and count: robot-specific", 10, MUTED, "middle"))

    # lines from entries to registers (write)
    for yy, n, t0 in ((w_rows[0], 1, 0.08), (w_rows[1], 5, 0.08)):
        ln = _arrow(bx + bw, yy, gx + 8, reg_y(n) + (reg_h - 4) / 2, ACCENT, 1.8, head=7)
        s.append(f'<g opacity="0">{ln}{_show(t0, 0.30, dur)}</g>')
    s.append(_packet(bx + bw + 30, w_rows[0], gx - 10, reg_y(1) + 11, 0.08, 0.22, dur, "42", ACCENT))
    s.append(_packet(bx + bw + 30, w_rows[1], gx - 10, reg_y(5) + 11, 0.08, 0.22, dur, "7", ACCENT))
    # read
    for yy, n in ((r_rows[0], 5), (r_rows[1], 3)):
        ln = _arrow(gx + 8, reg_y(n) + (reg_h - 4) / 2, bx + bw, yy, ACCENT2, 1.8, head=7)
        s.append(f'<g opacity="0">{ln}{_show(0.60, 0.86, dur)}</g>')
    s.append(_packet(gx - 10, reg_y(5) + 11, bx + bw + 30, r_rows[0], 0.62, 0.74, dur, "7", ACCENT2))
    s.append(_packet(gx - 10, reg_y(3) + 11, bx + bw + 30, r_rows[1], 0.62, 0.74, dur, "12", ACCENT2))

    # robot program (right)
    px, pw = 580, 160
    s.append(_box(px, 50, pw, 136, MUTED, FILL))
    s.append(_t(px + 10, 70, "robot program or", 12, INK, bold=True))
    s.append(_t(px + 10, 85, "trigger action", 12, INK, bold=True))
    s.append(_timed_text(px + 10, 112, "reads register 1:", 0.30, 1.0, dur, size=11, fill=INK))
    s.append(_timed_text(px + 10, 126, "part type 42", 0.30, 1.0, dur, size=11, fill=ACCENT, bold=True))
    s.append(_timed_text(px + 10, 152, "writes register 3:", 0.46, 1.0, dur, size=11, fill=INK))
    s.append(_timed_text(px + 10, 166, "result 12", 0.46, 1.0, dur, size=11, fill=PURPLE, bold=True))
    s.append(f'<g opacity="0">{_arrow(gx + gw - 8, reg_y(1) + 11, px, 118, ACCENT, 1.4, "4 3")}{_show(0.30, 0.46, dur)}</g>')
    s.append(f'<g opacity="0">{_arrow(px, 158, gx + gw - 8, reg_y(3) + 11, PURPLE, 1.4, "4 3")}{_show(0.46, 0.60, dur)}</g>')

    ny = 350
    for i, line in enumerate((
        "Entries with Index 0 are not used (keep their value 0). One block reads or writes up to 7 registers.",
        "MC_ReadRealsFB and MC_WriteRealsFB work the same way with the REAL registers of the robot.",
        "When the robot reads or writes them (PARALLEL, BUFFERED, CONTINUOUS, triggers) is set with ProcessingMode.",
    )):
        s.append(_t(20, ny + i * 16, line, 11, MUTED))
    return card(W, ny + 3 * 16 + 4, "".join(s), "User data registers")


# ------------------------------------------------------------------ robot I/O


def fc_robot_io() -> str:
    """Analog input, analog output and digital outputs of the robot controller and their blocks."""
    dur = 12.0
    n = 120
    s: list[str] = [
        _t(20, 30, "Signals wired to the robot: the PLC reads and writes them through the robot controller", 14, INK, bold=True),
    ]
    px, pw = 20, 250     # PLC blocks
    rx, rw = 330, 150    # robot controller terminals
    dx, dw = 540, 200    # devices
    s.append(_t(px, 52, "PLC", 12, ACCENT, bold=True))
    s.append(_t(rx, 52, "robot controller", 12, ACCENT2, bold=True))
    s.append(_t(dx, 52, "device on the robot", 12, MUTED, bold=True))

    # ---- row 1: analog input
    y1 = 64
    s.append(_box(px, y1, pw, 56, ACCENT, PALE_BLUE))
    s.append(_t(px + 10, y1 + 18, "MC_ReadAnalogInputFB", 12, ACCENT, bold=True))
    s.append(_t(px + 10, y1 + 34, "ParCmd.Index := 1", 10, INK, mono=True))
    s.append(_box(rx, y1 + 8, rw, 40, ACCENT2, PALE_GREEN))
    s.append(_t(rx + rw / 2, y1 + 33, "analog input 1", 11, ACCENT2, "middle", bold=True))
    s.append(_box(dx, y1, dw, 56, MUTED, FILL))
    s.append(_t(dx + 10, y1 + 18, "pressure sensor", 11, INK))
    # sensor signal (sparkline) and the value read in CONTINUOUS mode
    sx, sw, sh = dx + 10, dw - 20, 26

    def sig(t: float) -> float:
        return 0.5 + 0.3 * math.sin(2 * math.pi * t) + 0.12 * math.sin(6 * math.pi * t + 0.7)

    pts = " ".join(f"{sx + sw * i / n:.1f},{y1 + 50 - sh * sig(i / n):.1f}" for i in range(n + 1))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{MUTED}" stroke-width="1.5"/>')
    s.append(_cursor(sx, sx + sw, y1 + 22, y1 + 52, dur))
    s.append(_arrow(dx, y1 + 28, rx + rw, y1 + 28, MUTED, 1.6))
    s.append(_arrow(rx, y1 + 28, px + pw, y1 + 28, ACCENT2, 1.6))
    # value text that follows the signal (discrete steps, in volt)
    steps = 12
    vals = ";".join(f"{2.0 + 6.0 * sig(k / steps):.1f} V" for k in range(steps))
    kt = ";".join(f"{k / steps:.4f}" for k in range(steps))
    # SMIL cannot animate text content - use one text per step
    for k in range(steps):
        t0, t1 = k / steps, (k + 1) / steps
        s.append(_timed_text(px + 10, y1 + 49, f"OutCmd.Value = {2.0 + 6.0 * sig(t0):.1f}, Unit = VOLT", t0, t1, dur, size=10, fill=ACCENT2, mono=True, bold=True))
    del vals, kt

    # ---- row 2: analog output, written and read back
    y2 = 140
    s.append(_box(px, y2, pw, 50, ACCENT, PALE_BLUE))
    s.append(_t(px + 10, y2 + 18, "MC_WriteAnalogOutputFB", 12, ACCENT, bold=True))
    s.append(_t(px + 10, y2 + 36, "Index 1, Value 4.5, Unit VOLT", 10, INK, mono=True))
    s.append(_box(px, y2 + 58, pw, 50, ACCENT2, PALE_GREEN))
    s.append(_t(px + 10, y2 + 76, "MC_ReadAnalogOutputFB", 12, ACCENT2, bold=True))
    s.append(_timed_text(px + 10, y2 + 94, "OutCmd.Value = 0.0", 0.0, 0.30, dur, size=10, fill=MUTED, mono=True))
    s.append(_timed_text(px + 10, y2 + 94, "OutCmd.Value = 4.5, Unit = VOLT", 0.30, 1.0, dur, size=10, fill=ACCENT2, mono=True, bold=True))
    s.append(_box(rx, y2 + 30, rw, 40, ACCENT2, PALE_GREEN))
    s.append(_t(rx + rw / 2, y2 + 55, "analog output 1", 11, ACCENT2, "middle", bold=True))
    s.append(_arrow(px + pw, y2 + 25, rx, y2 + 42, ACCENT, 1.6))
    s.append(_arrow(rx, y2 + 60, px + pw, y2 + 82, ACCENT2, 1.6))
    s.append(_arrow(rx + rw, y2 + 50, dx, y2 + 50, ACCENT2, 1.6))
    s.append(_packet(px + pw + 10, y2 + 27, rx - 12, y2 + 40, 0.10, 0.22, dur, "4.5 V", ACCENT))
    s.append(_box(dx, y2 + 22, dw, 56, MUTED, FILL))
    s.append(_t(dx + 10, y2 + 40, "dispensing pump", 11, INK))
    # output level bar
    s.append(f'<rect x="{dx + 10}" y="{y2 + 52}" width="{dw - 20}" height="12" rx="3" fill="#ffffff" stroke="{LINE}"/>')
    bar_full = dw - 20
    s.append(
        f'<rect x="{dx + 10}" y="{y2 + 52}" width="0" height="12" rx="3" fill="{ACCENT2}" opacity="0.7">'
        f'<animate attributeName="width" values="0;0;{bar_full * 0.45:.1f};{bar_full * 0.45:.1f}" keyTimes="0;0.22;0.26;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    s.append(_timed_text(dx + dw - 10, y2 + 40, "4.5 V", 0.24, 1.0, dur, size=11, fill=ACCENT2, anchor="end", bold=True))

    # ---- row 3: digital outputs byte 1
    y3 = 272
    s.append(_box(px, y3, pw, 70, ACCENT2, PALE_GREEN))
    s.append(_t(px + 10, y3 + 18, "MC_ReadDigitalOutputsFB", 12, ACCENT2, bold=True))
    s.append(_t(px + 10, y3 + 36, "ParCmd.Index[0] := 1", 10, INK, mono=True))
    s.append(_box(rx, y3, rw + 60, 92, ACCENT2, PALE_GREEN))
    s.append(_t(rx + 10, y3 + 18, "digital outputs 1 ... 8 (byte 1)", 11, ACCENT2, bold=True))
    # bit cells: output 8 left ... output 1 right (bit 7 .. bit 0)
    cw = 22
    cx0 = rx + 12
    states = {1: [(0.0, 0.45, 1), (0.45, 1.0, 1)], 3: [(0.0, 0.45, 0), (0.45, 1.0, 1)]}
    for j in range(8):
        out_no = 8 - j
        x = cx0 + j * cw
        s.append(f'<rect x="{x}" y="{y3 + 28}" width="{cw - 3}" height="22" rx="3" fill="#ffffff" stroke="{LINE}"/>')
        s.append(_t(x + (cw - 3) / 2, y3 + 62, str(out_no), 9, MUTED, "middle"))
        s.append(_t(x + (cw - 3) / 2, y3 + 76, f"{7 - j}", 9, PURPLE, "middle"))
        if out_no == 1:
            s.append(f'<rect x="{x}" y="{y3 + 28}" width="{cw - 3}" height="22" rx="3" fill="{ACCENT2}" opacity="0.75"/>')
            s.append(_t(x + (cw - 3) / 2, y3 + 43, "1", 11, "#ffffff", "middle", bold=True))
        elif out_no == 3:
            s.append(_timed_text(x + (cw - 3) / 2, y3 + 43, "0", 0.0, 0.5, dur, size=11, fill=MUTED, anchor="middle"))
            s.append(f'<rect x="{x}" y="{y3 + 28}" width="{cw - 3}" height="22" rx="3" fill="{ACCENT2}" opacity="0">{_show(0.5, 1.0, dur)}</rect>')
            s.append(_timed_text(x + (cw - 3) / 2, y3 + 43, "1", 0.5, 1.0, dur, size=11, fill="#ffffff", anchor="middle", bold=True))
        else:
            s.append(_t(x + (cw - 3) / 2, y3 + 43, "0", 11, MUTED, "middle"))
    s.append(_t(cx0 + 8 * cw + 2, y3 + 62, "output", 9, MUTED))
    s.append(_t(cx0 + 8 * cw + 2, y3 + 76, "bit", 9, PURPLE))
    s.append(_t(rx + 10, y3 + 90 - 2 + 14, "", 9, MUTED))
    s.append(_arrow(rx, y3 + 40, px + pw, y3 + 40, ACCENT2, 1.6))
    s.append(_timed_text(px + 10, y3 + 56, "OutCmd.Values[0] = 2#0000_0001", 0.0, 0.5, dur, size=10, fill=ACCENT2, mono=True, bold=True))
    s.append(_timed_text(px + 10, y3 + 56, "OutCmd.Values[0] = 2#0000_0101", 0.5, 1.0, dur, size=10, fill=ACCENT2, mono=True, bold=True))
    s.append(_box(dx + 60, y3 + 8, dw - 60, 56, MUTED, FILL))
    s.append(_t(dx + 70, y3 + 26, "output 1: gripper valve", 10, INK))
    s.append(_t(dx + 70, y3 + 42, "output 3: blow-off", 10, INK))
    s.append(_timed_text(dx + 70, y3 + 58, "switched by the robot", 0.5, 1.0, dur, size=10, fill=ACCENT2))
    s.append(_arrow(rx + rw + 60, y3 + 36, dx + 60, y3 + 36, ACCENT2, 1.6))

    ny = y3 + 112
    for i, line in enumerate((
        "Inputs come from the device, outputs go to it; the PLC reads both through the robot (CONTINUOUS: a new value on every change).",
        "Index[i] = 1 reads outputs 1 ... 8, Index[i] = 2 outputs 9 ... 16; bit 0 of Values[i] is the first output of the byte.",
        "Which inputs and outputs exist, their numbers and the scaling of analog values are set on the robot.",
    )):
        s.append(_t(20, ny + i * 16, line, 11, MUTED))
    return card(W, ny + 3 * 16 + 4, "".join(s), "Analog and digital I/O of the robot")


# ------------------------------------------------------------------ TCP velocity


def fc_tcp_velocity() -> str:
    """Linear move, then a reorientation about the TCP: the speed depends on the ToolNo read."""
    dur = 12.0
    n = 240
    L_tool, L_hand = 110.0, 34.0
    l1, l2 = 150.0, 140.0
    base = (70.0, 330.0)
    shoulder = (base[0], base[1] - 60.0)
    y_tcp = 280.0

    phases = [
        (0.04, 0.30, "move", 210.0, 330.0),
        (0.36, 0.58, "rot", 0.0, 42.0),
        (0.64, 0.80, "rot", 42.0, 0.0),
        (0.84, 0.98, "move", 330.0, 210.0),
    ]

    def state(t: float) -> tuple[float, float]:
        x, a = 210.0, 0.0
        for t0, t1, kind, v0, v1 in phases:
            if t < t0:
                break
            tau = min(1.0, (t - t0) / (t1 - t0))
            val = v0 + (v1 - v0) * _profile(tau)
            if kind == "move":
                x = val
            else:
                a = val
        return x, a

    frames = []
    for i in range(n + 1):
        t = i / n
        x, a = state(t)
        ar = math.radians(a)
        tcp = (x, y_tcp)
        fl = (x - L_tool * math.sin(ar), y_tcp - L_tool * math.cos(ar))
        wr = (fl[0] - L_hand * math.sin(ar), fl[1] - L_hand * math.cos(ar))
        # 2-link IK shoulder -> wrist (elbow up)
        ddx, ddy = wr[0] - shoulder[0], wr[1] - shoulder[1]
        d = min(l1 + l2 - 1e-6, math.hypot(ddx, ddy))
        phi = math.atan2(ddy, ddx)
        cos_b = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
        b = math.acos(max(-1.0, min(1.0, cos_b)))
        el = (shoulder[0] + l1 * math.cos(phi - b), shoulder[1] + l1 * math.sin(phi - b))
        frames.append({"tcp": tcp, "fl": fl, "wr": wr, "el": el})

    # speeds (finite differences, px per loop fraction)
    def speeds(key: str) -> list[float]:
        out = []
        for i in range(n + 1):
            a, b = frames[max(0, i - 1)][key], frames[min(n, i + 1)][key]
            out.append(math.hypot(b[0] - a[0], b[1] - a[1]))
        return out

    v_tcp, v_fl = speeds("tcp"), speeds("fl")
    vmax = max(max(v_tcp), max(v_fl))

    s: list[str] = [
        _t(20, 30, "ActualTCPVelocity depends on the ToolNo you read with, not only on the motion", 14, INK, bold=True),
        _t(20, 48, "The robot moves with tool 1 active: first a linear move, then a reorientation about the TCP.", 11, MUTED),
    ]
    # floor and work piece
    s.append(f'<line x1="20" y1="{base[1]}" x2="400" y2="{base[1]}" stroke="{MUTED}"/>')
    s.append(f'<rect x="{base[0] - 26}" y="{base[1] - 12}" width="52" height="12" rx="2" fill="#57606a"/>')
    s.append(f'<line x1="190" y1="{y_tcp + 4}" x2="360" y2="{y_tcp + 4}" stroke="{LINE}" stroke-width="6"/>')

    def pts(f) -> str:  # type: ignore[no-untyped-def]
        return " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in (shoulder, f["el"], f["wr"], f["fl"]))

    vals_arm = ";".join(pts(f) for f in frames)
    s.append(f'<polyline points="{base[0]},{base[1] - 12} {shoulder[0]},{shoulder[1]}" stroke="#8c959f" stroke-width="14" stroke-linecap="round"/>')
    s.append(f'<polyline points="{pts(frames[0])}" fill="none" stroke="#8c959f" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">'
             f'<animate attributeName="points" values="{vals_arm}" dur="{dur}s" repeatCount="indefinite"/></polyline>')
    vals_tool = ";".join(f'{f["fl"][0]:.1f},{f["fl"][1]:.1f} {f["tcp"][0]:.1f},{f["tcp"][1]:.1f}' for f in frames)
    f0 = frames[0]
    s.append(f'<polyline points="{f0["fl"][0]:.1f},{f0["fl"][1]:.1f} {f0["tcp"][0]:.1f},{f0["tcp"][1]:.1f}" fill="none" stroke="{ACCENT}" stroke-width="5" stroke-linecap="round">'
             f'<animate attributeName="points" values="{vals_tool}" dur="{dur}s" repeatCount="indefinite"/></polyline>')
    for key, r, color in (("el", 7, "#57606a"), ("wr", 6, "#57606a"), ("fl", 6, PURPLE), ("tcp", 5, ACCENT)):
        v = ";".join(f"{f[key][0]:.1f},{f[key][1]:.1f}" for f in frames)
        fill = "#ffffff" if key in ("el", "wr") else color
        s.append(f'<g><circle cx="0" cy="0" r="{r}" fill="{fill}" stroke="{color}" stroke-width="2"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{v}" dur="{dur}s" repeatCount="indefinite"/></g>')
    # moving labels
    for key, text, color, ddx, ddy in (("fl", "flange (ToolNo 0)", PURPLE, 10, -6), ("tcp", "TCP of tool 1", ACCENT, 8, 20)):
        v = ";".join(f"{f[key][0] + ddx:.1f},{f[key][1] + ddy:.1f}" for f in frames)
        s.append(f'<g>{_t(0, 0, text, 11, color, bold=True)}<animateTransform attributeName="transform" type="translate" values="{v}" dur="{dur}s" repeatCount="indefinite"/></g>')

    # speed plots
    x0, pw = 470, 260
    lane_h, gap = 70, 44
    top = 80
    lanes = [
        ("read with ToolNo 1: speed of the TCP", v_tcp, ACCENT),
        ("read with ToolNo 0: speed of the flange", v_fl, PURPLE),
    ]
    for k, (title, vs, color) in enumerate(lanes):
        y = top + k * (lane_h + gap)
        s.append(_t(x0, y - 8, title, 11, color, bold=True))
        s.append(f'<line x1="{x0}" y1="{y + lane_h}" x2="{x0 + pw}" y2="{y + lane_h}" stroke="{MUTED}"/>')
        s.append(f'<line x1="{x0}" y1="{y}" x2="{x0}" y2="{y + lane_h}" stroke="{MUTED}"/>')
        s.append(_t(x0 - 4, y + 10, "v", 11, MUTED, "end"))
        p = " ".join(f"{x0 + pw * i / n:.1f},{y + lane_h - (lane_h - 6) * v / vmax:.1f}" for i, v in enumerate(vs))
        s.append(f'<polyline points="{x0},{y + lane_h} {p} {x0 + pw},{y + lane_h}" fill="{FILL}" stroke="{color}" stroke-width="2"/>')
        s.append(_reveal(x0 + 1, x0 + pw + 4, y - 2, lane_h + 1, dur))
    # phase labels under the plots
    yb = top + 2 * (lane_h + gap) - gap + 18
    for t0, t1, kind, _, _ in phases:
        xm = x0 + pw * (t0 + t1) / 2
        s.append(_t(xm, yb, "linear" if kind == "move" else "reorient", 10, MUTED, "middle"))
    s.append(_t(x0 + pw, yb + 16, "time", 10, MUTED, "end"))
    s.append(_cursor(x0, x0 + pw, top - 4, top + 2 * (lane_h + gap) - gap + 2, dur))

    ny = 362
    for i, line in enumerate((
        "Linear move: flange and TCP have the same speed. Reorientation about the TCP: the TCP stands still (0 mm/s),",
        "the flange moves. ToolNo and FrameNo of the block only choose what is measured; the active tool does not change.",
    )):
        s.append(_t(20, ny + i * 16, line, 11, MUTED))
    return card(W, ny + 2 * 16 + 6, "".join(s), "TCP velocity and ToolNo")


# ------------------------------------------------------------------ software limits


def fc_sw_limits() -> str:
    """Top view of J1 with its limits; a write that needs a restart before the new limit applies."""
    dur = 14.0
    n = 280
    cx, cy, R = 215.0, 200.0, 112.0
    lower_deg, upper_old, upper_new = -150.0, 120.0, 170.0
    t_done, t_restart_on, t_restart_off = 0.40, 0.60, 0.70

    # joint angle over time (deg); 0 deg points to the right, positive counter-clockwise
    moves = [(0.04, 0.20, 0.0, 90.0), (0.78, 0.92, 90.0, 160.0), (0.94, 0.995, 160.0, 0.0)]

    def j1(t: float) -> float:
        a = 0.0
        for t0, t1, a0, a1 in moves:
            if t < t0:
                break
            a = a0 + (a1 - a0) * _profile((t - t0) / (t1 - t0))
        return a

    def pt(deg: float, r: float) -> tuple[float, float]:
        return cx + r * math.cos(math.radians(deg)), cy - r * math.sin(math.radians(deg))

    def sector(a0: float, a1: float, r: float) -> str:
        p0, p1 = pt(a0, r), pt(a1, r)
        large = 1 if (a1 - a0) % 360 > 180 else 0
        return f"M {cx} {cy} L {p0[0]:.1f} {p0[1]:.1f} A {r} {r} 0 {large} 0 {p1[0]:.1f} {p1[1]:.1f} Z"

    s: list[str] = [
        _t(20, 30, "Software limits of J1 (top view) and a new upper limit that needs a restart", 14, INK, bold=True),
    ]
    # allowed range, old and new
    s.append(f'<path d="{sector(upper_old, 360 + lower_deg, R)}" fill="{PALE_RED}" stroke="{WARN}" stroke-width="1"/>')
    s.append(f'<path d="{sector(lower_deg, upper_old, R)}" fill="{PALE_GREEN}" stroke="{ACCENT2}" stroke-width="1"/>')
    s.append(f'<path d="{sector(upper_old, upper_new, R)}" fill="{PALE_GREEN}" stroke="{ACCENT2}" stroke-width="1" opacity="0">{_show(t_restart_off, 0.9999, dur)}</path>')
    for deg, name, t0, t1, color in (
        (lower_deg, "J1LowerLimit|-150°", 0.0, 1.0, ACCENT2),
        (upper_old, "J1UpperLimit|120°", 0.0, t_restart_off, ACCENT2),
        (upper_new, "J1UpperLimit|170°", t_restart_off, 0.9999, ACCENT2),
    ):
        p = pt(deg, R + 4)
        q = pt(deg, R)
        anchor = "start" if p[0] > cx else "end"
        line = f'<line x1="{cx}" y1="{cy}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{color}" stroke-width="2"/>'
        n1, n2 = name.split("|")
        lx = p[0] + (4 if anchor == "start" else -4)
        ly = p[1] + (10 if p[1] > cy else -14)
        lab = _t(lx, ly, n1, 11, color, anchor, bold=True) + _t(lx, ly + 13, n2, 11, color, anchor, bold=True)
        if t0 <= 0.0 and t1 >= 1.0:
            s.append(line + lab)
        else:
            s.append(f'<g opacity="{_op0(t0, t1)}">{line}{lab}{_show(t0, t1, dur)}</g>')
    na = pt(193.0, 66)
    s.append(_t(na[0], na[1] + 4, "not allowed", 10, WARN, "middle"))
    # target 160 deg (refused before the restart)
    tg = pt(160.0, R - 14)
    s.append(f'<circle cx="{tg[0]:.1f}" cy="{tg[1]:.1f}" r="6" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="2 2"/>')
    s.append(_t(tg[0] + 12, tg[1] + 14, "target 160°", 10, INK))
    for t0, t1 in ((0.24, 0.34), (0.48, 0.56)):
        g = (f'<line x1="{tg[0] - 7:.1f}" y1="{tg[1] - 7:.1f}" x2="{tg[0] + 7:.1f}" y2="{tg[1] + 7:.1f}" stroke="{WARN}" stroke-width="3"/>'
             f'<line x1="{tg[0] - 7:.1f}" y1="{tg[1] + 7:.1f}" x2="{tg[0] + 7:.1f}" y2="{tg[1] - 7:.1f}" stroke="{WARN}" stroke-width="3"/>')
        s.append(f'<g opacity="0">{g}{_show(t0, t1, dur)}</g>')
    s.append(_timed_text(cx, cy + R + 26, "motion to 160° refused by the robot", 0.24, 0.34, dur, size=11, fill=WARN, anchor="middle", bold=True))
    s.append(_timed_text(cx, cy + R + 26, "still refused: new limit not active yet", 0.48, 0.56, dur, size=11, fill=WARN, anchor="middle", bold=True))
    s.append(_timed_text(cx, cy + R + 26, "after the restart: 160° allowed", 0.78, 0.94, dur, size=11, fill=ACCENT2, anchor="middle", bold=True))
    # arm
    vals = ";".join(f"{j1(i / n) * -1:.2f} {cx} {cy}" for i in range(n + 1))
    s.append(f'<g><line x1="{cx}" y1="{cy}" x2="{cx + R - 20}" y2="{cy}" stroke="#57606a" stroke-width="12" stroke-linecap="round"/>'
             f'<circle cx="{cx + R - 20}" cy="{cy}" r="6" fill="#ffffff" stroke="#57606a" stroke-width="2"/>'
             f'<animateTransform attributeName="transform" type="rotate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></g>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="#ffffff" stroke="#57606a" stroke-width="2.5"/>')
    s.append(_t(cx, cy + 4, "J1", 10, INK, "middle", bold=True))

    # timeline (right)
    x0, pw = 400, 330
    top = 62
    lane = 46

    def lane_label(k: int, text: str, color: str = INK) -> float:
        y = top + k * lane + 8
        s.append(_t(x0, y - 2, text, 10, color, mono=True))
        s.append(f'<line x1="{x0}" y1="{y + 20}" x2="{x0 + pw}" y2="{y + 20}" stroke="{LINE}"/>')
        return y

    def bool_bar(y: float, t0: float, t1: float, color: str) -> str:
        return f'<rect x="{x0 + pw * t0:.1f}" y="{y + 6}" width="{pw * (t1 - t0):.1f}" height="14" rx="2" fill="{color}" opacity="0.75"/>'

    y = lane_label(0, "MC_WriteRobotSWLimitsFB")
    s.append(bool_bar(y, 0.36, t_done, ACCENT))
    s.append(_t(x0 + pw * 0.36 - 3, y + 17, "Execute", 9, ACCENT, "end"))
    s.append(f'<rect x="{x0 + pw * t_done:.1f}" y="{y + 6}" width="6" height="14" fill="{ACCENT2}"/>')
    s.append(_t(x0 + pw * t_done + 9, y + 17, "Done", 10, ACCENT2, bold=True))
    y = lane_label(1, "OutCmd.RestartRequested")
    s.append(bool_bar(y, t_done, 1.0, GOLD))
    s.append(_t(x0 + pw * t_done + 4, y + 17, "TRUE", 10, "#ffffff", bold=True))
    y = lane_label(2, "MC_RestartControllerFB")
    s.append(bool_bar(y, t_restart_on, t_restart_off, PURPLE))
    s.append(_t(x0 + pw * t_restart_on - 5, y + 17, "restart of the robot controller", 10, PURPLE, "end", bold=True))
    y = lane_label(3, "J1UpperLimit active on the robot")
    s.append(_t(x0 + pw * 0.30, y + 17, "120°", 11, INK, "middle", bold=True))
    s.append(_t(x0 + pw * 0.86, y + 17, "170°", 11, ACCENT2, "middle", bold=True))
    s.append(f'<line x1="{x0 + pw * t_restart_off:.1f}" y1="{y + 2}" x2="{x0 + pw * t_restart_off:.1f}" y2="{y + 22}" stroke="{MUTED}"/>')
    y = lane_label(4, "MC_ReadRobotSWLimitsFB returns")
    s.append(_t(x0 + pw * 0.30, y + 17, "120°", 11, INK, "middle"))
    s.append(_t(x0 + pw * 0.86, y + 17, "170°", 11, ACCENT2, "middle"))
    s.append(f'<line x1="{x0 + pw * t_restart_off:.1f}" y1="{y + 2}" x2="{x0 + pw * t_restart_off:.1f}" y2="{y + 22}" stroke="{MUTED}"/>')
    y = lane_label(5, "J1 position")
    jp = " ".join(f"{x0 + pw * i / n:.1f},{y + 22 - 20 * j1(i / n) / 170.0:.1f}" for i in range(n + 1))
    s.append(f'<polyline points="{jp}" fill="none" stroke="#57606a" stroke-width="1.8"/>')
    y_end = top + 6 * lane + 4
    s.append(_cursor(x0, x0 + pw, top - 4, y_end, dur))
    s.append(_t(x0 + pw, y_end + 14, "time", 10, MUTED, "end"))

    ny = 376
    for i, line in enumerate((
        "LimitValues holds all 24 limits (J1 ... J6, E1 ... E6) and all are sent; the start values are 0.0.",
        "Read the current limits first, change what you need, write the whole set back. Unused axes: see AxisJointUsed.",
    )):
        s.append(_t(20, ny + i * 16, line, 11, MUTED))
    return card(W, ny + 2 * 16 + 6, "".join(s), "Software limits")


# ------------------------------------------------------------------ system variables


def fc_system_variable() -> str:
    """Addressing a system parameter and decoding its 4 raw bytes by DataType."""
    s: list[str] = [
        _t(20, 30, "System parameters: addressed by number, returned as 4 raw bytes plus a data type", 14, INK, bold=True),
    ]
    # ParCmd
    bx, by, bw = 20, 50, 220
    s.append(_box(bx, by, bw, 150, ACCENT, PALE_BLUE))
    s.append(_t(bx + 10, by + 18, "ParCmd (entry i = 0 ... 7)", 12, ACCENT, bold=True))
    s.append(_lines(bx + 10, by + 40, [
        "RCParameter",
        "ParameterID[i]",
        "SubParameterID[i]",
    ], 11, INK, 18, mono=True))
    s.append(_lines(bx + 10, by + 104, [
        "FALSE: standardized list",
        "TRUE: manufacturer's list",
        "ParameterID 0: entry not used",
    ], 10, MUTED, 14))
    # RC list
    lx, lw = 300, 170
    s.append(_box(lx, by, lw, 150, ACCENT2, PALE_GREEN))
    s.append(_t(lx + 10, by + 18, "parameter list", 12, ACCENT2, bold=True))
    s.append(_t(lx + 10, by + 33, "of the robot controller", 10, MUTED))
    rows = [("P", "0", "one value"), ("Q", "1", "element 1"), ("Q", "2", "element 2"), ("Q", "...", "...")]
    for i, (p, sub, note) in enumerate(rows):
        y = by + 44 + i * 24
        s.append(f'<rect x="{lx + 8}" y="{y}" width="{lw - 16}" height="20" rx="3" fill="#ffffff" stroke="{LINE}"/>')
        s.append(_t(lx + 14, y + 14, f"{p} / {sub}", 11, INK, mono=True))
        s.append(_t(lx + lw - 14, y + 14, note, 10, MUTED, "end"))
    s.append(_arrow(bx + bw, by + 60, lx, by + 60, ACCENT, 1.6))
    s.append(_t((bx + bw + lx) / 2, by + 52, "ID / Sub", 10, ACCENT, "middle"))

    # OutCmd
    ox, ow = 530, 210
    s.append(_box(ox, by, ow, 150, ACCENT2, PALE_GREEN))
    s.append(_t(ox + 10, by + 18, "OutCmd (read) / ParCmd (write)", 11, ACCENT2, bold=True))
    s.append(_t(ox + 10, by + 40, "DataType[i]", 11, INK, mono=True))
    s.append(_t(ox + 10, by + 56, "code of the data type", 10, MUTED))
    s.append(_t(ox + 10, by + 80, "Data_i[0..3]", 11, INK, mono=True))
    s.append(_t(ox + 10, by + 96, "4 raw bytes, not converted", 10, MUTED))
    for k in range(4):
        s.append(f'<rect x="{ox + 10 + k * 46}" y="{by + 106}" width="40" height="24" rx="3" fill="#ffffff" stroke="{ACCENT2}"/>')
        s.append(_t(ox + 30 + k * 46, by + 122, f"[{k}]", 10, MUTED, "middle", mono=True))
    s.append(_arrow(lx + lw, by + 60, ox, by + 60, ACCENT2, 1.6))

    # decoding examples
    ey = 232
    s.append(_t(20, ey, "Decode the bytes yourself by DataType - two examples (byte order and placement: see the robot documentation)", 12, INK, bold=True))

    def bytes_row(x: float, y: float, vals: list[str], color: str) -> None:
        for k, v in enumerate(vals):
            s.append(f'<rect x="{x + k * 54}" y="{y}" width="48" height="26" rx="3" fill="#ffffff" stroke="{color}"/>')
            s.append(_t(x + k * 54 + 24, y + 17, v, 11, INK, "middle", mono=True))

    ex = [
        (20, "DataType[0] = TYPE_REAL", ["16#00", "16#00", "16#48", "16#42"], "REAL 50.0", "4 bytes form one REAL (here least significant byte first)"),
        (390, "DataType[1] = TYPE_CHAR_ARRAY", ["'R'", "'C'", "'0'", "'1'"], "text 'RC01'", "4 characters, joined to a text"),
    ]
    for x, head, vals, result, note in ex:
        y = ey + 18
        s.append(_box(x, y, 350, 104, LINE, FILL))
        s.append(_t(x + 10, y + 18, head, 11, ACCENT2, bold=True, mono=True))
        bytes_row(x + 10, y + 30, vals, ACCENT2)
        s.append(_arrow(x + 10 + 4 * 54, y + 43, x + 10 + 4 * 54 + 34, y + 43, MUTED, 1.6))
        s.append(_t(x + 10 + 4 * 54 + 40, y + 48, result, 12, INK, bold=True))
        s.append(_t(x + 10, y + 80, note, 10, MUTED))
    ny = ey + 18 + 104 + 22
    s.append(_t(20, ny, "Write: fill DataType[i] and Data_i the same way - the start value TYPE_BOOL is rarely right. Read the parameter first to see its layout.", 11, MUTED))
    return card(W, ny + 14, "".join(s), "System parameters")
