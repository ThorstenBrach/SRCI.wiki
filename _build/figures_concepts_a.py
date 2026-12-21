"""Figures of the concept pages Architecture, Diagnostics and Profiles ({{figure ca_...}}).

- ca_layers: a command passes the four layers of client and server and comes back as a response.
- ca_telegram_exchange: telegrams in every cycle; a long command in three fragments, a short one with
  a higher priority in between, the acknowledgements and the responses, and the outputs of the block.
- ca_message_flow: messages of the robot and of the blocks arrive in the message buffer, newest
  first; MessageLevel filters on the robot side; GroupReset empties the buffer.
- ca_profile_check: the start-up reads RCSupportedFunctions; a supported block is sent, an
  unsupported one ends with ERR_FUNCTION_NOT_SUPPORTED without anything being sent.
"""

from __future__ import annotations

from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["ca_layers", "ca_telegram_exchange", "ca_message_flow", "ca_profile_check"]

PURPLE = "#8250df"
PALE_GREEN = "#dafbe1"
PALE_RED = "#ffebe9"
PALE_BLUE = "#ddf4ff"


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


def _group(t0: float, t1: float, dur: float, body: str) -> str:
    """A group that is visible only between t0 and t1."""
    anim = _show(t0, t1, dur)
    start = 0 if anim and t0 > 0.0 else 1
    return f'<g opacity="{start}">{anim}{body}</g>'


def _text(x: float, y: float, s: str, size: float = 12, color: str = INK, anchor: str = "start", weight: str = "", mono: bool = False) -> str:
    w = f' font-weight="{weight}"' if weight else ""
    f = ' font-family="Consolas, Menlo, monospace"' if mono else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{w}{f}>{escape(s)}</text>'


def _box(x: float, y: float, w: float, h: float, stroke: str, fill: str = FILL, rx: float = 6, sw: float = 1.5) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def _dot(points: list[tuple[float, float]], times: list[float], dur: float, color: str, r: float = 7) -> str:
    """A dot that moves along the points at the given times (fractions of the loop) and is hidden otherwise."""
    kt = [0.0, *times, 1.0]
    xs = [points[0][0], *[p[0] for p in points], points[-1][0]]
    ys = [points[0][1], *[p[1] for p in points], points[-1][1]]
    # visible only between the first and the last time
    t0, t1 = times[0], times[-1]
    op_k = f"0;{t0:.4f};{t1:.4f};1"
    return (
        f'<circle r="{r}" fill="{color}" opacity="0">'
        f'<animate attributeName="cx" values="{";".join(f"{v:.1f}" for v in xs)}" keyTimes="{";".join(f"{v:.4f}" for v in kt)}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{";".join(f"{v:.1f}" for v in ys)}" keyTimes="{";".join(f"{v:.4f}" for v in kt)}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="{op_k}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
        "</circle>"
    )


def _arrow_defs(ids_colors: list[tuple[str, str]]) -> str:
    return "<defs>" + "".join(
        f'<marker id="{i}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="{c}"/></marker>'
        for i, c in ids_colors
    ) + "</defs>"


def _digital(x0: float, cw: float, y: float, label: str, spans: list[tuple[int, int]], cycles: int, color: str) -> str:
    """Binary signal over whole cycles: high from cycle a (incl.) to b (excl.)."""
    hi, lo = y, y + 14
    pts: list[str] = []
    level = lo
    for c in range(cycles + 1):
        new = hi if any(a <= c < b for a, b in spans) else lo
        x = x0 + c * cw
        if not pts:
            pts.append(f"{x:.1f},{new}")
        elif new != level:
            pts.append(f"{x:.1f},{level}")
            pts.append(f"{x:.1f},{new}")
        level = new
    pts.append(f"{x0 + cycles * cw:.1f},{level}")
    fills = "".join(
        f'<rect x="{x0 + a * cw:.1f}" y="{hi}" width="{(min(b, cycles) - a) * cw:.1f}" height="14" fill="{color}" opacity="0.10"/>' for a, b in spans
    )
    return _text(20, y + 12, label, 11) + fills + f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>'


# ------------------------------------------------------------------ Architecture: layers


