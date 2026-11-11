"""Figures of the concept pages RobotTask, Sequences, States and Triggers ({{figure cc_...}}).

- cc_startup_handshake: the start-up of MC_RobotTaskFB over time (Control, TelegramState, steps, outputs).
- cc_lifesign_loss: both LifeSign counters; the robot's counter stops, the timeout runs out, 16#80A5.
- cc_command_routing: where commands go - primary sequence, secondary sequence or parallel.
- cc_status_bits: the motion bits of the status word during two blended motions.
- cc_trigger_modes: TRIGGER_ONCE, TRIGGER_MULTIPLE and TRIGGER_CONTINUOUS when a trigger fires several times.
"""

from __future__ import annotations

from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["cc_startup_handshake", "cc_lifesign_loss", "cc_command_routing", "cc_status_bits", "cc_trigger_modes"]

PURPLE = "#8250df"
GOLD = "#fff8c5"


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


def _title(text: str) -> str:
    return f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">{escape(text)}</text>'


def _label(y: float, text: str, size: int = 12, color: str = INK) -> str:
    return f'<text x="20" y="{y:.1f}" font-size="{size}" fill="{color}">{escape(text)}</text>'


def _bus(x0: float, x1: float, y: float, h: float, text: str, color: str, fill: str = "#ffffff", size: int = 11) -> str:
    """A value segment of a signal-time diagram (hexagon with the value inside)."""
    m = y + h / 2
    s = (
        f'<path d="M{x0 + 4:.1f},{y:.1f} L{x1 - 4:.1f},{y:.1f} L{x1:.1f},{m:.1f} L{x1 - 4:.1f},{y + h:.1f} '
        f'L{x0 + 4:.1f},{y + h:.1f} L{x0:.1f},{m:.1f} Z" fill="{fill}" stroke="{color}" stroke-width="1.4"/>'
    )
    if text:
        s += f'<text x="{(x0 + x1) / 2:.1f}" y="{m + 4:.1f}" text-anchor="middle" font-size="{size}" font-family="Consolas, Menlo, monospace" fill="{INK}">{escape(text)}</text>'
    return s


def _digital(x0: float, gw: float, y: float, h: float, spans: list[tuple[float, float]], color: str) -> str:
    """A binary signal: high inside the spans (fractions of gw), low outside."""
    def on(t: float) -> bool:
        return any(a <= t < b for a, b in spans)

    edges = sorted({0.0, 1.0, *[a for a, _ in spans], *[b for _, b in spans]})
    pts: list[str] = []
    level = None
    for t in edges:
        x = x0 + gw * t
        new = y if on(t) else y + h
        if level is None:
            pts.append(f"{x:.1f},{new:.1f}")
        else:
            pts.append(f"{x:.1f},{level:.1f}")
            pts.append(f"{x:.1f},{new:.1f}")
        level = new
    fills = "".join(
        f'<rect x="{x0 + gw * a:.1f}" y="{y:.1f}" width="{gw * (b - a):.1f}" height="{h:.1f}" fill="{color}" opacity="0.10"/>' for a, b in spans
    )
    return fills + f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>'


