"""Figures of block pages of the groups General, Calculation, Trigger and some single blocks ({{figure fa_...}}).

- fa_server_log: CreateServerLog stores a snapshot on the robot; ReadServerLog fetches it line by line.
- fa_restart_controller: RestartController, the lost connection and the new start-up of the RobotTask.
- fa_operation_modes: the operation modes SetOperationMode may choose and the ones it refuses.
- fa_frame_conversion: CalculateCartesianPosition - the same point seen in two frames.
- fa_kinematics: forward and inverse kinematics; two postures for one TCP position; out of reach.
- fa_load_measurement: automatic and sequential load measurement and where the result goes.
- fa_trigger_error: SetTriggerError filters the errors of the robot controller by Mode.
- fa_trigger_conditions: when SetTriggerRegister fires for digital signals and for values.
- fa_user_trigger: SetTriggerUser fires at once or between two motions (TRIGGER_BUFFERED).
- fa_axes_relative: MoveAxesRelative - joint distances add up from the target before.
- fa_redefine_tracking: RedefineTrackingPos puts the tracking frame on a detected part.
- fa_force_torque: ReadActualForce - the same force in the axes of the tool and of a frame.
- fa_work_area_activation: ActivateWorkArea switches the monitoring of a work area on.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MONO, MUTED, WARN, card

__all__ = [
    "fa_server_log",
    "fa_restart_controller",
    "fa_operation_modes",
    "fa_frame_conversion",
    "fa_kinematics",
    "fa_load_measurement",
    "fa_trigger_error",
    "fa_trigger_conditions",
    "fa_user_trigger",
    "fa_axes_relative",
    "fa_redefine_tracking",
    "fa_force_torque",
    "fa_work_area_activation",
]


# ------------------------------------------------------------------ small helpers (style of figures.py)


def _t(x: float, y: float, s: str, size: float = 12, color: str = INK, anchor: str = "start", weight: str = "", mono: bool = False) -> str:
    attrs = f' text-anchor="{anchor}"' if anchor != "start" else ""
    if weight:
        attrs += f' font-weight="{weight}"'
    if mono:
        attrs += f' font-family="{MONO}"'
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}"{attrs}>{escape(s)}</text>'


def _show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0 and t1 >= 1.0:
        return ""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _g(content: str, t0: float, t1: float, dur: float) -> str:
    """Group that is visible only between t0 and t1."""
    if t0 <= 0.0 and t1 >= 1.0:
        return content
    start = "1" if t0 <= 0.0 else "0"
    return f'<g opacity="{start}">{_show(t0, t1, dur)}{content}</g>'


def _move(content: str, keys: list[tuple[float, float, float]], dur: float) -> str:
    """Group moved through the keys (t, dx, dy); t from 0 to 1, linear between the keys."""
    vals = ";".join(f"{x:.1f},{y:.1f}" for _, x, y in keys)
    times = ";".join(f"{t:.4f}" for t, _, _ in keys)
    return (
        f'<g transform="translate({keys[0][1]:.1f},{keys[0][2]:.1f})">{content}'
        f'<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{times}" '
        f'dur="{dur}s" repeatCount="indefinite"/></g>'
    )


def _packet(p0: tuple[float, float], p1: tuple[float, float], t0: float, t1: float, dur: float, color: str, r: float = 4.5) -> str:
    """A dot travelling from p0 to p1 between t0 and t1."""
    dot = f'<circle cx="0" cy="0" r="{r}" fill="{color}"/>'
    keys = [(0.0, *p0), (t0, *p0), (t1, *p1), (1.0, *p1)]
    return _g(_move(dot, keys, dur), t0, t1 + 0.004, dur)


def _box(x: float, y: float, w: float, h: float, stroke: str = LINE, fill: str = FILL, rx: float = 4, sw: float = 1.0, dash: str = "") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def _line(x1: float, y1: float, x2: float, y2: float, color: str = MUTED, sw: float = 1.2, dash: str = "", marker: str = "") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{d}{m}/>'


def _marker(mid: str, color: str) -> str:
    return (
        f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>'
    )


def _switch(x: float, y: float, items: list[tuple[float, float, str]], dur: float, size: float = 12, color: str = INK, anchor: str = "start", mono: bool = False, weight: str = "") -> str:
    """Texts at the same place, each visible in its own time span."""
    return "".join(_g(_t(x, y, s, size, color, anchor, weight, mono), a, b, dur) for a, b, s in items)


def _on(t: float, spans: list[tuple[float, float]]) -> bool:
    return any(a <= t < b for a, b in spans)


def _digital_lane(x0: float, gw: float, y: float, label: str, spans: list[tuple[float, float]], color: str, note: str = "") -> str:
    """A binary signal as a polyline: high inside the spans, low outside (time 0..1 over gw pixels)."""
    hi, lo = y, y + 20
    pts: list[str] = []
    edges = sorted({0.0, 1.0, *[a for a, _ in spans], *[b for _, b in spans]})
    level = lo
    for t in edges:
        x = x0 + gw * t
        new = hi if _on(t, spans) else lo
        if not pts:
            pts.append(f"{x:.1f},{new}")
        else:
            pts.append(f"{x:.1f},{level}")
            pts.append(f"{x:.1f},{new}")
        level = new
    fills = "".join(
        f'<rect x="{x0 + gw * a:.1f}" y="{hi}" width="{gw * (b - a):.1f}" height="20" fill="{color}" opacity="0.08"/>' for a, b in spans
    )
    s = _t(20, y + 15, label) + fills + f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>'
    if note:
        s += _t(x0 - 10, y + 15, note, 10, MUTED, "end")
    return s


def _cursor(x0: float, gw: float, y0: float, y1: float, dur: float) -> str:
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.6">'
        f'<animate attributeName="x1" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _highlight(x: float, y: float, w: float, h: float, t0: float, t1: float, dur: float, color: str = ACCENT2) -> str:
    """A thick frame around an element, visible between t0 and t1."""
    return _g(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{color}" fill-opacity="0.07" stroke="{color}" stroke-width="2.4"/>', t0, t1, dur)


# ------------------------------------------------------------------ CreateServerLog / ReadServerLog


def fa_server_log() -> str:
    """CreateServerLog stores a snapshot as a new log; ReadServerLog fetches 8 of its 12 lines into LogFile."""
    w, h, dur = 760, 386, 12.0
    m = "fa-sl"
    b = [f"<defs>{_marker(m, MUTED)}</defs>"]
    b.append(_t(20, 28, "Server log: CreateServerLog takes a snapshot, ReadServerLog fetches it line by line", 14, INK, weight="600"))
    # panels
    b.append(_box(20, 44, 300, 300, LINE, "#ffffff", 6))
    b.append(_box(440, 44, 300, 300, LINE, "#ffffff", 6))
    b.append(_t(30, 62, "PLC", 12, ACCENT, weight="600"))
    b.append(_t(450, 62, "Robot controller", 12, ACCENT2, weight="600"))
    # blocks in the PLC
    b.append(_box(36, 72, 268, 46, ACCENT))
    b.append(_t(46, 90, "MC_CreateServerLogFB", 12, INK, mono=True))
    b.append(_switch(46, 109, [(0.0, 0.2, "Execute: store a log now"), (0.2, 1.0, "Done: OutCmd.ServerLogID = 6")], dur, 11, MUTED))
    b.append(_box(36, 130, 268, 46, ACCENT))
    b.append(_t(46, 148, "MC_ReadServerLogFB", 12, INK, mono=True))
    t_lines = [0.36 + k * 0.06 for k in range(8)]
    arrive = [t + 0.045 for t in t_lines]
    b.append(_switch(46, 167, [(0.0, 0.86, "ParCmd.ServerLogID = 6, StartLine = 1"), (0.86, 1.0, "Done: ReceivedLogLines = 8, LogLine = 8")], dur, 11, MUTED))
    # progress bar: 8 of 12 lines
    b.append(_t(46, 200, "Progress", 11, MUTED))
    b.append(_box(110, 191, 190, 10, LINE, FILL, 2))
    widths = ";".join(["0"] + [f"{190 * (k + 1) / 12:.1f}" for k in range(8)])
    times = ";".join(["0"] + [f"{a:.4f}" for a in arrive])
    b.append(
        f'<rect x="110" y="191" width="0" height="10" rx="2" fill="{ACCENT2}" opacity="0.7">'
        f'<animate attributeName="width" values="{widths}" keyTimes="{times}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    b.append(_g(_t(300, 214, "8 of 12 lines = 67 %", 10, MUTED, "end"), 0.86, 1.0, dur))
    # LogFile rows
    for k in range(8):
        y = 220 + k * 14
        b.append(f'<rect x="46" y="{y}" width="258" height="12" fill="{FILL}" stroke="{LINE}"/>')
        b.append(_t(50, y + 10, f"LogFile[{k + 1}]", 9.5, MUTED, mono=True))
        txt = "line 1 (header)" if k == 0 else f"line {k + 1}"
        b.append(_g(_t(140, y + 10, txt, 10, ACCENT2), arrive[k], 1.0, dur))
    # robot controller: live data
    b.append(_box(456, 72, 268, 46, ACCENT2))
    b.append(_t(466, 90, "now: event log, system states,", 11, INK))
    b.append(_t(466, 106, "content of the command register", 11, INK))
    # stored logs
    b.append(_t(456, 146, "stored server logs (a limited number)", 11, MUTED))
    for i in range(4):
        x = 456 + i * 68
        b.append(_box(x, 154, 60, 130, LINE, FILL))
        for j in range(12):
            b.append(f'<rect x="{x + 6}" y="{180 + j * 8}" width="48" height="3" fill="{LINE}"/>')
        if i == 0:
            b.append(_switch(x + 30, 170, [(0.0, 0.16, "ID 2"), (0.16, 1.0, "ID 6")], dur, 11, INK, "middle", weight="600"))
            b.append(_highlight(x - 2, 152, 64, 134, 0.16, 1.0, dur))
            for j in range(8):
                b.append(_g(f'<rect x="{x + 6}" y="{180 + j * 8}" width="48" height="3" fill="{ACCENT2}"/>', t_lines[j], 1.0, dur))
        else:
            b.append(_t(x + 30, 170, f"ID {i + 2}", 11, INK, "middle"))
    b.append(_g(_t(456, 302, "no room left: the oldest log (ID 2)", 11, WARN), 0.16, 1.0, dur))
    b.append(_g(_t(456, 317, "is overwritten, the robot reports an info", 11, WARN), 0.16, 1.0, dur))
    b.append(_t(456, 334, "one log line = one CSV text line", 10, MUTED))
    # channel
    b.append(_line(322, 96, 436, 96, LINE, 1, "3 3", m))
    b.append(_line(322, 155, 436, 155, LINE, 1, "3 3", m))
    # packets
    b.append(_packet((304, 92), (456, 92), 0.04, 0.09, dur, ACCENT))
    snap = f'<rect x="-26" y="-9" width="52" height="18" rx="3" fill="{ACCENT2}" opacity="0.8"/>' + _t(0, 4, "copy", 10, "#ffffff", "middle")
    b.append(_g(_move(snap, [(0.0, 590, 112), (0.10, 590, 112), (0.16, 486, 200), (1.0, 486, 200)], dur), 0.10, 0.165, dur))
    b.append(_packet((456, 108), (304, 108), 0.17, 0.20, dur, ACCENT2))
    b.append(_packet((304, 152), (456, 166), 0.28, 0.33, dur, ACCENT))
    piece = f'<rect x="0" y="0" width="30" height="4" fill="{ACCENT2}"/>'
    for k in range(8):
        t0, t1 = t_lines[k], arrive[k]
        b.append(_g(_move(piece, [(0.0, 462, 179 + k * 8), (t0, 462, 179 + k * 8), (t1, 220, 224 + k * 14), (1.0, 220, 224 + k * 14)], dur), t0, t1 + 0.004, dur))
    # what happens
    b.append(
        _switch(
            20,
            368,
            [
                (0.0, 0.27, "1. CreateServerLog: the robot controller stores a snapshot and returns its ID."),
                (0.27, 0.86, "2. ReadServerLog: the log arrives piece by piece over many cycles; Progress grows."),
                (0.86, 1.0, "3. LogFile is full: Done, EndOfLogReached = FALSE. Read on with StartLine = LogLine + 1 = 9."),
            ],
            dur,
            12,
        )
    )
    return card(w, h, "".join(b), "Server log: create and read")


# ------------------------------------------------------------------ RestartController


def fa_restart_controller() -> str:
    """RestartController: Done, the robot reboots, the LifeSign stops, the RobotTask starts again."""
    w, h, dur = 760, 420, 14.0
    x0, gw = 230, 500
    t_down, t_timeout, t_up, t_off, t_on, t_init, t_sync = 0.16, 0.22, 0.64, 0.68, 0.72, 0.80, 0.86
    b = [_t(20, 28, "RestartController: the robot accepts, reboots, and the RobotTask connects again", 14, INK, weight="600")]
    # state of the robot controller
    b.append(_t(20, 59, "robot controller", 12))
    segs = [(0.0, t_down, ACCENT2, "running"), (t_down, t_up, WARN, "shutdown and reboot (seconds to minutes)"), (t_up, 1.0, ACCENT2, "running again")]
    for a, c, col, txt in segs:
        b.append(f'<rect x="{x0 + gw * a:.1f}" y="44" width="{gw * (c - a):.1f}" height="22" fill="{col}" opacity="0.13"/>')
        b.append(_t(x0 + gw * (a + c) / 2, 59, txt, 10, col, "middle"))
    b.append(_t(20, 88, "MC_RestartControllerFB", 11, MUTED, mono=True))
    b.append(_digital_lane(x0, gw, 96, "Execute", [(0.04, 0.26)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 128, "Done, RestartAccepted", [(0.10, 0.26)], ACCENT2, "out"))
    # LifeSign of the robot
    b.append(_t(20, 179, "LifeSign of the robot", 12))
    pts = []
    level = 0
    step = 0.02
    y_hi, y_lo = 166, 182
    for k in range(round(1.0 / step)):
        t = k * step
        if t < t_down - 1e-9 or t >= t_up - 1e-9:  # the robot changes its LifeSign only while it runs
            level = 1 - level
        y = y_hi if level else y_lo
        pts.append(f"{x0 + gw * t:.1f},{y}")
        pts.append(f"{x0 + gw * (t + step):.1f},{y}")
    b.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{ACCENT2}" stroke-width="1.4"/>')
    xa, xb = x0 + gw * t_down, x0 + gw * t_timeout
    b.append(_line(xa, 192, xb, 192, WARN, 1.2))
    b.append(_line(xa, 188, xa, 196, WARN, 1.2))
    b.append(_line(xb, 188, xb, 196, WARN, 1.2))
    b.append(_t(xb + 4, 196, "LifeSignTimeOut", 9.5, WARN))
    b.append(_t(20, 216, "MC_RobotTaskFB", 11, MUTED, mono=True))
    b.append(_digital_lane(x0, gw, 224, "Enable", [(0.0, t_off), (t_on, 1.0)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 256, "Initialized", [(0.0, t_timeout), (t_init, 1.0)], ACCENT2, "out"))
    b.append(_digital_lane(x0, gw, 288, "Synchronized", [(0.0, t_timeout), (t_sync, 1.0)], ACCENT2, "out"))
    b.append(_digital_lane(x0, gw, 320, "Error, ErrorID", [(t_timeout, t_off)], WARN, "out"))
    b.append(_t(x0 + gw * (t_timeout + t_off) / 2, 334, "16#80A5 (LifeSign timeout)", 10.5, WARN, "middle"))
    # markers and notes
    for t in (0.10, t_timeout, t_off, t_sync):
        b.append(_line(x0 + gw * t, 70, x0 + gw * t, 344, MUTED, 0.8, "2 3"))
    b.append(_t(x0 + gw * 0.10, 362, "Done: restart accepted", 11, INK, "middle"))
    b.append(_t(x0 + gw * t_timeout + 4, 378, "connection lost: all blocks of this robot end", 11, WARN))
    b.append(_t(x0 + gw * t_off, 362, "robot back: Enable off and on", 11, INK, "middle"))
    b.append(_t(735, 394, "connected and synchronized again", 11, ACCENT2, "end"))
    b.append(_cursor(x0, gw, 40, 344, dur))
    b.append(_t(20, 410, "Then enable the robot again with MC_EnableRobotFB. Plan the time of the reboot (timeouts, HMI message).", 11, MUTED))
    return card(w, h, "".join(b), "RestartController over time")


# ------------------------------------------------------------------ SetOperationMode


def fa_operation_modes() -> str:
    """Which operation modes SetOperationMode may choose and how it may switch between them."""
    w, h = 760, 340
    m, md = "fa-om", "fa-om-d"
    b = [f"<defs>{_marker(m, ACCENT)}{_marker(md, MUTED)}</defs>"]
    b.append(_t(20, 28, "SetOperationMode: the three external modes, chosen by the PLC", 14, INK, weight="600"))
    # local modes
    b.append(_box(20, 46, 220, 214, LINE, "#ffffff", 6))
    b.append(_t(32, 66, "Local modes", 12, MUTED, weight="600"))
    b.append(_t(32, 82, "chosen on the robot only;", 11, MUTED))
    b.append(_t(32, 96, "the block refuses them", 11, MUTED))
    for i, name in enumerate(("T1_LOCAL", "T2_LOCAL", "AUTO")):
        y = 112 + i * 46
        b.append(_box(75, y, 110, 30, MUTED, FILL, 15, 1, "4 3"))
        b.append(_t(130, y + 20, name, 11, MUTED, "middle", mono=True))
    # external modes
    b.append(_box(260, 46, 480, 214, ACCENT, "#ffffff", 6, 1.2))
    b.append(_t(272, 66, "External modes: ParCmd.OperationMode of MC_SetOperationModeFB", 12, ACCENT, weight="600"))
    pos = {"T1_EXT": (420, 112), "AUTO_EXT": (330, 190), "T2_EXT": (580, 190)}
    pw, ph = 110, 30
    for name, (cx, cy) in pos.items():
        b.append(_box(cx - pw / 2, cy - ph / 2, pw, ph, ACCENT, "#eef4fc", 15, 1.4))
        b.append(_t(cx, cy + 4, name, 11.5, INK, "middle", mono=True))
    b.append(_t(482, 108, "TCP below 250 mm/s,", 11, MUTED))
    b.append(_t(482, 122, "only with the enabling switch", 11, MUTED))
    b.append(_t(330, 222, "full speed,", 11, MUTED, "middle"))
    b.append(_t(330, 236, "program runs automatically", 11, MUTED, "middle"))
    b.append(_t(580, 222, "full speed,", 11, MUTED, "middle"))
    b.append(_t(580, 236, "only with the enabling switch", 11, MUTED, "middle"))

    def edge(a: str, c: str, marker: str, color: str, dash: str = "") -> str:
        (x1, y1), (x2, y2) = pos[a], pos[c]
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        # leave the pills (ellipse-like radius)
        r1 = 1.0 / math.sqrt((ux / (pw / 2 + 4)) ** 2 + (uy / (ph / 2 + 4)) ** 2)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return (
            f'<line x1="{x1 + ux * r1:.1f}" y1="{y1 + uy * r1:.1f}" x2="{x2 - ux * r1:.1f}" y2="{y2 - uy * r1:.1f}" '
            f'stroke="{color}" stroke-width="1.5"{d} marker-start="url(#{marker})" marker-end="url(#{marker})"/>'
        )

    b.append(edge("T1_EXT", "AUTO_EXT", m, ACCENT))
    b.append(edge("T1_EXT", "T2_EXT", m, ACCENT))
    b.append(edge("AUTO_EXT", "T2_EXT", md, MUTED, "5 4"))
    b.append(_t(455, 186, "some robots:", 10, MUTED, "middle"))
    b.append(_t(455, 208, "only via T1_EXT", 10, MUTED, "middle"))
    b.append(_t(272, 252, "Needs external operation set on the robot (e.g. key switch); the robot always has priority.", 10.5, MUTED))
    b.append(_t(20, 284, "Every change switches the drives off and interrupts the motion: enable the robot again (MC_EnableRobotFB).", 11.5))
    b.append(_t(20, 302, "Done = the robot accepted the request. The current mode is in the status word (UserData.OperationMode).", 11.5))
    b.append(_t(20, 320, "Not every robot offers the manual external modes or this command.", 11.5, MUTED))
    return card(w, h, "".join(b), "SetOperationMode: external modes")


# ------------------------------------------------------------------ CalculateCartesianPosition


def fa_frame_conversion() -> str:
    """The same point, seen in frame 0 and in user frame 1."""
    w, h = 760, 340
    m = "fa-fc"
    b = [f"<defs>{_marker(m + 'b', ACCENT)}{_marker(m + 'g', ACCENT2)}{_marker(m + 'k', INK)}</defs>"]
    b.append(_t(20, 28, "CalculateCartesianPosition: one point in space, numbers in two frames", 14, INK, weight="600"))
    s = 0.35  # px per mm
    ox, oy = 60.0, 272.0  # frame 0 in pixels

    def px(x: float, y: float) -> tuple[float, float]:
        return ox + s * x, oy - s * y

    o1, a1 = (700.0, 250.0), 25.0  # frame 1: origin [mm] and rotation [deg]
    p, rz = (1050.0, 520.0), 40.0  # the point and its orientation in frame 0
    ca, sa = math.cos(math.radians(a1)), math.sin(math.radians(a1))
    dx, dy = p[0] - o1[0], p[1] - o1[1]
    p1 = (dx * ca + dy * sa, -dx * sa + dy * ca)
    rz1 = rz - a1

    def axes(x: float, y: float, ang: float, color: str, name: str, mk: str) -> str:
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        l = 62
        out = _line(x, y, x + l * c, y - l * sn, color, 2, "", mk) + _line(x, y, x - l * sn, y - l * c, color, 2, "", mk)
        out += _t(x + (l + 10) * c, y - (l + 10) * sn + 4, "X", 11, color, "middle", "600")
        out += _t(x - (l + 10) * sn, y - (l + 10) * c + 4, "Y", 11, color, "middle", "600")
        out += _t(x + 4, y + 18, name, 11, color)
        return out

    # the table under frame 1 (rotated with it)
    q1x, q1y = px(*o1)
    b.append(
        f'<g transform="rotate({-a1} {q1x:.1f} {q1y:.1f})"><rect x="{q1x - 10:.1f}" y="{q1y - 130:.1f}" width="190" height="140" rx="4" '
        f'fill="{ACCENT2}" fill-opacity="0.06" stroke="{ACCENT2}" stroke-opacity="0.4" stroke-dasharray="4 3"/></g>'
    )
    b.append(_t(q1x + 20, q1y + 34, "fixture with user frame 1", 10, ACCENT2))
    b.append(axes(ox, oy, 0, ACCENT, "frame 0 (world)", m + "b"))
    b.append(axes(q1x, q1y, a1, ACCENT2, "frame 1", m + "g"))
    ppx, ppy = px(*p)
    b.append(_line(ox, oy, ppx, ppy, ACCENT, 1.2, "5 4"))
    b.append(_line(q1x, q1y, ppx, ppy, ACCENT2, 1.2, "5 4"))
    # the point with its orientation
    c, sn = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    b.append(_line(ppx, ppy, ppx + 34 * c, ppy - 34 * sn, INK, 2, "", m + "k"))
    b.append(f'<circle cx="{ppx:.1f}" cy="{ppy:.1f}" r="6" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    b.append(_t(ppx + 10, ppy + 18, "P", 12, INK, weight="600"))
    # numbers
    xr = 470
    b.append(_box(xr, 50, 270, 104, ACCENT, "#ffffff", 6))
    b.append(_t(xr + 12, 70, "ParCmd.CartesianPosition", 11.5, INK, mono=True))
    b.append(_t(xr + 12, 86, "seen in FrameNo = 0", 11, ACCENT))
    b.append(_t(xr + 12, 110, f"X = {p[0]:.0f}   Y = {p[1]:.0f}   Rz = {rz:.0f}", 12, ACCENT, mono=True))
    b.append(_t(xr + 12, 130, "(Z, Rx, Ry, Config, TurnNumber", 10, MUTED))
    b.append(_t(xr + 12, 144, "stay as they are in this example)", 10, MUTED))
    b.append(_line(xr + 135, 158, xr + 135, 186, MUTED, 1.4, "", m + "k"))
    b.append(_t(xr + 145, 177, "robot controller calculates", 10, MUTED))
    b.append(_box(xr, 190, 270, 82, ACCENT2, "#ffffff", 6))
    b.append(_t(xr + 12, 210, "OutCmd.CartesianPositionReturn", 11.5, INK, mono=True))
    b.append(_t(xr + 12, 226, "seen in TargetFrameNo = 1", 11, ACCENT2))
    b.append(_t(xr + 12, 250, f"X = {p1[0]:.0f}   Y = {p1[1]:.0f}   Rz = {rz1:.0f}", 12, ACCENT2, mono=True))
    b.append(_t(xr + 12, 266, "TargetFrameNoReturn = 1", 10, MUTED, mono=True))
    b.append(_t(20, 314, f"Frame 1 here: origin X = {o1[0]:.0f}, Y = {o1[1]:.0f} in frame 0, turned by {a1:.0f} deg. Values in mm and deg (top view).", 11, MUTED))
    b.append(_t(20, 330, "The robot controller uses the frame data stored there; the robot does not move.", 11, MUTED))
    return card(w, h, "".join(b), "Position in another frame")


# ------------------------------------------------------------------ Forward / inverse kinematics


def _arm2(bx: float, by: float, q1: float, q2: float, l1: float, l2: float) -> tuple[tuple[float, float], tuple[float, float]]:
    a1 = math.radians(q1)
    a2 = math.radians(q1 + q2)
    e = (bx + l1 * math.cos(a1), by - l1 * math.sin(a1))
    t = (e[0] + l2 * math.cos(a2), e[1] - l2 * math.sin(a2))
    return e, t


def _ik2(dx: float, dy: float, l1: float, l2: float, elbow_up: bool) -> tuple[float, float]:
    c2 = (dx * dx + dy * dy - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q2 = math.acos(max(-1.0, min(1.0, c2)))
    if elbow_up:
        q2 = -q2
    q1 = math.atan2(dy, dx) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    return math.degrees(q1), math.degrees(q2)


def _draw_arm(bx: float, by: float, e: tuple[float, float], t: tuple[float, float], color: str, dash: str = "", width: float = 7) -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<polyline points="{bx:.1f},{by:.1f} {e[0]:.1f},{e[1]:.1f} {t[0]:.1f},{t[1]:.1f}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"{d}/>'
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="6" fill="#ffffff" stroke="{color}" stroke-width="2"/>'
        f'<circle cx="{e[0]:.1f}" cy="{e[1]:.1f}" r="5" fill="#ffffff" stroke="{color}" stroke-width="2"/>'
    )


def fa_kinematics() -> str:
    """Forward: joints -> TCP. Inverse: TCP -> joints, two postures, or no solution."""
    w, h, dur = 760, 372, 12.0
    b = [_t(20, 28, "Forward and inverse kinematics: joints and TCP position, calculated by the robot controller", 14, INK, weight="600")]
    b.append(_box(20, 44, 340, 250, LINE, "#ffffff", 6))
    bx, by, l1, l2 = 170.0, 236.0, 80.0, 80.0
    # reach of the arm and the floor
    b.append(f'<path d="M{bx - 160:.1f},{by:.1f} A160,160 0 0 1 {bx + 160:.1f},{by:.1f}" fill="none" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    b.append(_t(bx - 128, by - 66, "reach", 10, MUTED))
    b.append(f'<rect x="{bx - 18:.1f}" y="{by + 6:.1f}" width="36" height="10" fill="{LINE}"/>')
    pa, pb, pc = (0.0, 0.33), (0.33, 0.66), (0.66, 1.0)
    # phase A: forward
    q1, q2 = 65.0, -80.0
    e, t = _arm2(bx, by, q1, q2, l1, l2)
    fa = _draw_arm(bx, by, e, t, ACCENT)
    fa += _t(bx + 12, by - 8, "J2", 11, ACCENT, weight="600") + _t(e[0] - 6, e[1] - 12, "J3", 11, ACCENT, weight="600")
    fa += f'<circle cx="{t[0]:.1f}" cy="{t[1]:.1f}" r="6" fill="{ACCENT2}"/>'
    fa += _g(_t(t[0] + 10, t[1] + 4, "TCP: X, Z, ...", 11, ACCENT2), 0.12, 1.0, dur)
    b.append(_g(fa, *pa, dur))
    # phase B: inverse, two solutions
    tx, ty = 125.0, 45.0
    target = (bx + tx, by - ty)
    eu, tu = _arm2(bx, by, *_ik2(tx, ty, l1, l2, True), l1, l2)
    ed, td = _arm2(bx, by, *_ik2(tx, ty, l1, l2, False), l1, l2)
    cross = lambda x, y, col: _line(x - 7, y - 7, x + 7, y + 7, col, 2.2) + _line(x - 7, y + 7, x + 7, y - 7, col, 2.2)  # noqa: E731
    fb = cross(*target, ACCENT)
    fb += _draw_arm(bx, by, ed, td, MUTED, "6 5", 5)
    fb += _draw_arm(bx, by, eu, tu, ACCENT2)
    fb += _t(eu[0] - 10, eu[1] - 12, "Config.Elbow = UP", 10.5, ACCENT2, "middle")
    fb += _t(ed[0] + 8, ed[1] + 16, "DOWN", 10.5, MUTED)
    fb += _t(target[0] + 10, target[1] - 8, "target", 10.5, ACCENT)
    b.append(_g(fb, *pb, dur))
    # phase C: out of reach
    ux, uy = 140.0, 95.0
    ang = math.degrees(math.atan2(uy, ux))
    es, ts = _arm2(bx, by, ang, 0.0, l1, l2)
    fc = _draw_arm(bx, by, es, ts, MUTED, "6 5", 5)
    fc += cross(bx + ux, by - uy, WARN)
    fc += _t(bx + ux - 6, by - uy - 14, "target out of reach", 10.5, WARN, "middle")
    b.append(_g(fc, *pc, dur))
    b.append(
        _switch(
            30,
            314,
            [
                (0.0, 0.33, "Forward: joint angles give one TCP position."),
                (0.33, 0.66, "Inverse: one TCP position, two postures; Config chooses."),
                (0.66, 1.0, "Inverse: no solution - the block ends with Error."),
            ],
            dur,
            11.5,
        )
    )
    # right: the two blocks
    xr = 380
    b.append(_t(xr, 64, "MC_CalculateForwardKinematicFB", 11.5, INK, mono=True))
    b.append(_box(xr, 74, 150, 44, ACCENT))
    b.append(_t(xr + 8, 91, "ParCmd.JointPosition", 10, INK, mono=True))
    b.append(_t(xr + 8, 108, "J1 ... J6, E1 ...", 10, MUTED))
    b.append(_line(xr + 152, 96, xr + 176, 96, MUTED, 1.4))
    b.append(f'<path d="M{xr + 176},{91} L{xr + 184},{96} L{xr + 176},{101} z" fill="{MUTED}"/>')
    b.append(_box(xr + 186, 74, 168, 44, ACCENT2))
    b.append(_t(xr + 194, 91, "OutCmd.CartesianPosition", 10, INK, mono=True))
    b.append(_t(xr + 194, 108, "X ... Rz, Config, TurnNumber", 10, MUTED))
    b.append(_t(xr, 136, "ToolNo, FrameNo: which TCP, seen in which frame", 10.5, MUTED))
    b.append(_t(xr, 172, "MC_CalculateInverseKinematicFB", 11.5, INK, mono=True))
    b.append(_box(xr, 182, 150, 44, ACCENT))
    b.append(_t(xr + 8, 199, "ParCmd.CartesianPosition", 10, INK, mono=True))
    b.append(_t(xr + 8, 216, "with Config, TurnNumber", 10, MUTED))
    b.append(_line(xr + 152, 204, xr + 176, 204, MUTED, 1.4))
    b.append(f'<path d="M{xr + 176},{199} L{xr + 184},{204} L{xr + 176},{209} z" fill="{MUTED}"/>')
    b.append(_box(xr + 186, 182, 168, 44, ACCENT2))
    b.append(_t(xr + 194, 199, "OutCmd.JointPosition", 10, INK, mono=True))
    b.append(_t(xr + 194, 216, "the joint angles", 10, MUTED))
    b.append(_t(xr, 244, "or Error: not reachable (in this posture)", 10.5, WARN))
    b.append(_t(xr, 260, "Config.Elbow = FREE: the robot controller may choose", 10.5, MUTED))
    b.append(_highlight(xr - 6, 48, 366, 98, *pa, dur, ACCENT))
    b.append(_highlight(xr - 6, 156, 366, 112, pb[0], 1.0, dur, ACCENT))
    b.append(_t(20, 344, "Simplified side view with two joints. Neither block moves the robot; the robot controller uses its stored tool and frame data.", 11, MUTED))
    b.append(_t(20, 360, "A valid result says nothing about collisions with the cell.", 11, MUTED))
    return card(w, h, "".join(b), "Forward and inverse kinematics")


# ------------------------------------------------------------------ Load measurement


def _wrist(x: float, y: float, ang: float, color: str, scale: float = 1.0) -> str:
    """Small side view of a forearm with a gripper turned by ang degrees around the wrist (x, y)."""
    l = 26 * scale
    return (
        f'<line x1="{x - 34 * scale:.1f}" y1="{y - 14 * scale:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{MUTED}" stroke-width="{6 * scale:.1f}" stroke-linecap="round"/>'
        f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">'
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + l:.1f}" stroke="{color}" stroke-width="{5 * scale:.1f}" stroke-linecap="round"/>'
        f'<rect x="{x - 9 * scale:.1f}" y="{y + l:.1f}" width="{18 * scale:.1f}" height="{8 * scale:.1f}" fill="{color}"/></g>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 * scale:.1f}" fill="#ffffff" stroke="{MUTED}" stroke-width="1.5"/>'
    )


def fa_load_measurement() -> str:
    """Automatic: one command, the robot moves by itself. Sequential: four poses, then the calculation."""
    w, h, dur = 760, 392, 14.0
    m = "fa-lm"
    b = [f"<defs>{_marker(m, MUTED)}</defs>"]
    b.append(_t(20, 28, "Load measurement: automatic or step by step - the result is not stored by itself", 14, INK, weight="600"))
    # ---- automatic
    b.append(_t(20, 56, "MC_LoadMeasurementAutomaticFB: one Execute, the robot moves its wrist axes by itself", 12, INK, weight="600"))
    chips = [(20, 100, "Execute", 0.02, 0.08), (130, 400, "Active: measuring motion (the robot moves)", 0.08, 0.36), (540, 200, "Done: OutCmd.LoadData", 0.36, 0.46)]
    for x, cw, txt, a, c in chips:
        b.append(_box(x, 66, cw, 26, ACCENT if x == 20 else ACCENT2, "#ffffff"))
        b.append(_t(x + cw / 2, 83, txt, 11, INK, "middle"))
        b.append(_highlight(x - 2, 64, cw + 4, 30, a, c, dur))
    b.append(_t(20, 118, "ParCmd.Mode: ONE_POSITION, CONFIGURATION_ANGLE,", 10.5, MUTED))
    b.append(_t(20, 133, "AREA or TWO_POSITIONS (Position_1/_2, Area_J3 ... _J6)", 10.5, MUTED))
    swing = (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="0 0 0;0 0 0;45 0 0;-45 0 0;45 0 0;-30 0 0;0 0 0;0 0 0" keyTimes="0;0.08;0.13;0.19;0.25;0.31;0.36;1" dur="{dur}s" repeatCount="indefinite"/>'
    )
    b.append(
        f'<g transform="translate(470,112)">'
        f'<line x1="-40" y1="-16" x2="0" y2="0" stroke="{MUTED}" stroke-width="6" stroke-linecap="round"/>'
        f'<g>{swing}<line x1="0" y1="0" x2="0" y2="26" stroke="{ACCENT2}" stroke-width="5" stroke-linecap="round"/>'
        f'<rect x="-10" y="26" width="20" height="9" fill="{ACCENT2}"/></g>'
        f'<circle cx="0" cy="0" r="4" fill="#ffffff" stroke="{MUTED}" stroke-width="1.5"/></g>'
    )
    b.append(_t(520, 130, "keep the wrist area free", 10.5, WARN))
    # ---- sequential
    b.append(_t(20, 174, "MC_LoadMeasurementSequentialFB: one Execute per step, you move the robot in between", 12, INK, weight="600"))
    names = ["RESET", "FIRST_POSITION", "SECOND_POSITION", "THIRD_POSITION", "FOURTH_POSITION", "LOAD_CALCULATION"]
    widths = [len(n) * 6.2 + 12 for n in names]
    gap = (720 - sum(widths)) / (len(names) - 1)
    x = 20.0
    t0 = 0.48
    poses = [None, -40.0, 20.0, 70.0, -75.0, None]
    for i, (n, cw) in enumerate(zip(names, widths)):
        a = t0 + i * 0.08
        b.append(_box(x, 184, cw, 26, ACCENT, "#ffffff"))
        b.append(_t(x + cw / 2, 201, n, 10, INK, "middle", mono=True))
        b.append(_highlight(x - 2, 182, cw + 4, 30, a, a + 0.05 if i < 5 else 1.0, dur))
        if poses[i] is not None:
            b.append(_wrist(x + cw / 2 + 8, 232, poses[i], ACCENT2, 0.75))
            b.append(_t(x + cw / 2, 272, f"pose {i}", 10, MUTED, "middle"))
        elif i == 0:
            b.append(_t(x + cw / 2, 228, "delete old", 10, MUTED, "middle"))
            b.append(_t(x + cw / 2, 241, "poses", 10, MUTED, "middle"))
        else:
            b.append(_t(x + cw / 2, 228, "from the 4 poses", 10, MUTED, "middle"))
            b.append(_t(x + cw / 2, 241, "-> OutCmd.LoadData", 10, ACCENT2, "middle"))
        if i < len(names) - 1:
            gx = x + cw
            b.append(_line(gx + 4, 197, gx + gap - 4, 197, MUTED, 1.2, "", m))
            if i < 4:
                b.append(_t(gx + gap / 2, 192, "move", 9.5, MUTED, "middle"))
                b.append(_highlight(gx + 2, 184, gap - 4, 26, a + 0.05, a + 0.08, dur, ACCENT))
            x += cw + gap
    b.append(_t(20, 292, "move = jog (MC_GroupJogFB) or a motion command; the robot stands still while a pose is saved", 10.5, MUTED))
    # ---- where the result goes
    flow = [
        (20, 196, "OutCmd.LoadData", "Mass, X/Y/Z (centre), Ix/Iy/Iz"),
        (246, 196, "MC_WriteLoadDataFB", "ParCmd.LoadNo, ParCmd.LoadData"),
        (472, 120, "load number", "on the robot"),
        (622, 118, "ToolData.LoadNo", "refers to it"),
    ]
    for i, (fx, fw, a, c) in enumerate(flow):
        b.append(_box(fx, 310, fw, 42, ACCENT2 if i < 3 else ACCENT, "#ffffff"))
        b.append(_t(fx + 8, 327, a, 10.5, INK, mono=True))
        b.append(_t(fx + 8, 343, c, 10, MUTED))
    b.append(_line(218, 331, 244, 331, MUTED, 1.4, "", m))
    b.append(_line(444, 331, 470, 331, MUTED, 1.4, "", m))
    b.append(_line(620, 331, 594, 331, MUTED, 1.4, "", m))
    b.append(_highlight(18, 308, 200, 46, 0.36, 0.46, dur))
    b.append(_highlight(18, 308, 200, 46, 0.88, 1.0, dur))
    b.append(_t(20, 378, "Both blocks only return the result. Write it with MC_WriteLoadDataFB into a load number.", 11.5))
    return card(w, h, "".join(b), "Load measurement")


# ------------------------------------------------------------------ SetTriggerError


def fa_trigger_error() -> str:
    """Events of the robot controller pass the filter of SetTriggerError (Mode = MOVE_COMMANDS) or not."""
    w, h, dur = 760, 336, 14.0
    b = [_t(20, 28, "SetTriggerError: which events fire the trigger (here Mode = MOVE_COMMANDS)", 14, INK, weight="600")]
    b.append(_t(20, 54, "events in the robot controller", 11, MUTED))
    # filter
    fx, fy, fw, fh = 300, 96, 176, 104
    b.append(_box(fx, fy, fw, fh, ACCENT, "#eef4fc", 6, 1.5))
    b.append(_t(fx + 10, fy + 20, "MC_SetTriggerErrorFB", 11, INK, mono=True))
    b.append(_t(fx + 10, fy + 40, "Mode = MOVE_COMMANDS", 10, ACCENT, mono=True))
    b.append(_t(fx + 10, fy + 56, "TRIGGER_MULTIPLE", 10, ACCENT, mono=True))
    b.append(_t(fx + 10, fy + 72, "IncludeParameter-", 10, MUTED, mono=True))
    b.append(_t(fx + 10, fy + 86, "  Validation = FALSE", 10, MUTED, mono=True))
    b.append(_t(fx + fw / 2, fy - 8, "EmitterID = 9", 11, ACCENT, "middle", "600"))
    # actions
    acts = [(540, 86, "WriteDigitalOutputs", "warning lamp on"), (540, 156, "ReadActualPosition", "position at the fault")]
    for ax, ay, n, d in acts:
        b.append(_box(ax, ay, 200, 46, ACCENT2, "#ffffff"))
        b.append(_t(ax + 10, ay + 18, n, 11, INK))
        b.append(_t(ax + 10, ay + 36, f"ListenerID 9: {d}", 10, MUTED))
    b.append(_t(540, 222, "actions, sent before the trigger", 10, MUTED))
    events = [
        ("MoveLinearAbsolute: error", "class: move command", True, "error of a move command: matches, EmitterID 9 fires"),
        ("WriteDigitalOutputs: error", "class: periphery command", False, "periphery command: another class, ignored"),
        ("message of the robot arm", "not an error of a command", False, "RC/RA message: only with ANY_RC_OR_RA_MESSAGE_CODE or a code"),
        ("MoveDirectAbsolute: refused", "wrong parameter", False, "refused for its parameters: counts only with IncludeParameterValidation = TRUE"),
        ("MoveLinearRelative: error", "class: move command", True, "the next move error fires again (TRIGGER_MULTIPLE)"),
    ]
    fired = 0
    span = 0.19
    for i, (n, c, match, note) in enumerate(events):
        a = 0.03 + i * span
        arr = a + 0.06
        end = a + span - 0.01
        cardsvg = _box(0, 0, 230, 40, WARN if match else MUTED, "#ffffff") + _t(10, 17, n, 11, INK) + _t(10, 33, c, 10, MUTED)
        b.append(_g(_move(cardsvg, [(0.0, 20, 60), (a, 20, 60), (arr, 64, 128), (1.0, 64, 128)], dur), a, end, dur))
        b.append(_g(_t(20, 230, note, 11.5, ACCENT2 if match else MUTED), arr, end, dur))
        if match:
            fired += 1
            b.append(_highlight(fx - 2, fy - 2, fw + 4, fh + 4, arr, arr + 0.05, dur, WARN))
            for ax, ay, _, _ in acts:
                b.append(_packet((fx + fw, fy + fh / 2), (ax, ay + 23), arr + 0.02, arr + 0.06, dur, WARN))
                b.append(_highlight(ax - 2, ay - 2, 204, 50, arr + 0.06, end, dur))
        else:
            b.append(_g(_t(fx - 8, 186, "ignored", 10.5, MUTED, "end"), arr, end, dur))
    b.append(_switch(740, 252, [(0.0, 0.09, "runs: 0"), (0.09, 0.82, "runs: 1"), (0.82, 1.0, "runs: 2")], dur, 11, ACCENT2, "end"))
    b.append(_t(20, 276, "The PLC still gets every error at its own blocks. The trigger only saves the delay until the PLC reacts.", 11.5))
    b.append(_t(20, 294, "Only events of the robot controller count: errors that the library finds before sending never reach the robot.", 11.5, MUTED))
    b.append(_t(20, 312, "Other Modes: ANY_COMMAND, one command class, any RI or RC/RA message, or up to 16 codes in MessageCodes.", 11.5, MUTED))
    return card(w, h, "".join(b), "SetTriggerError filter")


# ------------------------------------------------------------------ SetTriggerRegister


def fa_trigger_conditions() -> str:
    """When SetTriggerRegister fires: edges of a digital signal; thresholds and a range of a value."""
    w, h = 760, 410
    x0, gw = 270.0, 460.0
    b = [_t(20, 28, "SetTriggerRegister: the moments the trigger fires, by TriggerMode", 14, INK, weight="600")]

    def mark(t: float, y: float, color: str, hollow: bool = False) -> str:
        x = x0 + gw * t
        fill = "#ffffff" if hollow else color
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{fill}" stroke="{color}" stroke-width="1.8"/>'

    # digital
    b.append(_t(20, 54, "Digital input or output (Index = byte, BitIndex = bit); DIGITAL_OUTPUT_... the same", 12, INK, weight="600"))
    spans = [(0.15, 0.42), (0.62, 0.85)]
    b.append(_digital_lane(x0, gw, 64, "", spans, ACCENT))
    b.append(_t(x0 - 10, 79, "signal", 11, MUTED, "end"))
    rows = [("DIGITAL_INPUT_RISING_EDGE", [0.15, 0.62]), ("DIGITAL_INPUT_FALLING_EDGE", [0.42, 0.85]), ("DIGITAL_INPUT_RISING_OR_FALLING_EDGE", [0.15, 0.42, 0.62, 0.85])]
    for i, (n, ts) in enumerate(rows):
        y = 106 + i * 18
        b.append(_t(x0 - 10, y + 4, n, 9.5, INK, "end", mono=True))
        b.append(_line(x0, y, x0 + gw, y, LINE, 1))
        for t in ts:
            b.append(mark(t, y, ACCENT2))
    for t in (0.15, 0.42, 0.62, 0.85):
        b.append(_line(x0 + gw * t, 86, x0 + gw * t, 146, MUTED, 0.7, "2 3"))
    # analog / register value
    b.append(_t(20, 172, "Analog value or register (RealValue[1..2] or IntValue[1..2])", 12, INK, weight="600"))
    py, ph = 182.0, 80.0
    lo, hi = 0.42, 0.78

    def v(t: float) -> float:
        return 0.55 + 0.33 * math.sin(2 * math.pi * (1.35 * t + 0.06)) + 0.08 * math.sin(2 * math.pi * 3.1 * t)

    n = 500
    vals = [v(k / n) for k in range(n + 1)]
    pts = " ".join(f"{x0 + gw * k / n:.1f},{py + ph * (1 - vals[k]):.1f}" for k in range(n + 1))
    b.append(f'<rect x="{x0}" y="{py + ph * (1 - hi):.1f}" width="{gw}" height="{ph * (hi - lo):.1f}" fill="{ACCENT2}" opacity="0.07"/>')
    for val, lab in ((lo, "[1]"), (hi, "[2]")):
        yy = py + ph * (1 - val)
        b.append(_line(x0, yy, x0 + gw, yy, ACCENT2, 1, "5 4"))
        b.append(_t(x0 - 8, yy + 4, lab, 11, ACCENT2, "end", mono=True))
    b.append(f'<polyline points="{pts}" fill="none" stroke="{ACCENT}" stroke-width="1.8"/>')
    b.append(_t(x0 - 40, py + 30, "value", 11, MUTED, "end"))
    up_lo, dn_lo, up_hi, dn_hi = [], [], [], []
    for k in range(1, n + 1):
        a, c = vals[k - 1], vals[k]
        t = k / n
        if a < lo <= c:
            up_lo.append(t)
        if a >= lo > c:
            dn_lo.append(t)
        if a < hi <= c:
            up_hi.append(t)
        if a >= hi > c:
            dn_hi.append(t)
    inside0 = lo <= vals[0] < hi
    above0 = vals[0] >= lo
    arows = [
        ("..._EXCEEDING_DEFINED_THRESHOLD", up_lo, above0),
        ("..._FALLING_BELOW_DEFINED_THRESHOLD", dn_lo, False),
        ("..._ENTERING_DEFINED_RANGE", sorted(up_lo + dn_hi), inside0),
        ("..._LEAVING_DEFINED_RANGE", sorted(dn_lo + up_hi), False),
    ]
    for i, (nme, ts, start) in enumerate(arows):
        y = 282 + i * 18
        b.append(_t(x0 - 10, y + 4, nme, 9.5, INK, "end", mono=True))
        b.append(_line(x0, y, x0 + gw, y, LINE, 1))
        for t in ts:
            b.append(mark(t, y, ACCENT2))
        if start:
            b.append(mark(0.0, y, ACCENT2, True))
    for t in sorted(up_lo + dn_lo + up_hi + dn_hi):
        b.append(_line(x0 + gw * t, py, x0 + gw * t, 338, MUTED, 0.7, "2 3"))
    b.append(_t(20, 360, "Dot: the trigger fires its EmitterID. TRIGGER_ONCE: only the first dot counts. Thresholds: [1] (and [2]), [1] < [2].", 11, MUTED))
    b.append(_t(20, 377, "Hollow dot: the condition is already met when watching starts - fires only with EvaluateStartCondition = TRUE.", 11, MUTED))
    b.append(_t(20, 394, "...: ANALOG_INPUT, ANALOG_OUTPUT, INTEGER_REGISTER or REAL_REGISTER. The ..._INVERTED variants are defined by the robot.", 11, MUTED))
    return card(w, h, "".join(b), "SetTriggerRegister conditions")


# ------------------------------------------------------------------ SetTriggerUser


def _vel_profile(spans: list[tuple[float, float]], n: int = 400, ramp: float = 0.25) -> list[float]:
    out = []
    for k in range(n + 1):
        t = k / n
        v = 0.0
        for a, c in spans:
            if a <= t <= c:
                tau = (t - a) / (c - a)
                v = tau / ramp if tau < ramp else (1 - tau) / ramp if tau > 1 - ramp else 1.0
        out.append(v)
    return out


def fa_user_trigger() -> str:
    """Move 1, SetTriggerUser, Move 2 sent together: TRIGGER_ONCE fires at once, TRIGGER_BUFFERED between the motions."""
    w, h, dur = 760, 412, 12.0
    x0, gw = 230.0, 500.0
    moves = [(0.10, 0.42), (0.45, 0.82)]
    b = [_t(20, 28, "SetTriggerUser: fire at once or between two motions", 14, INK, weight="600")]
    b.append(_t(20, 50, "Sent in this order at the same time: Move 1, SetTriggerUser (EmitterID 7), Move 2. Action: WriteDigitalOutputs, ListenerID 7.", 10.5, MUTED))
    # velocity
    vy, vh = 64.0, 44.0
    prof = _vel_profile(moves)
    n = len(prof) - 1
    pts = " ".join(f"{x0 + gw * k / n:.1f},{vy + vh * (1 - prof[k]):.1f}" for k in range(n + 1))
    b.append(_t(20, vy + 28, "robot velocity", 12))
    b.append(_line(x0, vy + vh, x0 + gw, vy + vh, LINE, 1))
    b.append(f'<polyline points="{pts}" fill="none" stroke="{ACCENT2}" stroke-width="1.8"/>')
    for (a, c), lab in zip(moves, ("Move 1", "Move 2")):
        b.append(_t(x0 + gw * (a + c) / 2, vy + vh - 12, lab, 11, ACCENT2, "middle"))
    # case A
    ta, tb = 0.13, moves[0][1]
    b.append(_t(20, 140, "ProcessingMode = TRIGGER_ONCE, SequenceFlag = NO_SEQUENCE", 11.5, INK, weight="600"))
    b.append(_digital_lane(x0, gw, 150, "Execute", [(0.12, 0.30)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 178, "Done", [(ta, 0.30)], ACCENT2, "out"))
    b.append(_digital_lane(x0, gw, 206, "output (the action)", [(ta, 1.0)], WARN))
    b.append(_line(x0 + gw * ta, 64, x0 + gw * ta, 228, WARN, 1.2, "4 3"))
    b.append(_t(x0 + gw * ta + 4, 126, "fires at once, during Move 1", 10.5, WARN))
    # case B
    b.append(_t(20, 254, "ProcessingMode = TRIGGER_BUFFERED, SequenceFlag = PRIMARY_SEQUENCE", 11.5, INK, weight="600"))
    b.append(_digital_lane(x0, gw, 264, "Execute", [(0.12, 0.55)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 292, "CommandBuffered", [(ta, tb)], ACCENT2, "out"))
    b.append(_digital_lane(x0, gw, 320, "Done", [(tb, 0.55)], ACCENT2, "out"))
    b.append(_digital_lane(x0, gw, 348, "output (the action)", [(tb, 1.0)], WARN))
    b.append(_line(x0 + gw * tb, 64, x0 + gw * tb, 370, WARN, 1.2, "4 3"))
    b.append(_t(x0 + gw * tb + 4, 242, "fires when Move 1 is done, before Move 2", 10.5, WARN))
    b.append(_cursor(x0, gw, 60, 372, dur))
    b.append(_t(20, 396, "TRIGGER_ABORTING: like TRIGGER_BUFFERED, but the sequence is emptied first. A negative EmitterID stops the actions.", 11, MUTED))
    return card(w, h, "".join(b), "SetTriggerUser timing")


# ------------------------------------------------------------------ MoveAxesRelative


def fa_axes_relative() -> str:
    """Three buffered MoveAxesRelative commands on J1: each distance counts from the target before."""
    w, h, dur = 760, 330, 12.0
    m = "fa-ar"
    b = [f"<defs>{_marker(m, ACCENT)}</defs>"]
    b.append(_t(20, 28, "MoveAxesRelative: joint distances add up from the target of the motion before", 14, INK, weight="600"))
    b.append(_box(20, 44, 360, 270, LINE, "#ffffff", 6))
    b.append(_t(30, 62, "top view, J1 turns", 11, MUTED))
    bx, by, L = 200.0, 250.0, 150.0
    targets = [10.0, 50.0, 90.0, 10.0]
    dists = [40.0, 40.0, -80.0]
    times = [(0.06, 0.26), (0.30, 0.50), (0.56, 0.86)]
    # traced arcs of the TCP
    for i, (a0, a1) in enumerate(zip(targets[:-1], targets[1:])):
        r = L + 14 + 12 * i
        s0, s1 = math.radians(a0), math.radians(a1)
        p0 = (bx + r * math.cos(s0), by - r * math.sin(s0))
        p1 = (bx + r * math.cos(s1), by - r * math.sin(s1))
        sweep = 0 if a1 > a0 else 1
        b.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r:.1f},{r:.1f} 0 0 {sweep} {p1[0]:.1f},{p1[1]:.1f}" fill="none" stroke="{ACCENT}" stroke-width="1.3" stroke-dasharray="5 4" marker-end="url(#{m})" opacity="0.7"/>')
        mid = math.radians((a0 + a1) / 2)
        b.append(_t(bx + (r + 10) * math.cos(mid), by - (r + 10) * math.sin(mid) + 4, str(i + 1), 11, ACCENT, "middle", "600"))
    # arm, rotated by SMIL
    vals = [f"{-targets[0]:.1f} {bx} {by}"]
    kts = ["0"]
    for (a, c), tgt_prev, tgt in zip(times, targets[:-1], targets[1:]):
        vals += [f"{-tgt_prev:.1f} {bx} {by}", f"{-tgt:.1f} {bx} {by}"]
        kts += [f"{a:.4f}", f"{c:.4f}"]
    vals.append(f"{-targets[-1]:.1f} {bx} {by}")
    kts.append("1")
    splines = ";".join(["0.4 0 0.6 1"] * (len(vals) - 1))
    b.append(
        f'<g transform="rotate({-targets[0]} {bx} {by})">'
        f'<animateTransform attributeName="transform" type="rotate" values="{";".join(vals)}" keyTimes="{";".join(kts)}" '
        f'calcMode="spline" keySplines="{splines}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<line x1="{bx}" y1="{by}" x2="{bx + L}" y2="{by}" stroke="{ACCENT2}" stroke-width="10" stroke-linecap="round" opacity="0.85"/>'
        f'<circle cx="{bx + L}" cy="{by}" r="6" fill="#ffffff" stroke="{ACCENT2}" stroke-width="2"/></g>'
    )
    b.append(f'<circle cx="{bx}" cy="{by}" r="14" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>')
    b.append(_line(bx, by, bx + 70, by, LINE, 1, "3 3"))
    readout = [(0.0, times[0][1], "J1 = 10 deg")]
    for i in range(3):
        end = times[i + 1][1] if i < 2 else 1.0
        readout.append((times[i][1], end, f"J1 = {targets[i + 1]:.0f} deg"))
    b.append(_switch(bx - 30, by + 36, readout, dur, 12, INK, mono=True))
    # table of the commands
    xr = 400
    b.append(_t(xr, 62, "buffered commands (only J1 is not 0)", 11, MUTED))
    cols = [(xr, "#"), (xr + 30, "JointDistance.J1"), (xr + 170, "from"), (xr + 240, "to")]
    for cx, ct in cols:
        b.append(_t(cx, 84, ct, 11, INK, weight="600"))
    for i in range(3):
        y = 108 + i * 30
        b.append(_box(xr - 6, y - 18, 346, 26, LINE, FILL))
        b.append(_t(xr, y, str(i + 1), 11.5, ACCENT, weight="600"))
        b.append(_t(xr + 30, y, f"{dists[i]:+.0f} deg", 11.5, INK, mono=True))
        b.append(_t(xr + 170, y, f"{targets[i]:.0f} deg", 11.5, MUTED, mono=True))
        b.append(_t(xr + 240, y, f"{targets[i + 1]:.0f} deg", 11.5, INK, mono=True))
        b.append(_highlight(xr - 8, y - 20, 350, 30, times[i][0], times[i][1], dur, ACCENT))
    b.append(_t(xr, 214, "\"from\" = the target of the motion before", 11, INK))
    b.append(_t(xr, 230, "in the buffer (or the current position).", 11, INK))
    b.append(_t(xr, 254, "All moving joints start and stop together;", 11, MUTED))
    b.append(_t(xr, 270, "the TCP path in space is a curve.", 11, MUTED))
    b.append(_t(xr, 294, "Joint limits are checked by the robot controller.", 11, MUTED))
    return card(w, h, "".join(b), "MoveAxesRelative adds up")


# ------------------------------------------------------------------ RedefineTrackingPos


def fa_redefine_tracking() -> str:
    """A part passes the sensor; RedefineTrackingPos puts frame 5 on it from the register values."""
    w, h, dur = 760, 352, 12.0
    m = "fa-rt"
    b = [f"<defs>{_marker(m, MUTED)}{_marker(m + 'g', ACCENT2)}</defs>"]
    b.append(_t(20, 28, "RedefineTrackingPos: the tracking frame is put on the part at the moment of detection", 14, INK, weight="600"))
    # registers
    b.append(_box(20, 44, 360, 82, LINE, "#ffffff", 6))
    b.append(_t(30, 62, "real registers of the robot controller", 11.5, INK, weight="600"))
    b.append(_t(30, 80, "written before, e.g. by a camera or MC_WriteRealsFB", 10.5, MUTED))
    b.append(_t(30, 98, "[1] ... [6]: X, Y, Z, Rx, Ry, Rz of the part", 10.5, INK, mono=True))
    b.append(_t(30, 114, "[0]: belt travel since the detection", 10.5, INK, mono=True))
    # chain
    b.append(_box(400, 44, 340, 82, LINE, "#ffffff", 6))
    b.append(_t(410, 62, "SetTriggerRegister on the part sensor: EmitterID 4", 10.5, INK))
    b.append(_t(410, 80, "RedefineTrackingPos: ListenerID 4, FrameNo 5,", 10.5, INK))
    b.append(_t(410, 96, "StartIndexInitPosition 1, IndexTrackingOffset 0,", 10.5, INK))
    b.append(_t(410, 112, "ConveyorNo 1 (conveyor tracking enabled)", 10.5, INK))
    # conveyor
    cy0, cy1 = 172.0, 232.0
    b.append(f'<rect x="40" y="{cy0}" width="690" height="{cy1 - cy0}" fill="{FILL}" stroke="{LINE}"/>')
    for k in range(12):
        xx = 40 + k * 57.5
        b.append(_line(xx, cy0, xx, cy1, LINE, 1))
    ox = 60.0
    b.append(_line(ox, cy0 - 6, ox, cy1 + 6, ACCENT, 1.5))
    b.append(_t(ox, cy1 + 20, "conveyor origin", 10, ACCENT, "middle"))
    b.append(_line(600, 160, 680, 160, MUTED, 1.2, "", m))
    b.append(_t(600, 154, "belt", 10, MUTED))
    sx = 230.0
    b.append(f'<rect x="{sx - 5}" y="{cy0 - 24}" width="10" height="10" fill="#8250df"/>')
    b.append(_line(sx, cy0 - 14, sx, cy1, "#8250df", 1.2, "3 3"))
    b.append(_t(sx + 8, cy0 - 15, "part sensor", 10, "#8250df"))
    # part movement
    x_start, x_end, t_end = 80.0, 680.0, 0.92
    speed = (x_end - x_start) / t_end
    part_w = 40.0
    t_det = (sx - (x_start + part_w / 2)) / speed
    t_exe = t_det + 0.09
    x_det = x_start + part_w / 2 + speed * t_det
    x_exe = x_start + part_w / 2 + speed * t_exe
    part = f'<rect x="{-part_w / 2}" y="{cy0 + 12}" width="{part_w}" height="36" rx="3" fill="#bf8700" opacity="0.85"/>'
    frame = (
        f'<line x1="0" y1="{cy0 + 30}" x2="34" y2="{cy0 + 30}" stroke="{ACCENT2}" stroke-width="2.4" marker-end="url(#{m}g)"/>'
        f'<line x1="0" y1="{cy0 + 30}" x2="0" y2="{cy0 - 4}" stroke="{ACCENT2}" stroke-width="2.4" marker-end="url(#{m}g)"/>'
        + _t(6, cy0 - 2, "frame 5", 10, ACCENT2)
    )
    keys = [(0.0, x_start + part_w / 2, 0), (t_end, x_end + part_w / 2, 0), (1.0, x_end + part_w / 2, 0)]
    b.append(_move(part + _g(frame, t_exe, 1.0, dur), keys, dur))
    # trigger moments
    b.append(_g(_t(sx, cy0 - 30, "fires: EmitterID 4", 10.5, WARN, "middle", "600"), t_det, t_exe + 0.06, dur))
    b.append(_highlight(398, 42, 344, 86, t_det, t_exe + 0.06, dur, WARN))
    # dimensions (from the execution on)
    dy = cy1 + 34
    dims = (
        _line(ox, dy, x_det - 2, dy, ACCENT, 1.4, "", m)
        + _t((ox + x_det) / 2, dy + 15, "InitObjectPosition (registers 1 ... 6)", 10.5, ACCENT, "middle")
        + _line(x_det, dy - 8, x_det, dy + 8, MUTED, 1)
        + _line(x_det, dy, x_exe - 2, dy, ACCENT2, 1.4, "", m)
        + _t(x_exe + 6, dy + 4, "TrackingOffset (register 0)", 10.5, ACCENT2)
    )
    b.append(_g(dims, t_exe, 1.0, dur))
    b.append(
        _switch(
            20,
            316,
            [
                (0.0, t_det, "The part comes; the action RedefineTrackingPos waits for ListenerID 4 (CommandBuffered)."),
                (t_det, t_exe, "The sensor switches: the trigger function fires EmitterID 4 in the robot controller."),
                (t_exe, 1.0, "The action puts frame 5 on the part: InitObjectPosition + TrackingOffset; frame 5 now moves with the belt."),
            ],
            dur,
            11.5,
        )
    )
    b.append(_t(20, 336, "Distances exaggerated. Positions taught in frame 5 now stay on the part. The robot does not move.", 11, MUTED))
    return card(w, h, "".join(b), "RedefineTrackingPos")


# ------------------------------------------------------------------ ReadActualForce


def fa_force_torque() -> str:
    """One force at the TCP: its components with ReferenceType TOOL (tilted tool) and FRAME."""
    w, h = 760, 330
    m = "fa-ft"
    b = [f"<defs>{_marker(m + 'b', ACCENT)}{_marker(m + 'g', ACCENT2)}{_marker(m + 'r', WARN)}</defs>"]
    b.append(_t(20, 28, "ReadActualForce: the same force, given in the axes of the tool or of a frame", 14, INK, weight="600"))
    b.append(_box(20, 44, 340, 250, LINE, "#ffffff", 6))
    b.append(_t(30, 62, "side view, tool tilted by 30 deg", 11, MUTED))
    tilt = math.radians(30)
    zt = (-math.sin(tilt), -math.cos(tilt))  # tool Z (out of the tool), in X/Z of the frame
    xt = (math.cos(tilt), -math.sin(tilt))
    tcp = (205.0, 222.0)

    def sp(v: tuple[float, float], length: float, origin: tuple[float, float] = tcp) -> tuple[float, float]:
        return origin[0] + v[0] * length, origin[1] - v[1] * length

    # surface
    b.append(_line(60, 236, 330, 236, INK, 1.5))
    for k in range(14):
        xx = 64 + k * 19
        b.append(_line(xx, 236, xx - 8, 246, MUTED, 1))
    # tool body
    fl = sp(zt, -110)
    b.append(_line(fl[0], fl[1], tcp[0], tcp[1], MUTED, 10))
    b.append(f'<circle cx="{fl[0]:.1f}" cy="{fl[1]:.1f}" r="9" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>')
    b.append(_t(fl[0] + 14, fl[1] - 4, "flange, sensor", 10, MUTED))
    # tool axes at the TCP
    for v, lab in ((xt, "X tool"), (zt, "Z tool")):
        p = sp(v, 52)
        b.append(_line(tcp[0], tcp[1], p[0], p[1], ACCENT2, 2, "", m + "g"))
    px_, py_ = sp(xt, 60)
    b.append(_t(px_ + 4, py_ + 4, "X tool", 10.5, ACCENT2))
    pz_, pzy = sp(zt, 60)
    b.append(_t(pz_ - 4, pzy + 12, "Z tool", 10.5, ACCENT2, "end"))
    # frame axes
    fo = (50.0, 136.0)
    b.append(_line(fo[0], fo[1], fo[0] + 50, fo[1], ACCENT, 2, "", m + "b"))
    b.append(_line(fo[0], fo[1], fo[0], fo[1] - 50, ACCENT, 2, "", m + "b"))
    b.append(_t(fo[0] + 56, fo[1] + 4, "X frame", 10.5, ACCENT))
    b.append(_t(fo[0] + 6, fo[1] - 46, "Z frame", 10.5, ACCENT))
    # the force: 40 N along +Z of the frame
    f = (0.0, 40.0)
    tip = (tcp[0], tcp[1] - 110)
    b.append(_line(tcp[0], tcp[1], tip[0], tip[1] + 2, WARN, 2.6, "", m + "r"))
    b.append(_t(tip[0] - 8, tip[1] + 14, "F = 40 N", 11.5, WARN, "end", "600"))
    b.append(f'<circle cx="{tcp[0]}" cy="{tcp[1]}" r="4.5" fill="{INK}"/>')
    b.append(_t(tcp[0] + 8, tcp[1] - 6, "TCP", 10.5, INK))
    tool_vals = [f[0] * xt[0] + f[1] * xt[1], 0.0, f[0] * zt[0] + f[1] * zt[1], 0.0, 0.0, 0.0]
    frame_vals = [f[0], 0.0, f[1], 0.0, 0.0, 0.0]
    # table
    xr = 384
    b.append(_t(xr, 62, "OutCmd.ActualForce", 12, INK, mono=True))
    hdr = [(xr, "index"), (xr + 54, "meaning"), (xr + 216, "TOOL"), (xr + 296, "FRAME")]
    for cx, ct in hdr:
        b.append(_t(cx, 86, ct, 11, INK, weight="600"))
    meanings = ["force X [N]", "force Y [N]", "force Z [N]", "torque around X [Nm]", "torque around Y [Nm]", "torque around Z [Nm]"]
    for i in range(6):
        y = 108 + i * 22
        if i % 2 == 0:
            b.append(f'<rect x="{xr - 6}" y="{y - 15}" width="362" height="22" fill="{FILL}"/>')
        b.append(_t(xr, y, f"[{i}]", 11, INK, mono=True))
        b.append(_t(xr + 54, y, meanings[i], 11, INK))
        b.append(_t(xr + 250, y, f"{tool_vals[i] + 0.0:.1f}", 11, ACCENT2, "end", mono=True))
        b.append(_t(xr + 336, y, f"{frame_vals[i] + 0.0:.1f}", 11, ACCENT, "end", mono=True))
    b.append(_t(xr, 252, "ReferenceType = TOOL: axes of tool ToolNo", 11, ACCENT2))
    b.append(_t(xr, 268, "ReferenceType = FRAME: axes of frame FrameNo", 11, ACCENT))
    b.append(_t(xr, 288, "Signs follow the axes drawn here.", 10.5, MUTED))
    b.append(_t(20, 314, "CalibrationData = number of the load data for the gravity compensation of the sensor. The sensor is configured on the robot.", 11, MUTED))
    return card(w, h, "".join(b), "ReadActualForce reference")


# ------------------------------------------------------------------ ActivateWorkArea


def fa_work_area_activation() -> str:
    """The same motion twice: area not watched - the robot passes; area activated - the motion is aborted."""
    w, h, dur = 760, 340, 14.0
    b = [_t(20, 28, "ActivateWorkArea: the robot controller watches the area only after the activation", 14, INK, weight="600")]
    b.append(_t(20, 48, "Work area 1: AreaMode = TRUE (the robot must stay outside), ReactionMode = ABORT. Top view.", 11, MUTED))
    ax, ay, aw, ah = 330.0, 70.0, 140.0, 90.0
    t_act, t_p2 = 0.44, 0.52
    inactive = f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" fill="{FILL}" stroke="{MUTED}" stroke-dasharray="5 4"/>' + _t(ax + aw / 2, ay + ah / 2 + 4, "not watched", 11, MUTED, "middle")
    active = f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" fill="{WARN}" fill-opacity="0.12" stroke="{WARN}" stroke-width="1.6"/>' + _t(ax + aw / 2, ay + ah / 2 + 4, "watched", 11, WARN, "middle", "600")
    b.append(_g(inactive, 0.0, t_act + 0.03, dur))
    b.append(_g(active, t_act + 0.03, 1.0, dur))
    py = ay + ah / 2
    b.append(_line(80, py, 680, py, LINE, 1.2, "4 4"))
    b.append(_t(80, py + 26, "start", 10, MUTED, "middle"))
    b.append(_t(680, py + 26, "target", 10, MUTED, "middle"))
    r = 9.0
    t1a, t1b = 0.05, 0.35
    speed = 600 / (t1b - t1a)
    x_stop = ax - r - 2
    t_stop = t_p2 + (x_stop - 80) / speed
    tcp = f'<circle cx="0" cy="0" r="{r}" fill="#ffffff" stroke="{ACCENT}" stroke-width="2.4"/><circle cx="0" cy="0" r="2.5" fill="{ACCENT}"/>'
    keys = [(0.0, 80, py), (t1a, 80, py), (t1b, 680, py), (0.40, 680, py), (0.41, 80, py), (t_p2, 80, py), (t_stop, x_stop, py), (1.0, x_stop, py)]
    b.append(_move(tcp, keys, dur))
    b.append(_g(_t(x_stop - 12, py - 18, "ABORT: robot stops, error", 11, WARN, "end", "600"), t_stop, 1.0, dur))
    # lanes
    x0, gw = 230.0, 500.0
    b.append(_digital_lane(x0, gw, 192, "ParCmd.ActivateArea", [(t_act - 0.02, 1.0)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 222, "Execute", [(t_act - 0.02, t_act + 0.10)], ACCENT, "in"))
    b.append(_digital_lane(x0, gw, 252, "Done", [(t_act + 0.03, t_act + 0.10)], ACCENT2, "out"))
    b.append(_cursor(x0, gw, 188, 274, dur))
    b.append(
        _switch(
            20,
            300,
            [
                (0.0, t_act, "Not activated: the robot crosses the area; nothing happens."),
                (t_act, t_p2, "ActivateWorkArea with ActivateArea = TRUE: Done when the robot watches the area."),
                (t_p2, 1.0, "The same motion again: the robot controller reacts as defined (here ABORT)."),
            ],
            dur,
            12,
        )
    )
    b.append(_t(20, 322, "ActivateArea = FALSE switches the watching off again. Work areas are not a safety function.", 11, MUTED))
    return card(w, h, "".join(b), "ActivateWorkArea")