def ca_layers() -> str:
    """Four layers on both sides; a command goes down, across and up, the response comes back."""
    w, h = 760, 360
    dur = 10.0
    layers = [
        ("Application", "function blocks: Execute, Done, Error", "robot functions: move, read, write"),
        ("Command management", "command register: ID, priority, state", "command register of the robot"),
        ("Transport", "fragments, Seq / Ack", "fragments put together again"),
        ("Network", "telegram in every cycle, LifeSign", "telegram in every cycle, LifeSign"),
    ]
    xl, xr, bw, bh, gap, y0 = 40, 450, 270, 50, 12, 70
    s = [
        _text(20, 28, "A command passes four layers - on the client and on the robot controller", 14, weight="600"),
        _text(xl + bw / 2, 56, "Client: PLC, Python or C++", 13, ACCENT, "middle", "600"),
        _text(xr + bw / 2, 56, "Server: robot controller", 13, ACCENT2, "middle", "600"),
    ]
    centers_l, centers_r = [], []
    for i, (name, left, right) in enumerate(layers):
        y = y0 + i * (bh + gap)
        for x, note, color, centers in ((xl, left, ACCENT, centers_l), (xr, right, ACCENT2, centers_r)):
            s.append(_box(x, y, bw, bh, color))
            s.append(_text(x + 12, y + 21, name, 13, weight="600"))
            s.append(_text(x + 12, y + 39, note, 11, MUTED))
            centers.append((x + bw - 22, y + bh / 2))
    yb = y0 + 3 * (bh + gap) + bh / 2
    s.append(f'<line x1="{xl + bw}" y1="{yb}" x2="{xr}" y2="{yb}" stroke="{MUTED}" stroke-width="3"/>')
    s.append(_text((xl + bw + xr) / 2, yb - 10, "fieldbus or TCP/IP", 11, MUTED, "middle"))
    s.append(_text((xl + bw + xr) / 2, yb + 18, "a block of bytes,", 11, MUTED, "middle"))
    s.append(_text((xl + bw + xr) / 2, yb + 32, "both directions", 11, MUTED, "middle"))
    # command: down the left stack, across, up the right stack
    cmd_pts = [centers_l[0], centers_l[1], centers_l[2], centers_l[3], centers_r[3], centers_r[2], centers_r[1], centers_r[0]]
    cmd_t = [0.02, 0.08, 0.14, 0.20, 0.30, 0.36, 0.42, 0.48]
    rsp_pts = list(reversed(cmd_pts))
    rsp_t = [0.56, 0.62, 0.68, 0.74, 0.84, 0.90, 0.95, 0.99]
    s.append(_dot(cmd_pts, cmd_t, dur, ACCENT))
    s.append(_dot(rsp_pts, rsp_t, dur, ACCENT2))
    ys = y0 + 4 * (bh + gap) + 18
    s.append(_group(0.0, 0.52, dur, _text(w / 2, ys, "Command: Execute -> entry with ID and priority -> fragments -> telegrams -> robot", 12, ACCENT, "middle")))
    s.append(_group(0.52, 1.0, dur, _text(w / 2, ys, "Response: state of the command (buffered, active, done, error) and results -> outputs", 12, ACCENT2, "middle")))
    return card(w, h, "".join(s), "Layers of client and server")


# ------------------------------------------------------------------ Architecture: telegram exchange