def _cursor(x0: float, gw: float, y0: float, y1: float, dur: float) -> str:
    """Time cursor sweeping once over the diagram per loop."""
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.75">'
        f'<animate attributeName="x1" values="{x0};{x0 + gw:.1f}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0};{x0 + gw:.1f}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _reveal(x0: float, gw: float, y0: float, y1: float, dur: float) -> str:
    """White curtain that uncovers the diagram behind the cursor (the future is hidden)."""
    return (
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{gw:.1f}" height="{y1 - y0:.1f}" fill="#ffffff" opacity="0.82">'
        f'<animate attributeName="x" values="{x0:.1f};{x0 + gw:.1f}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="width" values="{gw:.1f};0" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )


# ------------------------------------------------------------------ RobotTask: start-up


def cc_startup_handshake() -> str:
    """The start-up of MC_RobotTaskFB: handshake on Control/TelegramState, then the start-up steps."""
    w, h = 760, 405
    dur = 14.0
    # phases: t0, t1, Control, TelegramState, active step (-1 = none), caption
    phases = [
        (0.00, 0.10, "RESET", "INITIALIZED (old)", 0, "The robot is still initialized from an earlier connection: RESET first."),
        (0.10, 0.22, "INITIALIZE", "READY_FOR_INITIALIZATION", 0, "The robot is ready: the RobotTask requests INITIALIZE."),
        (0.22, 0.28, "NONE", "INITIALIZED", 1, "INITIALIZED: the major SRCI versions are compared; LifeSign supervision starts."),
        (0.28, 0.40, "NONE", "INITIALIZED", 2, "ReadMessages is enabled and stays enabled: messages reach the MessageLog."),
        (0.40, 0.52, "NONE", "INITIALIZED", 3, "ExchangeConfiguration sends ParCfg.Rob.Parameter and stays enabled."),
        (0.52, 0.64, "NONE", "INITIALIZED", 4, "ReadRobotData reads the robot data. Then Initialized = TRUE: commands are possible."),
        (0.64, 0.87, "NONE", "INITIALIZED", 5, "Tools, frames, loads ... are compared and copied as set in SynchronizationModes."),
        (0.87, 1.00, "NONE", "INITIALIZED", -1, "All selected data are in step: Synchronized = TRUE."),
    ]
    steps = [
        "1  handshake: RESET / INITIALIZE",
        "1  compare the SRCI major version",
        "2-3  ReadMessages (stays enabled)",
        "4-5  ExchangeConfiguration (stays enabled)",
        "6-7  ReadRobotData → Initialized",
        "synchronization → Synchronized",
    ]
    body = [_title("Start-up of MC_RobotTaskFB after the rising edge of Enable")]
    # the two partners
    bx_p, bx_r, by, bw, bh = 20, 530, 50, 210, 92
    for x, name, col in ((bx_p, "RobotTask (PLC)", ACCENT), (bx_r, "robot controller", ACCENT2)):
        body.append(f'<rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{FILL}" stroke="{col}" stroke-width="2"/>')
        body.append(f'<text x="{x + 12}" y="{by + 22}" font-size="13" font-weight="600" fill="{col}">{escape(name)}</text>')
    body.append(f'<text x="{bx_p + 12}" y="{by + 48}" font-size="11" fill="{MUTED}">Control (telegram header)</text>')
    body.append(f'<text x="{bx_r + 12}" y="{by + 48}" font-size="11" fill="{MUTED}">TelegramState (telegram header)</text>')
    for t0, t1, ctrl, state, _, _ in phases:
        body.append(
            f'<text x="{bx_p + 12}" y="{by + 72}" font-size="13" font-weight="600" font-family="Consolas, Menlo, monospace" '
            f'fill="{ACCENT if ctrl != "NONE" else MUTED}" opacity="0">{escape(ctrl)}{_show(t0, t1, dur)}</text>'
        )
        body.append(
            f'<text x="{bx_r + 12}" y="{by + 72}" font-size="12" font-weight="600" font-family="Consolas, Menlo, monospace" '
            f'fill="{ACCENT2 if state == "INITIALIZED" else INK}" opacity="0">{escape(state)}{_show(t0, t1, dur)}</text>'
        )
    # telegrams in both directions, every cycle
    ax0, ax1 = bx_p + bw + 6, bx_r - 6
    for y, a, b, col in ((by + 34, ax0, ax1, ACCENT), (by + 64, ax1, ax0, ACCENT2)):
        body.append(f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}" stroke="{col}" stroke-width="1.5"/>')
        tip = 8 if b > a else -8
        body.append(f'<path d="M{b},{y} L{b - tip},{y - 5} L{b - tip},{y + 5} Z" fill="{col}"/>')
        body.append(
            f'<circle r="4" cy="{y}" fill="{col}"><animate attributeName="cx" values="{a};{b}" dur="0.7s" repeatCount="indefinite"/></circle>'
        )
    body.append(f'<text x="{(ax0 + ax1) / 2}" y="{by + 54}" text-anchor="middle" font-size="11" fill="{MUTED}">one telegram each way in every cycle</text>')
    # the steps as a checklist
    sy = by + bh + 26
    body.append(f'<text x="20" y="{sy}" font-size="12" font-weight="600" fill="{MUTED}">start-up steps (number = _stepCmd in ErrorAddTxt)</text>')
    for k, text in enumerate(steps):
        y = sy + 12 + k * 26
        active = [(t0, t1) for t0, t1, _, _, s, _ in phases if s == k]
        a0, a1 = min(t for t, _ in active), max(t for _, t in active)
        body.append(f'<rect x="20" y="{y}" width="420" height="22" rx="4" fill="{FILL}" stroke="{LINE}"/>')
        body.append(f'<rect x="20" y="{y}" width="420" height="22" rx="4" fill="{GOLD}" stroke="{PURPLE}" stroke-width="2" opacity="0">{_show(a0, a1, dur)}</rect>')
        body.append(f'<text x="44" y="{y + 15}" font-size="12" fill="{INK}">{escape(text)}</text>')
        body.append(f'<text x="28" y="{y + 16}" font-size="13" font-weight="700" fill="{ACCENT2}" opacity="0">✓{_show(a1, 1.0, dur)}</text>')
    # outputs over time
    x0, gw = 560.0, 180.0
    ly = sy + 12
    body.append(f'<text x="{x0 - 100}" y="{sy}" font-size="12" font-weight="600" fill="{MUTED}">outputs over time</text>')
    for k, (name, spans) in enumerate((("Enable", [(0.0, 1.0)]), ("Busy", [(0.0, 1.0)]), ("Initialized", [(0.64, 1.0)]), ("Synchronized", [(0.87, 1.0)]))):
        y = ly + k * 38
        body.append(f'<text x="{x0 - 100}" y="{y + 15}" font-size="12" fill="{INK}">{name}</text>')
        body.append(_digital(x0, gw, y, 18, spans, ACCENT if name == "Enable" else ACCENT2))
    y_end = ly + 4 * 38 - 16
    body.append(_reveal(x0, gw, ly - 4, y_end, dur))
    body.append(_cursor(x0, gw, ly - 4, y_end, dur))
    # caption
    yc = sy + 12 + len(steps) * 26 + 28
    for t0, t1, _, _, _, cap in phases:
        body.append(f'<text x="20" y="{yc}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(cap)}{_show(t0, t1, dur)}</text>')
    body.append(
        f'<text x="20" y="{yc + 24}" font-size="11" fill="{MUTED}">Each step has 5 s; otherwise Error with ERR_TIMEOUT_CMD. Without any data set in SynchronizationModes, Synchronized stays FALSE.</text>'
    )
    return card(w, h, "".join(body), "Start-up of the RobotTask")

# ------------------------------------------------------------------ RobotTask: LifeSign


def cc_lifesign_loss() -> str:
    """Both LifeSign counters per cycle; the robot's counter stops, the timeout runs out."""
    w, h = 760, 365
    n = 24
    dur = 12.0
    x0 = 190.0
    cw = 22.5
    gw = n * cw
    stop = 9  # the robot's counter does not change from this cycle on
    timeout_cycles = 6  # LifeSignTimeOut + CycleTime in cycles (example)
    fall = stop + timeout_cycles
    top = 60
    body = [_title("LifeSign: both sides count every cycle; a counter that stops ends the connection")]
    body.append(f'<text x="{x0}" y="{top - 14}" font-size="11" fill="{MUTED}">one column = one PLC cycle</text>')
    rows = ["LifeSign PLC â†’ robot", "LifeSign robot â†’ PLC", "unchanged for", "Initialized", "ErrorID"]
    ys = [top + i * 44 for i in range(len(rows))]
    for y, name in zip(ys, rows):
        body.append(_label(y + 16, name))
    for k in range(n + 1):
        x = x0 + k * cw
        body.append(f'<line x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{ys[-1] + 26}" stroke="{LINE}" stroke-width="0.6"/>')
    # counters: 1..15, then 1 again (0 only in the very first cycle)
    plc = [(3 + k - 1) % 15 + 1 for k in range(n)]
    rob = [((7 + k - 1) % 15 + 1) if k < stop else ((7 + stop - 2) % 15 + 1) for k in range(n)]
    for k in range(n):
        x = x0 + k * cw
        body.append(f'<rect x="{x + 2:.1f}" y="{ys[0]:.1f}" width="{cw - 4:.1f}" height="20" rx="3" fill="#ffffff" stroke="{ACCENT}"/>')
        body.append(f'<text x="{x + cw / 2:.1f}" y="{ys[0] + 14:.1f}" text-anchor="middle" font-size="10" fill="{INK}">{plc[k]}</text>')
        frozen = k >= stop
        body.append(
            f'<rect x="{x + 2:.1f}" y="{ys[1]:.1f}" width="{cw - 4:.1f}" height="20" rx="3" fill="{"#ffebe9" if frozen else "#ffffff"}" stroke="{WARN if frozen else ACCENT2}"/>'
        )
        body.append(f'<text x="{x + cw / 2:.1f}" y="{ys[1] + 14:.1f}" text-anchor="middle" font-size="10" fill="{INK}">{rob[k]}</text>')
    # time since the last change: a ramp from the stop up to the timeout
    yb = ys[2]
    xs, xe = x0 + (stop - 1) * cw, x0 + fall * cw
    body.append(f'<line x1="{x0:.1f}" y1="{yb + 22}" x2="{x0 + gw:.1f}" y2="{yb + 22}" stroke="{MUTED}"/>')
    body.append(f'<polygon points="{xs:.1f},{yb + 22} {xe:.1f},{yb + 2} {xe:.1f},{yb + 22}" fill="#ffebe9" stroke="{WARN}"/>')
    body.append(f'<line x1="{x0:.1f}" y1="{yb + 2}" x2="{x0 + gw:.1f}" y2="{yb + 2}" stroke="{WARN}" stroke-dasharray="4 3"/>')
    body.append(f'<text x="{x0 + 4:.1f}" y="{yb - 2}" font-size="10" fill="{WARN}">LifeSignTimeOut + CycleTime</text>')
    # Initialized and ErrorID
    tf = fall / n
    body.append(_digital(x0, gw, ys[3], 20, [(0.0, tf)], ACCENT2))
    body.append(_bus(x0, x0 + gw * tf, ys[4], 20, "0", ACCENT2))
    body.append(_bus(x0 + gw * tf, x0 + gw, ys[4], 20, "16#80A5", WARN, GOLD))
    y_end = ys[-1] + 26
    body.append(_reveal(x0, gw, top - 6, y_end, dur))
    body.append(_cursor(x0, gw, top - 6, y_end, dur))
    yc = y_end + 34
    ts = (stop - 1) / n
    for t0, t1, cap in (
        (0.0, ts, "Both counters change in every cycle: the connection is alive."),
        (ts, tf, "The robot's counter stops (fieldbus, network or robot). The RobotTask waits for the timeout."),
        (tf, 1.0, "Timeout: Initialized and Synchronized fall, ErrorID 16#80A5. Reset Enable and set it again."),
    ):
        body.append(f'<text x="20" y="{yc}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(cap)}{_show(t0, t1, dur)}</text>')
    body.append(
        f'<text x="20" y="{yc + 26}" font-size="11" fill="{MUTED}">The robot watches the PLC counter in the same way (LifeSignTimeOut from ExchangeConfiguration) and reports 16#A5.</text>'
    )
    return card(w, h, "".join(body), "LifeSign")


# ------------------------------------------------------------------ Sequences: where commands go


def cc_command_routing() -> str:
    """Commands arrive one after the other and go to the primary sequence, the secondary sequence or parallel."""
    w, h = 760, 450
    dur = 16.0
    slot_w, slot_h, gap = 122, 46, 8
    qx = 200  # first slot of the queues
    y_pri, y_sec, y_par = 90, 200, 300
    body = [_title("Where a command goes: ExecMode decides â€“ primary, secondary or parallel")]
    # lanes
    for y, name, note, col in (
        (y_pri, "primary sequence", "one after the other", ACCENT),
        (y_sec, "secondary sequence", "only while it is active", MUTED),
        (y_par, "parallel", "at once, next to the motions", ACCENT2),
    ):
        body.append(f'<rect x="{qx - 8}" y="{y - 8}" width="{4 * (slot_w + gap) + 8}" height="{slot_h + 16}" rx="8" fill="{FILL}" stroke="{col}" stroke-width="1.5"/>')
        body.append(f'<text x="20" y="{y + 18}" font-size="13" font-weight="600" fill="{col}">{escape(name)}</text>')
        body.append(f'<text x="20" y="{y + 36}" font-size="11" fill="{MUTED}">{escape(note)}</text>')
    body.append(f'<text x="{qx}" y="{y_pri - 14}" font-size="11" fill="{MUTED}">active â† waiting</text>')
    body.append(f'<text x="{qx}" y="{y_sec + 28}" font-size="12" fill="{MUTED}">empty â€“ SetSequence or GroupJog would make it active</text>')
    src = (684.0, 44.0)
    # command: (label, mode text, t_arrive, lane, slot, t_leave, color)
    cmds = [
        ("MoveLinear 1", "BUFFER / PRIMARY", 0.04, y_pri, 0, 0.66, ACCENT),
        ("MoveLinear 2", "BUFFER / PRIMARY", 0.14, y_pri, 1, 0.66, ACCENT),
        ("WriteOutputs", "BUFFERED / PRIMARY", 0.24, y_pri, 2, 0.66, ACCENT),
        ("ReadPosition", "PARALLEL", 0.36, y_par, 0, 0.46, ACCENT2),
        ("ReadPosition", "CONTINUOUS", 0.48, y_par, 1, 1.0, ACCENT2),
        ("MoveLinear 3", "ABORT / PRIMARY", 0.62, y_pri, 0, 1.0, WARN),
    ]
    fly = 0.05
    for label, mode, ta, lane, slot, tl, col in cmds:
        tx = qx + slot * (slot_w + gap)
        ty = lane
        dx0, dy0 = src[0] - tx, src[1] - ty
        kt = f"0;{ta:.4f};{min(ta + fly, 0.999):.4f};1"
        body.append(
            f'<g opacity="0">{_show(ta, tl, dur)}'
            f'<animateTransform attributeName="transform" type="translate" values="{dx0:.1f},{dy0:.1f};{dx0:.1f},{dy0:.1f};0,0;0,0" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<rect x="{tx}" y="{ty}" width="{slot_w}" height="{slot_h}" rx="6" fill="#ffffff" stroke="{col}" stroke-width="2"/>'
            f'<text x="{tx + 8}" y="{ty + 19}" font-size="12" font-weight="600" fill="{INK}">{escape(label)}</text>'
            f'<text x="{tx + 8}" y="{ty + 36}" font-size="10" fill="{col}">{escape(mode)}</text></g>'
        )
    # the active motion in the primary sequence is highlighted
    for t0, t1 in ((0.09, 0.66), (0.67, 1.0)):
        body.append(
            f'<rect x="{qx - 3}" y="{y_pri - 3}" width="{slot_w + 6}" height="{slot_h + 6}" rx="8" fill="none" stroke="{INK}" stroke-width="2.5" opacity="0">{_show(t0, t1, dur)}</rect>'
        )
    # the parallel read runs at once and is done
    body.append(
        f'<text x="{qx + 4}" y="{y_par + slot_h + 22}" font-size="11" fill="{ACCENT2}" opacity="0">done at once{_show(0.41, 0.47, dur)}</text>'
    )
    body.append(
        f'<text x="{qx + slot_w + gap + 4}" y="{y_par + slot_h + 22}" font-size="11" fill="{ACCENT2}" opacity="0">repeats until DEACTIVATE{_show(0.53, 1.0, dur)}</text>'
    )
    # the aborted commands
    body.append(
        f'<text x="{qx + slot_w + gap}" y="{y_pri + slot_h + 22}" font-size="11" fill="{WARN}" opacity="0">the old commands end with CommandAborted{_show(0.66, 0.95, dur)}</text>'
    )
    # source
    body.append(f'<rect x="{src[0] - 4}" y="{src[1] - 4}" width="56" height="34" rx="6" fill="{FILL}" stroke="{MUTED}"/>')
    body.append(f'<text x="{src[0] + 24}" y="{src[1] + 17}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK}">PLC</text>')
    caps = [
        (0.0, 0.14, "MoveLinear 1: AbortingMode BUFFER + SequenceFlag PRIMARY â†’ appended; the queue was empty, so it runs."),
        (0.14, 0.24, "MoveLinear 2 waits behind it (blending is possible because it is already there)."),
        (0.24, 0.36, "WriteOutputs with ProcessingMode BUFFERED waits for the motions before it."),
        (0.36, 0.48, "ReadPosition PARALLEL (SequenceFlag NO_SEQUENCE) runs at once, the robot keeps moving."),
        (0.48, 0.62, "ReadPosition CONTINUOUS keeps its place and repeats until DEACTIVATE."),
        (0.62, 1.0, "MoveLinear 3 with ABORT replaces everything in the primary sequence and starts at once."),
    ]
    for t0, t1, cap in caps:
        body.append(f'<text x="20" y="{h - 18}" font-size="12" font-weight="600" fill="{INK}" opacity="0">{escape(cap)}{_show(t0, t1, dur)}</text>')
    return card(w, h, "".join(body), "Command routing")


# ------------------------------------------------------------------ States: status bits


def cc_status_bits() -> str:
    """Two blended motions and an interruption: velocity and the bits of the status word."""
    w, h = 760, 425
    dur = 12.0
    x0, gw = 190.0, 550.0
    n = 220
    # velocity profile (fractions of the loop): motion 1 0.06..0.46, blend 0.38..0.50, motion 2 to 0.86
    ev = {
        "start": 0.06, "acc_end": 0.16, "blend0": 0.36, "blend1": 0.48,
        "int0": 0.58, "int1": 0.66, "cont": 0.72, "acc2_end": 0.78, "dec0": 0.84, "stop": 0.92,
    }

    def v(t: float) -> float:
        if t < ev["start"] or t >= ev["stop"]:
            return 0.0
        if t < ev["acc_end"]:
            return (t - ev["start"]) / (ev["acc_end"] - ev["start"])
        if t < ev["blend0"]:
            return 1.0
        if t < ev["blend1"]:  # blending: a small dip between the two motions
            u = (t - ev["blend0"]) / (ev["blend1"] - ev["blend0"])
            return 1.0 - 0.35 * (1 - abs(2 * u - 1))
        if t < ev["int0"]:
            return 1.0
        if t < ev["int1"]:  # GroupInterrupt: braking on the path
            return 1.0 - (t - ev["int0"]) / (ev["int1"] - ev["int0"])
        if t < ev["cont"]:
            return 0.0
        if t < ev["acc2_end"]:
            return (t - ev["cont"]) / (ev["acc2_end"] - ev["cont"])
        if t < ev["dec0"]:
            return 1.0
        return 1.0 - (t - ev["dec0"]) / (ev["stop"] - ev["dec0"])

    top = 52
    vh = 70
    body = [_title("Status word during two blended motions with a pause â€“ the bits follow the motion")]
    body.append(_label(top + 40, "TCP velocity"))
    pts = " ".join(f"{x0 + gw * k / n:.1f},{top + vh - vh * v(k / n):.1f}" for k in range(n + 1))
    body.append(f'<line x1="{x0}" y1="{top + vh}" x2="{x0 + gw}" y2="{top + vh}" stroke="{MUTED}"/>')
    body.append(f'<polyline points="{x0},{top + vh} {pts} {x0 + gw},{top + vh}" fill="{FILL}" stroke="{ACCENT}" stroke-width="2"/>')
    for t, txt in ((ev["start"], "Move 1"), (ev["blend0"], "blending into Move 2"), (ev["int0"], "GroupInterrupt"), (ev["cont"], "GroupContinue")):
        body.append(f'<text x="{x0 + gw * t + 2:.1f}" y="{top - 4}" font-size="10" fill="{MUTED}">{escape(txt)}</text>')
        body.append(f'<line x1="{x0 + gw * t:.1f}" y1="{top}" x2="{x0 + gw * t:.1f}" y2="{top + vh}" stroke="{LINE}" stroke-dasharray="3 3"/>')
    moving = [(ev["start"], ev["int1"]), (ev["cont"], ev["stop"])]
    acc = [(ev["start"], ev["acc_end"]), (ev["blend1"] - 0.06, ev["blend1"]), (ev["cont"], ev["acc2_end"])]
    dec = [(ev["blend0"], ev["blend1"] - 0.06), (ev["int0"], ev["int1"]), (ev["dec0"], ev["stop"])]
    const = [(ev["acc_end"], ev["blend0"]), (ev["blend1"], ev["int0"]), (ev["acc2_end"], ev["dec0"])]
    blend = [(ev["blend0"], ev["blend1"])]
    paused = [(ev["int0"], ev["cont"])]
    lanes = [
        ("IsMoving (bit 0)", moving, ACCENT2),
        ("Accelerating (bit 15)", acc, ACCENT2),
        ("ConstantVelocity (bit 17)", const, ACCENT2),
        ("Decelerating (bit 16)", dec, ACCENT2),
        ("IsBlending (bit 4)", blend, PURPLE),
        ("PrimarySequencePaused (bit 1)", paused, WARN),
    ]
    y = top + vh + 22
    for name, spans, col in lanes:
        body.append(_label(y + 14, name, 11))
        body.append(_digital(x0, gw, y, 16, spans, col))
        y += 30
    # sequence state as bus
    body.append(_label(y + 14, "RaSequenceState (bits 8-9)", 11))
    for a, b, txt, col in (
        (0.0, ev["start"], "IDLE", ACCENT),
        (ev["start"], ev["int0"], "EXECUTING", ACCENT2),
        (ev["int0"], ev["cont"], "INTERRUPTED", WARN),
        (ev["cont"], ev["stop"], "EXECUTING", ACCENT2),
        (ev["stop"], 1.0, "IDLE", ACCENT),
    ):
        body.append(_bus(x0 + gw * a, x0 + gw * b, y, 18, txt, col, "#ffffff", 10))
    y_end = y + 24
    body.append(_reveal(x0, gw, top - 2, y_end, dur))
    body.append(_cursor(x0, gw, top - 2, y_end, dur))
    yc = y_end + 30
    caps = [
        (0.0, ev["start"], "Idle: nothing in the sequence."),
        (ev["start"], ev["blend0"], "Move 1 accelerates, then runs at constant velocity."),
        (ev["blend0"], ev["blend1"], "IsBlending: the robot already moves towards the target of Move 2."),
        (ev["blend1"], ev["int0"], "Move 2 runs."),
        (ev["int0"], ev["cont"], "GroupInterrupt: the robot brakes on the path and waits; the sequence is INTERRUPTED."),
        (ev["cont"], ev["stop"], "GroupContinue: Move 2 is completed."),
        (ev["stop"], 1.0, "Done: the sequence is empty, IDLE again."),
    ]
    for t0, t1, cap in caps:
        body.append(f'<text x="20" y="{yc}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(cap)}{_show(t0, t1, dur)}</text>')
    body.append(
        f'<text x="20" y="{yc + 24}" font-size="11" fill="{MUTED}">Bits 15-17 only work if the robot supports them (UserData.AcceleratingSupported, DeceleratingSupported, ConstantVelocitySupported).</text>'
    )
    return card(w, h, "".join(body), "Status word bits")


# ------------------------------------------------------------------ Triggers: processing modes of actions


def cc_trigger_modes() -> str:
    """One trigger fires several times; three actions with different ProcessingModes react."""
    w, h = 760, 400
    dur = 12.0
    x0, gw = 190.0, 550.0
    fires = [0.14, 0.40, 0.64]
    stop = 0.80
    deact = 0.90
    top = 60
    body = [_title("The same trigger fires three times â€“ what the actions do in each ProcessingMode")]
    # trigger lane
    body.append(_label(top + 16, "trigger fires"))
    body.append(f'<line x1="{x0}" y1="{top + 22}" x2="{x0 + gw}" y2="{top + 22}" stroke="{MUTED}"/>')
    for t in fires:
        x = x0 + gw * t
        body.append(f'<line x1="{x:.1f}" y1="{top + 22}" x2="{x:.1f}" y2="{top}" stroke="{PURPLE}" stroke-width="3"/>')
        body.append(f'<text x="{x + 4:.1f}" y="{top + 2}" font-size="11" fill="{PURPLE}">+8</text>')
    xs = x0 + gw * stop
    body.append(f'<line x1="{xs:.1f}" y1="{top + 22}" x2="{xs:.1f}" y2="{top + 44}" stroke="{WARN}" stroke-width="3"/>')
    body.append(f'<text x="{xs + 4:.1f}" y="{top + 44}" font-size="11" fill="{WARN}">âˆ’8 (stop)</text>')
    rows_y = [top + 70, top + 150, top + 230]
    pulse = 0.035
    # TRIGGER_ONCE
    y = rows_y[0]
    body.append(_label(y + 4, "TRIGGER_ONCE", 12, INK))
    body.append(_label(y + 20, "runs once, then Done", 11, MUTED))
    body.append(_digital(x0, gw, y - 6, 18, [(fires[0], fires[0] + pulse)], ACCENT2))
    body.append(_bus(x0, x0 + gw * fires[0], y + 22, 16, "CommandBuffered", ACCENT, "#ffffff", 10))
    body.append(_bus(x0 + gw * (fires[0] + pulse), x0 + gw, y + 22, 16, "Done â€“ later triggers find no action", MUTED, FILL, 10))
    # TRIGGER_MULTIPLE
    y = rows_y[1]
    body.append(_label(y + 4, "TRIGGER_MULTIPLE", 12, INK))
    body.append(_label(y + 20, "runs at every trigger", 11, MUTED))
    body.append(_digital(x0, gw, y - 6, 18, [(t, t + pulse) for t in fires], ACCENT2))
    seg = [(0.0, fires[0], "0"), (fires[0], fires[1], "1"), (fires[1], fires[2], "2"), (fires[2], deact, "3")]
    for a, b, txt in seg:
        body.append(_bus(x0 + gw * a, x0 + gw * b, y + 22, 16, f"InvocationCounter {txt}" if b - a > 0.2 else txt, ACCENT, "#ffffff", 10))
    body.append(_bus(x0 + gw * deact, x0 + gw, y + 22, 16, "removed", MUTED, FILL, 10))
    xd = x0 + gw * deact
    body.append(f'<text x="{xd - 4:.1f}" y="{y - 10}" text-anchor="end" font-size="10" fill="{WARN}">DEACTIVATE from the PLC</text>')
    body.append(f'<line x1="{xd:.1f}" y1="{y - 14}" x2="{xd:.1f}" y2="{y + 38}" stroke="{WARN}" stroke-dasharray="3 3"/>')
    # TRIGGER_CONTINUOUS
    y = rows_y[2]
    body.append(_label(y + 4, "TRIGGER_CONTINUOUS", 12, INK))
    body.append(_label(y + 20, "starts, repeats until stopped", 11, MUTED))
    ticks = []
    t = fires[0]
    while t < stop - 0.005:
        ticks.append((t, min(t + 0.018, stop)))
        t += 0.04
    body.append(_digital(x0, gw, y - 6, 18, ticks, ACCENT2))
    body.append(_bus(x0, x0 + gw * fires[0], y + 22, 16, "waits", ACCENT, "#ffffff", 10))
    body.append(_bus(x0 + gw * fires[0], x0 + gw * stop, y + 22, 16, "runs again and again", ACCENT2, "#ffffff", 10))
    body.append(_bus(x0 + gw * stop, x0 + gw, y + 22, 16, "stopped", MUTED, FILL, 10))
    y_end = rows_y[2] + 44
    body.append(_reveal(x0, gw, top - 14, y_end, dur))
    body.append(_cursor(x0, gw, top - 14, y_end, dur))
    yc = y_end + 30
    caps = [
        (0.0, fires[0], "All three actions wait in the robot controller with ListenerID 8."),
        (fires[0], fires[1], "First trigger: every action runs. TRIGGER_ONCE is finished (Done)."),
        (fires[1], stop, "Further triggers: only TRIGGER_MULTIPLE runs again and counts."),
        (stop, deact, "A trigger with EmitterID âˆ’8 stops the continuous action."),
        (deact, 1.0, "The PLC sends the MULTIPLE action again with DEACTIVATE: it is removed."),
    ]
    for t0, t1, cap in caps:
        body.append(f'<text x="20" y="{yc}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(cap)}{_show(t0, t1, dur)}</text>')
    body.append(
        f'<text x="20" y="{yc + 24}" font-size="11" fill="{MUTED}">Which modes a block offers is listed on its page; trigger functions themselves use TRIGGER_ONCE or TRIGGER_MULTIPLE.</text>'
    )
    return card(w, h, "".join(body), "Trigger processing modes")