def ca_telegram_exchange() -> str:
    """Nine cycles of telegrams: a motion in three fragments, a read with higher priority, acks and responses."""
    w = 760
    cycles = 9
    dur = 13.5
    x0, x1 = 170, 745
    cw = (x1 - x0) / cycles
    y_num, y_plc, y_rc, th = 52, 66, 162, 76
    # content of the telegrams (lines); the first line is the header
    plc = [
        ["LS 1", "Seq 1", "ID 7 · 1/3"],
        ["LS 2", "Seq 2", "ID 8 · all", "ID 7 · 2/3"],
        ["LS 3", "Seq 3", "ID 7 · 3/3"],
        ["LS 4", "", "header only"],
        ["LS 5", "", "header only"],
        ["LS 6", "", "header only"],
        ["LS 7", "", "header only"],
        ["LS 8", "", "header only"],
        ["LS 9", "", "header only"],
    ]
    rc = [
        ["LS 1", "", "header only"],
        ["LS 2", "Ack 1", ""],
        ["LS 3", "Ack 2", ""],
        ["LS 4", "Ack 3", "ID 8", "DONE"],
        ["LS 5", "", "ID 7", "BUFFERED"],
        ["LS 6", "", "ID 7", "ACTIVE"],
        ["LS 7", "", "header only", "(moving)"],
        ["LS 8", "", "header only", "(moving)"],
        ["LS 9", "", "ID 7", "DONE"],
    ]
    plc_color = [ACCENT, ACCENT, ACCENT] + [LINE] * 6
    rc_color = [LINE, ACCENT2, ACCENT2, ACCENT2, ACCENT2, ACCENT2, LINE, LINE, ACCENT2]
    lanes_y0 = y_rc + th + 26
    lanes = [
        ("Move: Busy", [(0, 8)], ACCENT2),
        ("Move: CommandBuffered", [(4, 9)], ACCENT2),
        ("Move: Active", [(5, 8)], ACCENT2),
        ("Move: Done", [(8, 9)], ACCENT2),
        ("Read: Busy", [(1, 3)], PURPLE),
        ("Read: Done", [(3, 9)], PURPLE),
    ]
    lane_h = 22
    h = lanes_y0 + len(lanes) * lane_h + 54
    s = [
        _text(20, 28, "Telegrams in every cycle: a motion in three fragments, a read with a higher priority", 14, weight="600"),
        _text(20, y_plc + 20, "PLC → robot", 12, ACCENT, weight="600"),
        _text(20, y_plc + 36, "telegram", 11, MUTED),
        _text(20, y_rc + 20, "robot → PLC", 12, ACCENT2, weight="600"),
        _text(20, y_rc + 36, "telegram", 11, MUTED),
    ]
    for c in range(cycles):
        x = x0 + c * cw
        s.append(_text(x + cw / 2, y_num, f"cycle {c + 1}", 11, MUTED, "middle"))
        t_on = (c + 0.15) / (cycles + 1)
        for y, lines, color in ((y_plc, plc[c], plc_color[c]), (y_rc, rc[c], rc_color[c])):
            body = [
                _box(x + 3, y, cw - 6, th, color, "#ffffff", 4, 1.4),
                f'<rect x="{x + 3:.1f}" y="{y}" width="{cw - 6:.1f}" height="16" rx="4" fill="{FILL}" stroke="{color}" stroke-width="1.4"/>',
                _text(x + cw / 2, y + 12, lines[0], 10, MUTED, "middle", mono=True),
            ]
            for k, line in enumerate(lines[1:]):
                if line:
                    col = INK if line not in ("header only", "(moving)") else MUTED
                    if line.startswith("ID 8") or (c == 3 and y == y_rc and line.startswith("DONE")):
                        col = PURPLE
                    body.append(_text(x + cw / 2, y + 31 + k * 14, line, 10, col, "middle"))
            s.append(_group(t_on, 1.0, dur, "".join(body)))
        # little arrows between the rows: the telegram travels
        s.append(_group(t_on, 1.0, dur, f'<line x1="{x + cw / 2:.1f}" y1="{y_plc + th + 2}" x2="{x + cw / 2:.1f}" y2="{y_rc - 2}" stroke="{LINE}" stroke-width="1" stroke-dasharray="2 3"/>'))
    # cursor over the cycles
    s.append(
        f'<rect x="{x0}" y="{y_num - 12}" width="{cw:.1f}" height="{lanes_y0 + len(lanes) * lane_h - y_num + 14:.1f}" fill="{WARN}" opacity="0.06">'
        f'<animate attributeName="x" values="{";".join(f"{x0 + c * cw:.1f}" for c in range(cycles))};{x0 + (cycles - 1) * cw:.1f}" '
        f'keyTimes="{";".join(f"{c / (cycles + 1):.4f}" for c in range(cycles))};1" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    # outputs of the blocks
    for i, (label, spans, color) in enumerate(lanes):
        s.append(_digital(x0, cw, lanes_y0 + i * lane_h, label, spans, cycles, color))
    yn = lanes_y0 + len(lanes) * lane_h + 14
    s.append(_text(20, yn, "Move = MC_MoveLinearAbsoluteFB (ID 7, Priority NORMAL), Read = MC_ReadActualPositionFB (ID 8, Priority HIGH,", 11, MUTED))
    s.append(_text(20, yn + 14, "started in cycle 2, so it goes first). LS = LifeSign. Simplified: the robot answers in the next cycle;", 11, MUTED))
    s.append(_text(20, yn + 28, "the PLC sends a new telegram sequence only after the robot has acknowledged the previous one (Ack).", 11, MUTED))
    return card(w, h, "".join(s), "Telegram exchange with fragments")


# ------------------------------------------------------------------ Diagnostics: message flow


def ca_message_flow() -> str:
    """Messages of the robot and of a block arrive in the buffer; MessageLevel filters; GroupReset clears."""
    w, h = 760, 400
    dur = 14.0
    s = [
        _text(20, 28, "How messages reach AxesGroup.MessageLog (MessageLevel = WARNING, LogLevel = INFO)", 14, weight="600"),
        _arrow_defs([("caMfA", MUTED)]),
    ]
    # sources
    rx, ry, rw, rh = 20, 60, 200, 92
    s += [
        _box(rx, ry, rw, rh, ACCENT2),
        _text(rx + 12, ry + 22, "Robot controller", 13, weight="600"),
        _text(rx + 12, ry + 40, "messages of RI, RC, RA", 11, MUTED),
        _text(rx + 12, ry + 56, "filtered by MessageLevel", 11, MUTED),
        _text(rx + 12, ry + 72, "before they are sent", 11, MUTED),
    ]
    bx, by, bw, bh = 20, 222, 200, 92
    s += [
        _box(bx, by, bw, bh, ACCENT),
        _text(bx + 12, by + 22, "Function blocks", 13, weight="600"),
        _text(bx + 12, by + 40, "new ErrorID, WarningID,", 11, MUTED),
        _text(bx + 12, by + 56, "InfoID of a block", 11, MUTED),
        _text(bx + 12, by + 72, "(type CMD)", 11, MUTED),
    ]
    # transfer of robot messages
    gx, gy = 250, 92
    s += [
        _box(gx, gy - 22, 150, 44, MUTED, "#ffffff"),
        _text(gx + 75, gy - 4, "ReadMessages", 12, INK, "middle", "600"),
        _text(gx + 75, gy + 12, "one per answer, MsgID ack", 10, MUTED, "middle"),
        f'<line x1="{rx + rw}" y1="{gy}" x2="{gx - 2}" y2="{gy}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#caMfA)"/>',
    ]
    # buffer
    lx, ly, lw, lh = 450, 60, 290, 300
    row_h = 46
    s += [
        _box(lx, ly, lw, lh, INK, "#ffffff", 8, 1.6),
        _text(lx + 12, ly + 22, "AxesGroup.MessageLog.Messages", 12, weight="600", mono=True),
        _text(lx + 12, ly + 38, "index 0 = newest", 11, MUTED),
        f'<line x1="{gx + 150}" y1="{gy}" x2="{lx - 2}" y2="{gy}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#caMfA)"/>',
        f'<polyline points="{bx + bw},{by + bh / 2} {(bx + bw + lx) / 2},{by + bh / 2} {(bx + bw + lx) / 2},{ly + 150} {lx - 2},{ly + 150}" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#caMfA)"/>',
    ]
    sev_color = {"DEBUG": MUTED, "INFO": ACCENT, "WARNING": "#9a6700", "ERROR": WARN}
    msgs = {
        "w": ("WARNING", "RA", "example: axis 3 near its limit"),
        "e": ("ERROR", "CMD", "MC_ReadToolDataFB : 16#8413 ToolNo"),
        "r": ("ERROR", "RA", "example: collision detected"),
    }
    # (time of arrival, content of the buffer after it, text under the buffer)
    states = [
        (0.00, [], ""),
        (0.20, ["w"], ""),
        (0.40, ["e", "w"], ""),
        (0.58, ["r", "e", "w"], ""),
        (0.76, [], "GroupReset: buffer cleared"),
    ]
    for k, (t0, content, note) in enumerate(states):
        t1 = states[k + 1][0] if k + 1 < len(states) else 1.0
        body = []
        for i, key in enumerate(content):
            sev, typ, text = msgs[key]
            yy = ly + 50 + i * row_h
            body.append(_box(lx + 10, yy, lw - 20, row_h - 6, sev_color[sev], "#ffffff" if i else "#fff8c5", 4, 1.3))
            body.append(_text(lx + 18, yy + 16, f"[{i}]  {typ}  {sev}", 11, sev_color[sev], weight="600", mono=True))
            body.append(_text(lx + 18, yy + 32, text, 11, INK))
        body.append(_text(lx + 12, ly + lh - 14, f"MessagesEntries = {len(content)}", 11, MUTED, mono=True))
        if note:
            body.append(_text(lx + lw / 2, ly + 160, note, 12, WARN, "middle", "600"))
        s.append(_group(t0, t1, dur, "".join(body)))
    # moving dots
    s.append(_dot([(rx + rw, gy), (gx, gy), (gx + 150, gy), (lx, gy)], [0.12, 0.14, 0.17, 0.20], dur, "#9a6700"))
    s.append(_dot([(bx + bw, by + bh / 2), ((bx + bw + lx) / 2, by + bh / 2), ((bx + bw + lx) / 2, ly + 150), (lx, ly + 150)], [0.33, 0.36, 0.38, 0.40], dur, WARN))
    s.append(_dot([(rx + rw, gy), (gx, gy), (gx + 150, gy), (lx, gy)], [0.50, 0.52, 0.55, 0.58], dur, WARN))
    # a DEBUG / INFO message that the robot does not send
    s.append(_group(0.02, 0.11, dur, _text(rx + rw / 2, ry + rh + 18, "INFO message: not sent (below MessageLevel)", 11, MUTED, "middle")))
    # GroupReset label
    s.append(_group(0.70, 0.92, dur, _box(bx, by + bh + 14, bw, 26, WARN, PALE_RED, 4) + _text(bx + bw / 2, by + bh + 31, "GroupReset: Execute", 12, WARN, "middle", "600")))
    s.append(_text(20, h - 14, "The messages of the robot and of the blocks share one buffer. Robot messages arrive one after the other.", 11, MUTED))
    return card(w, h, "".join(s), "Message flow into the message buffer")


# ------------------------------------------------------------------ Profiles: check at connection


def ca_profile_check() -> str:
    """Start-up reads RCSupportedFunctions; then a supported and an unsupported block are started."""
    w, h = 760, 430
    dur = 13.0
    s = [_text(20, 28, "The profile check: what the robot reports at start-up decides what the library sends", 14, weight="600")]
    s.append(_arrow_defs([("caPcA", MUTED), ("caPcG", ACCENT2), ("caPcR", WARN)]))
    steps = ["INITIALIZE", "ReadMessages", "ExchangeConfiguration", "ReadRobotData", "Initialized"]
    sw = [100, 120, 170, 130, 110]
    x = 20.0
    y = 48
    t_steps = [0.02, 0.09, 0.16, 0.23, 0.33]
    for i, (name, ww) in enumerate(zip(steps, sw)):
        s.append(_box(x, y, ww, 30, MUTED, "#ffffff", 5, 1.2))
        t1 = t_steps[i + 1] if i + 1 < len(t_steps) else 1.0
        hl = _box(x, y, ww, 30, ACCENT, PALE_BLUE, 5, 2)
        s.append(_group(t_steps[i], t1 if i < 4 else 1.0, dur, hl))
        s.append(_text(x + ww / 2, y + 20, name, 12, INK, "middle", "600" if i in (3, 4) else ""))
        if i < len(steps) - 1:
            s.append(f'<line x1="{x + ww + 2}" y1="{y + 15}" x2="{x + ww + 18}" y2="{y + 15}" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#caPcA)"/>')
        x += ww + 22
    # grid of RCSupportedFunctions
    gx, gy = 20, 118
    s.append(_text(gx, gy, "AxesGroup.State.RobotData.RCSupportedFunctions (a selection of the bits)", 12, weight="600", mono=False))
    cells = [
        ("ReadRobotData", "pre"), ("ExchangeConfiguration", "pre"), ("ReadMessages", "pre"), ("EnableRobot", "core"),
        ("GroupReset", "core"), ("MoveAxesAbsolute", "core"), ("MoveLinearAbsolute", "core"), ("GroupJog", "core"),
        ("GroupStop", "core"), ("WriteToolData", "core"), ("ReadDigitalInputs", "ext"), ("CalculateFrame", "ext"),
        ("CallSubprogram", "ext"), ("MoveSpline", "opt"), ("ActivateWorkArea", "opt"), ("FreeDrive", "opt"),
        ("MoveCircularAbsolute", "ext"), ("BrakeTest", "opt"), ("ForceControl", "opt"), ("ConfigureConveyor", "opt"),
    ]
    cols, cwid, chgt = 4, 178, 26
    t_read = 0.30
    pos: dict[str, tuple[float, float]] = {}
    for i, (name, kind) in enumerate(cells):
        cx = gx + (i % cols) * (cwid + 6)
        cy = gy + 12 + (i // cols) * (chgt + 6)
        pos[name] = (cx, cy)
        on_at = 0.0 if kind == "pre" else (t_read if kind in ("core", "ext") else None)
        s.append(_box(cx, cy, cwid, chgt, LINE, FILL, 4, 1))
        if on_at is not None:
            s.append(_group(on_at, 1.0, dur, _box(cx, cy, cwid, chgt, ACCENT2, PALE_GREEN, 4, 1.4)))
        s.append(_text(cx + 10, cy + 17, name, 11, INK, mono=True))
        val_off = _text(cx + cwid - 10, cy + 17, "FALSE", 10, MUTED, "end", mono=True)
        val_on = _text(cx + cwid - 10, cy + 17, "TRUE", 10, ACCENT2, "end", mono=True)
        if on_at is None:
            s.append(val_off)
        elif on_at == 0.0:
            s.append(val_on)
        else:
            s.append(_group(0.0, on_at, dur, val_off))
            s.append(_group(on_at, 1.0, dur, val_on))
    s.append(_group(0.0, t_read, dur, _text(gx + 200, gy + 12 + 5 * (chgt + 6) + 14, "Before ReadRobotData only the start-up bits are TRUE.", 11, MUTED)))
    s.append(_group(t_read, 1.0, dur, _text(gx + 200, gy + 12 + 5 * (chgt + 6) + 14, "Example robot: Core + Extended", 11, MUTED)))
    # the two blocks
    by = 332
    ok_x, bad_x = 20, 400
    t_ok, t_bad = 0.45, 0.68
    blk_ok = (
        _box(ok_x, by, 340, 34, ACCENT)
        + _text(ok_x + 10, by + 22, "MC_MoveCircularAbsoluteFB: rising edge of Execute", 12, INK)
    )
    s.append(_group(t_ok, 1.0, dur, blk_ok))
    c_ok = pos["MoveCircularAbsolute"]
    s.append(_group(t_ok + 0.04, 1.0, dur,
        f'<line x1="{ok_x + 170}" y1="{by - 2}" x2="{c_ok[0] + 89:.0f}" y2="{c_ok[1] + chgt + 2:.0f}" stroke="{ACCENT2}" stroke-width="1.6" marker-end="url(#caPcG)"/>'))
    s.append(_group(t_ok + 0.09, 1.0, dur, _text(ok_x + 10, by + 54, "bit TRUE: command sent → Busy, CommandBuffered ...", 12, ACCENT2, weight="600")))
    blk_bad = (
        _box(bad_x, by, 340, 34, ACCENT)
        + _text(bad_x + 10, by + 22, "MC_ForceControlFB: rising edge of Enable", 12, INK)
    )
    s.append(_group(t_bad, 1.0, dur, blk_bad))
    c_bad = pos["ForceControl"]
    s.append(_group(t_bad + 0.04, 1.0, dur,
        f'<line x1="{bad_x + 170}" y1="{by - 2}" x2="{c_bad[0] + 89:.0f}" y2="{c_bad[1] + chgt + 2:.0f}" stroke="{WARN}" stroke-width="1.6" marker-end="url(#caPcR)"/>'))
    s.append(_group(t_bad + 0.09, 1.0, dur, _text(bad_x + 10, by + 54, "bit FALSE: Error, ErrorID = 5", 12, WARN, weight="600")
                    + _text(bad_x + 10, by + 70, "ERR_FUNCTION_NOT_SUPPORTED - nothing is sent", 11, WARN)))
    return card(w, h, "".join(s), "Profile check at start-up")
