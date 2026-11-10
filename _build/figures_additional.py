"""Figures of the block pages of the groups Additional and WorkAreas (used as {{figure NAME}}).

Measuring input, ActivateNextCommand, work area reactions, ShiftPosition modes and the
UnitMeasurement modes. Same style as figures.py: SVG with SMIL animations on a light card,
computed motions with a trapezoidal velocity profile.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "add_measuring_input",
    "add_activate_next_command",
    "add_work_area_reaction",
    "add_shift_position",
    "add_unit_measurement",
]

PART = "#bf8700"


# ------------------------------------------------------------------ small helpers (copied, no import of figures)


def _profile(tau: float, ramp: float = 0.25) -> float:
    """Normalized distance s(t) of a trapezoidal velocity profile (t, s in 0..1)."""
    tau = min(1.0, max(0.0, tau))
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return 0.5 * vmax / ramp * tau * tau
    if tau < 1.0 - ramp:
        return 0.5 * vmax * ramp + vmax * (tau - ramp)
    r = 1.0 - tau
    return 1.0 - 0.5 * vmax / ramp * r * r


def _show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _move(points: list[tuple[float, float]], dur: float) -> str:
    """animateTransform (translate) through the points, one per frame."""
    vals = ";".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'


def _lamp(cx: float, cy: float, on: list[tuple[float, float]], dur: float, color: str) -> str:
    """Round lamp that is lit in the intervals ``on`` (fractions of the loop)."""
    times, vals = ["0"], ["#ffffff"]
    for t0, t1 in on:
        times += [f"{t0:.4f}", f"{t1:.4f}"]
        vals += [color, "#ffffff"]
    if len(times) > 1 and float(times[1]) == 0.0:
        times, vals = times[1:], vals[1:]
        times[0] = "0"
    return (
        f'<circle cx="{cx}" cy="{cy}" r="7" fill="#ffffff" stroke="{INK}">'
        f'<animate attributeName="fill" values="{";".join(vals)}" keyTimes="{";".join(times)}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )


def _trace(x0: float, y: float, w: float, label: str, high: list[tuple[float, float]], color: str = ACCENT2) -> str:
    """Binary signal over the loop time: label left of x0, high in the intervals ``high``."""
    h = 14
    pts = [f"{x0:.1f},{y + h}"]
    for t0, t1 in high:
        a, b = x0 + t0 * w, x0 + t1 * w
        pts += [f"{a:.1f},{y + h}", f"{a:.1f},{y}", f"{b:.1f},{y}", f"{b:.1f},{y + h}"]
    pts.append(f"{x0 + w:.1f},{y + h}")
    s = [f'<text x="{x0 - 10:.0f}" y="{y + 11}" text-anchor="end" font-size="12" fill="{INK}">{escape(label)}</text>']
    for t0, t1 in high:
        s.append(f'<rect x="{x0 + t0 * w:.1f}" y="{y}" width="{(t1 - t0) * w:.1f}" height="{h}" fill="{color}" opacity="0.10"/>')
    s.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>')
    return "".join(s)


def _cursor(x0: float, w: float, y0: float, y1: float, dur: float) -> str:
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="1.5" opacity="0.7">'
        f'<animate attributeName="x1" from="{x0}" to="{x0 + w:.1f}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{x0}" to="{x0 + w:.1f}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _first(frames: list[float], cond) -> float:
    """Fraction of the loop of the first frame for which ``cond(value)`` holds."""
    n = len(frames) - 1
    for k, v in enumerate(frames):
        if cond(v):
            return k / n
    return 1.0


# ------------------------------------------------------------------ MC_MeasuringInputFB


def add_measuring_input() -> str:
    """A gripped part passes a sensor; the robot latches its position at the rising and falling edge."""
    w, h = 760, 380
    dur = 10.0
    n = 400
    x_start, x_end = 80.0, 680.0
    t_go, t_stop = 0.10, 0.80
    half = 60.0  # half length of the part [px]
    sensor = 380.0
    xs = []
    for k in range(n + 1):
        t = k / n
        s = _profile((t - t_go) / (t_stop - t_go), 0.3)
        xs.append(x_start + (x_end - x_start) * s)
    t_rise = _first(xs, lambda x: x + half >= sensor)
    t_fall = _first(xs, lambda x: x - half > sensor)
    x_rise, x_fall = sensor - half, sensor + half

    def mm(x: float) -> float:
        return 400.0 + 2.0 * (x - x_start)

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Measuring input: the robot latches its position at the edges of a sensor</text>',
        f'<text x="20" y="48" font-size="12" fill="{MUTED}">MeasuringMode = MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_RISING, sensor on Index 1 / BitNumber 0</text>',
    ]
    # robot rail and sensor
    body.append(f'<rect x="40" y="66" width="680" height="6" rx="2" fill="{LINE}"/>')
    body.append(f'<rect x="{sensor - 10}" y="196" width="20" height="16" rx="2" fill="{MUTED}"/>')
    body.append(f'<text x="{sensor + 16}" y="210" font-size="11" fill="{MUTED}">sensor</text>')
    beam_on = f'<animate attributeName="stroke" values="{LINE};{WARN};{LINE}" keyTimes="0;{t_rise:.4f};{t_fall:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    body.append(f'<line x1="{sensor}" y1="196" x2="{sensor}" y2="140" stroke="{LINE}" stroke-width="3" stroke-dasharray="4 3">{beam_on}</line>')
    # gripper with part (TCP = centre of the part)
    body.append(
        f'<g>{_move([(x, 0.0) for x in xs], dur)}'
        f'<rect x="-8" y="70" width="16" height="34" fill="{INK}"/>'
        f'<rect x="-30" y="100" width="60" height="8" rx="2" fill="{ACCENT}"/>'
        f'<rect x="{-half}" y="108" width="{2 * half}" height="28" rx="3" fill="{PART}" stroke="{INK}"/>'
        f'<circle cx="0" cy="122" r="3.5" fill="#ffffff" stroke="{INK}"/>'

        f"</g>"
    )
    body.append(f'<text x="{x_start - half}" y="154" font-size="11" fill="{MUTED}">gripped part, TCP in its middle</text>')
    # ruler with the latched positions
    ry = 238
    body.append(f'<line x1="{x_start}" y1="{ry}" x2="{x_end}" y2="{ry}" stroke="{MUTED}"/>')
    for x in range(int(x_start), int(x_end) + 1, 50):
        body.append(f'<line x1="{x}" y1="{ry}" x2="{x}" y2="{ry + 5}" stroke="{MUTED}"/>')
    body.append(f'<text x="{x_start}" y="{ry + 17}" font-size="10" fill="{MUTED}">X of the TCP [mm]</text>')
    for i, (t, x) in enumerate(((t_rise, x_rise), (t_fall, x_fall)), start=1):
        anchor = "end" if i == 1 else "start"
        dx = -8 if i == 1 else 8
        body.append(
            f'<g opacity="0">{_show(t, 0.97, dur)}'
            f'<path d="M{x:.1f},{ry - 1} l-6,-10 h12 z" fill="{WARN}"/>'
            f'<text x="{x + dx:.1f}" y="{ry - 14}" text-anchor="{anchor}" font-size="11" font-family="Consolas, Menlo, monospace" fill="{WARN}">Measurings[{i}].X = {mm(x):.1f}</text>'
            f"</g>"
        )
    body.append(
        f'<text x="{sensor}" y="{ry + 30}" text-anchor="middle" font-size="12" fill="{INK}" opacity="0">'
        f"part length = {mm(x_fall) - mm(x_rise):.1f} mm (difference of the two positions){_show(t_fall, 0.97, dur)}</text>"
    )
    # signals
    lx, lw = 150.0, 580.0
    y0 = 290
    body.append(_trace(lx, y0, lw, "Execute", [(0.03, 0.97)], ACCENT))
    body.append(_trace(lx, y0 + 22, lw, "sensor input", [(t_rise, t_fall)], WARN))
    body.append(_trace(lx, y0 + 44, lw, "Busy", [(0.03, t_fall)]))
    body.append(_trace(lx, y0 + 66, lw, "Done", [(t_fall, 0.97)]))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 82, dur))
    return card(w, h, "".join(body), "Measuring input")


# ------------------------------------------------------------------ MC_ActivateNextCommandFB


def add_activate_next_command() -> str:
    """A search motion is cut short when a sensor fires; the next motion starts at once."""
    w, h = 760, 400
    dur = 9.0
    n = 360
    top, target, contact = 130.0, 268.0, 205.0  # y of the start, the programmed end, the contact
    x1, x2 = 250.0, 560.0
    t_go = 0.08
    # motion 1: slow search downwards (ramp, then constant speed towards the target)
    t_ramp, v = 0.05, 260.0  # fraction of the loop, px per loop fraction... scaled below
    frames: list[tuple[float, float]] = []
    t_contact = None
    t_brake = 0.035
    t_next = 0.30
    y_cut = None
    for k in range(n + 1):
        t = k / n
        if t_contact is None or t < t_contact:
            if t < t_go:
                y = top
            elif t < t_go + t_ramp:
                y = top + 0.5 * v / t_ramp * (t - t_go) ** 2
            else:
                y = top + 0.5 * v * t_ramp + v * (t - t_go - t_ramp)
            if t_contact is None and y >= contact:
                t_contact = t
            frames.append((x1, y))
            continue
        tb = t - t_contact
        if y_cut is None:
            y_cut = frames[-1][1]
        if tb < t_brake:
            y = y_cut + v * tb - 0.5 * v / t_brake * tb * tb
            frames.append((x1, y))
            continue
        y_stop = y_cut + 0.5 * v * t_brake
        s = _profile((tb - t_brake) / t_next, 0.3)
        frames.append((x1 + (x2 - x1) * s, y_stop + (top - y_stop) * s))
    assert t_contact is not None
    t_m2 = t_contact + t_brake
    t_m2_end = t_m2 + t_next
    y_stop = frames[int(round(t_m2 * n))][1]

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">ActivateNextCommand: the running motion ends early, the next one starts</text>',
        f'<text x="20" y="48" font-size="12" fill="{MUTED}">Search downwards until the sensor touches the stack, then go on at once (ProcessingMode TRIGGER_ONCE)</text>',
    ]
    # table and stack
    body.append(f'<rect x="40" y="288" width="680" height="6" fill="{MUTED}"/>')
    stack_top = contact + 4  # the sensor tip touches the top, the robot brakes into the spring of the sensor
    body.append(f'<rect x="{x1 - 50}" y="{stack_top}" width="100" height="{288 - stack_top}" fill="{PART}" stroke="{INK}" opacity="0.85"/>')
    for yy in range(int(stack_top + 14), 288, 14):
        body.append(f'<line x1="{x1 - 50}" y1="{yy}" x2="{x1 + 50}" y2="{yy}" stroke="{INK}" stroke-width="0.6" opacity="0.5"/>')
    body.append(f'<text x="{x1 - 58}" y="{280}" text-anchor="end" font-size="11" fill="{MUTED}">stack (height unknown)</text>')
    # programmed path of motion 1 and of motion 2
    body.append(f'<line x1="{x1}" y1="{top}" x2="{x1}" y2="{target}" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    body.append(f'<circle cx="{x1}" cy="{target}" r="4" fill="#ffffff" stroke="{MUTED}"/>')
    body.append(f'<line x1="{x1 + 4}" y1="{target}" x2="{x1 + 62}" y2="{target}" stroke="{MUTED}" stroke-width="0.8"/>')
    body.append(f'<text x="{x1 + 66}" y="{target + 4}" font-size="11" fill="{MUTED}">P1: programmed end of the search (not reached)</text>')
    body.append(f'<circle cx="{x2}" cy="{top}" r="4" fill="#ffffff" stroke="{MUTED}"/>')
    body.append(f'<text x="{x2 + 10}" y="{top + 4}" font-size="11" fill="{MUTED}">P2: next motion</text>')
    trail = " ".join(f"{x:.1f},{y:.1f}" for x, y in frames[int(t_go * n): int(t_m2_end * n) + 1])
    body.append(f'<polyline points="{trail}" fill="none" stroke="{ACCENT}" stroke-width="1.5" opacity="0.5"/>')
    # gripper with sensor tip (TCP = tip at the bottom), drawn above the TCP
    body.append(
        f'<g>{_move(frames, dur)}'
        f'<rect x="-8" y="-70" width="16" height="34" fill="{INK}"/>'
        f'<rect x="-26" y="-38" width="52" height="10" rx="2" fill="{ACCENT}"/>'
        f'<rect x="-3" y="-28" width="6" height="28" fill="{ACCENT}"/>'
        f"</g>"
    )
    # the contact
    body.append(
        f'<g opacity="0">{_show(t_contact, t_contact + 0.18, dur)}'
        f'<circle cx="{x1}" cy="{y_stop:.1f}" r="10" fill="none" stroke="{WARN}" stroke-width="2"/>'
        f'<text x="{x1 + 66}" y="{y_stop + 20:.1f}" font-size="12" fill="{WARN}">sensor fires: the trigger function emits its ID,</text>'
        f'<text x="{x1 + 66}" y="{y_stop + 36:.1f}" font-size="12" fill="{WARN}">ActivateNextCommand (ListenerID = this ID) ends motion 1</text>'
        f"</g>"
    )
    # signals
    lx, lw = 190.0, 540.0
    y0 = 314
    body.append(_trace(lx, y0, lw, "motion 1 (search) active", [(t_go, t_contact)], ACCENT))
    body.append(_trace(lx, y0 + 22, lw, "sensor input", [(t_contact, 0.97)], WARN))
    body.append(_trace(lx, y0 + 44, lw, "motion 2 active", [(t_m2, t_m2_end)], ACCENT))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 60, dur))
    return card(w, h, "".join(body), "ActivateNextCommand")


# ------------------------------------------------------------------ work areas


def add_work_area_reaction() -> str:
    """The robot crosses a work area with AreaMode TRUE; behavior for the three ReactionMode values."""
    w, h = 760, 430
    dur = 11.0
    n = 440
    xa, xb = 70.0, 690.0  # start and end of the motion
    zone0, zone1 = 380.0, 520.0  # the work area (must not be entered)
    t_go, t_end = 0.08, 0.62
    t_cont = 0.70  # GroupContinue in the third row
    rows = [
        ("NO_REACTION", "violation is reported, the robot goes on"),
        ("ABORT", "robot stops, error, the buffer is emptied"),
        ("INTERRUPT", "robot pauses; GroupContinue goes on"),
    ]

    def free(t: float) -> float:
        return xa + (xb - xa) * _profile((t - t_go) / (t_end - t_go), 0.25)

    t_enter = _first([free(k / n) for k in range(n + 1)], lambda x: x >= zone0)
    # braking after the violation: constant deceleration from the speed at the border
    dt = 1.0 / n
    v_enter = (free(t_enter + dt) - free(t_enter)) / dt
    t_brake = 0.05
    x_stop = zone0 + 0.5 * v_enter * t_brake

    def stopped(t: float) -> float:
        if t < t_enter:
            return free(t)
        tb = min(t - t_enter, t_brake)
        return zone0 + v_enter * tb - 0.5 * v_enter / t_brake * tb * tb

    def continued(t: float) -> float:
        if t < t_cont:
            return stopped(t)
        return x_stop + (xb - x_stop) * _profile((t - t_cont) / 0.22, 0.3)

    t_leave_free = _first([free(k / n) for k in range(n + 1)], lambda x: x > zone1)
    t_leave_cont = _first([continued(k / n) for k in range(n + 1)], lambda x: x > zone1)
    motions = [free, stopped, continued]
    violated = [[(t_enter, t_leave_free)], [(t_enter, 0.97)], [(t_enter, t_leave_cont)]]

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Work area with AreaMode = TRUE (the robot must not enter it): the three ReactionMode values</text>',
        f'<text x="20" y="48" font-size="12" fill="{MUTED}">Top view of the same motion three times. Lamp = OutCmd.MonitoringState of MC_MonitorWorkAreaFB</text>',
    ]
    row_h = 118
    for r, ((mode, text), f, viol) in enumerate(zip(rows, motions, violated)):
        y = 66 + r * row_h
        cy = y + 52
        body.append(f'<rect x="20" y="{y}" width="720" height="{row_h - 10}" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(f'<text x="34" y="{y + 20}" font-size="12" font-weight="600" fill="{INK}" font-family="Consolas, Menlo, monospace">ReactionMode = {mode}</text>')
        body.append(f'<text x="34" y="{y + row_h - 20}" font-size="11" fill="{MUTED}">{escape(text)}</text>')
        body.append(
            f'<rect x="{zone0}" y="{y + 18}" width="{zone1 - zone0}" height="68" fill="{WARN}" fill-opacity="0.10" stroke="{WARN}" stroke-dasharray="5 3"/>'
        )
        body.append(f'<text x="{(zone0 + zone1) / 2}" y="{y + 32}" text-anchor="middle" font-size="10" fill="{WARN}">work area</text>')
        body.append(f'<line x1="{xa}" y1="{cy}" x2="{xb}" y2="{cy}" stroke="{MUTED}" stroke-dasharray="4 4"/>')
        body.append(f'<circle cx="{xb}" cy="{cy}" r="4" fill="#ffffff" stroke="{MUTED}"/>')
        pts = [(f(k / n), float(cy)) for k in range(n + 1)]
        body.append(
            f'<g>{_move(pts, dur)}<circle cx="0" cy="0" r="9" fill="{ACCENT}" stroke="{INK}"/>'
            f'<line x1="-5" y1="0" x2="5" y2="0" stroke="#ffffff" stroke-width="2"/><line x1="0" y1="-5" x2="0" y2="5" stroke="#ffffff" stroke-width="2"/></g>'
        )
        body.append(_lamp(712, y + 20, viol, dur, WARN))
        if mode == "ABORT":
            body.append(f'<text x="{x_stop + 16:.0f}" y="{cy + 26}" font-size="11" fill="{WARN}" opacity="0">Error, sequence buffer emptied{_show(t_enter + 0.03, 0.97, dur)}</text>')
        if mode == "INTERRUPT":
            body.append(f'<text x="{x_stop + 16:.0f}" y="{cy + 26}" font-size="11" fill="{WARN}" opacity="0">interrupted{_show(t_enter + 0.03, t_cont, dur)}</text>')
            body.append(f'<text x="{x_stop + 16:.0f}" y="{cy + 26}" font-size="11" fill="{ACCENT2}" opacity="0">MC_GroupContinueFB{_show(t_cont, t_cont + 0.12, dur)}</text>')
    return card(w, h, "".join(body), "Work area reaction")


# ------------------------------------------------------------------ MC_ShiftPositionFB


def add_shift_position() -> str:
    """Top view: one position transformed with the four kinds of TransformMode."""
    w, h = 760, 380
    dur = 16.0
    n = 320
    ox, oy = 60.0, 340.0  # origin of the WCS in the drawing, 1 px = 2 mm

    def mm(p: tuple[float, float]) -> tuple[float, float]:
        return (p[0] - ox) * 2.0, (oy - p[1]) * 2.0

    p = (180.0, 250.0)
    theta = 30.0  # orientation of the tool (screen angle, counter-clockwise, degrees)
    pivot = (310.0, 190.0)

    def rot(q: tuple[float, float], c: tuple[float, float], a: float) -> tuple[float, float]:
        r = math.radians(a)
        dx, dy = q[0] - c[0], -(q[1] - c[1])
        return c[0] + dx * math.cos(r) - dy * math.sin(r), c[1] - (dx * math.sin(r) + dy * math.cos(r))

    line_x = 310.0
    modes = [
        ("SHIFT_BY_VECTOR", [("TransformationParameter_1", "X = 300, Y = -60 (the vector)"), ("TransformationParameter_2", "NOT_USED")],
         "orientation kept", lambda s: ((p[0] + 150 * s, p[1] + 30 * s), theta)),
        ("MIRROR_AT_STRAIGHT_LINE", [("TransformationParameter_1", "frame with origin X = 500"), ("TransformationParameter_2", "Y_AXIS")],
         "orientation mirrored", lambda s: ((p[0] + (2 * line_x - 2 * p[0]) * s, p[1]), theta + (180 - 2 * theta) * s)),
        ("ROTATE_AROUND_STRAIGHT_LINE", [("TransformationParameter_1", "frame with origin X = 500, Y = 300"), ("TransformationParameter_2", "Z_AXIS"), ("RotationAngle", "90")],
         "orientation rotated with it", lambda s: (rot(p, pivot, 90 * s), theta + 90 * s)),
        ("MIRROR_AT_POINT", [("TransformationParameter_1", "X = 500, Y = 280 (the point)"), ("TransformationParameter_2", "NOT_USED")],
         "orientation mirrored", lambda s: ((p[0] + (2 * pivot[0] - 2 * p[0]) * s, p[1] + (2 * (pivot[1] + 10) - 2 * p[1]) * s), theta + 180 * s)),
    ]
    phase = 1.0 / len(modes)

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">ShiftPosition: one position, four kinds of transformation (top view)</text>',
    ]
    # WCS axes and grid
    for gx in range(int(ox), 521, 40):
        body.append(f'<line x1="{gx}" y1="60" x2="{gx}" y2="{oy}" stroke="{LINE}" stroke-width="0.5"/>')
    for gy in range(int(oy), 59, -40):
        body.append(f'<line x1="{ox}" y1="{gy}" x2="520" y2="{gy}" stroke="{LINE}" stroke-width="0.5"/>')
    body.append(f'<line x1="{ox}" y1="{oy}" x2="520" y2="{oy}" stroke="{MUTED}" stroke-width="1.4"/>')
    body.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="60" stroke="{MUTED}" stroke-width="1.4"/>')
    body.append(f'<text x="512" y="{oy - 6}" font-size="11" fill="{MUTED}">X</text>')
    body.append(f'<text x="{ox + 6}" y="70" font-size="11" fill="{MUTED}">Y</text>')
    body.append(f'<text x="{ox + 6}" y="{oy - 6}" font-size="10" fill="{MUTED}">WCS</text>')

    def glyph(c: tuple[float, float], a: float, color: str, fill: str) -> str:
        r = math.radians(a)
        return (
            f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{c[0] + 30 * math.cos(r):.1f}" y2="{c[1] - 30 * math.sin(r):.1f}" stroke="{color}" stroke-width="2.5"/>'
            f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="6" fill="{fill}" stroke="{color}" stroke-width="2"/>'
        )

    body.append(glyph(p, theta, INK, "#ffffff"))
    px_mm = mm(p)
    body.append(f'<text x="{p[0] - 12}" y="{p[1] + 22}" text-anchor="middle" font-size="11" fill="{INK}">Position</text>')

    for i, (name, params, orient, fn) in enumerate(modes):
        t0, t1 = i * phase, (i + 1) * phase
        g = [f'<g opacity="0">{_show(t0, t1, dur)}']
        # reference element of the mode
        if name == "MIRROR_AT_STRAIGHT_LINE":
            g.append(f'<line x1="{line_x}" y1="60" x2="{line_x}" y2="{oy}" stroke="{ACCENT2}" stroke-width="1.6" stroke-dasharray="6 4"/>')
            g.append(f'<text x="{line_x + 6}" y="76" font-size="11" fill="{ACCENT2}">Y axis of the frame</text>')
        elif name == "ROTATE_AROUND_STRAIGHT_LINE":
            g.append(f'<circle cx="{pivot[0]}" cy="{pivot[1]}" r="7" fill="#ffffff" stroke="{ACCENT2}" stroke-width="1.6"/><circle cx="{pivot[0]}" cy="{pivot[1]}" r="2" fill="{ACCENT2}"/>')
            g.append(f'<text x="{pivot[0] + 10}" y="{pivot[1] - 8}" font-size="11" fill="{ACCENT2}">Z axis of the frame</text>')
            arc = [rot(p, pivot, a) for a in range(0, 91, 5)]
            g.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in arc)}" fill="none" stroke="{ACCENT2}" stroke-dasharray="3 3"/>')
        elif name == "MIRROR_AT_POINT":
            c = (pivot[0], pivot[1] + 10)
            g.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="4" fill="{ACCENT2}"/>')
            g.append(f'<text x="{c[0] + 8}" y="{c[1] - 6}" font-size="11" fill="{ACCENT2}">point</text>')
            g.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{2 * c[0] - p[0]}" y2="{2 * c[1] - p[1]}" stroke="{ACCENT2}" stroke-dasharray="3 3"/>')
        else:
            end, _ = fn(1.0)
            g.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{end[0]}" y2="{end[1]}" stroke="{ACCENT2}" stroke-width="1.6" marker-end="url(#add_arrow)"/>')
            g.append(f'<text x="{(p[0] + end[0]) / 2}" y="{(p[1] + end[1]) / 2 + 18}" text-anchor="middle" font-size="11" fill="{ACCENT2}">vector</text>')
        # the moving result: interpolated during the first half of the phase
        xs, ys, x2s, y2s = [], [], [], []
        for k in range(n + 1):
            t = k / n
            s = 0.0 if t < t0 + 0.1 * phase else _profile((t - t0 - 0.1 * phase) / (0.45 * phase), 0.3)
            if t >= t1:
                s = 1.0
            (cx, cy), a = fn(s)
            r = math.radians(a)
            xs.append(cx)
            ys.append(cy)
            x2s.append(cx + 30 * math.cos(r))
            y2s.append(cy - 30 * math.sin(r))

        def anim(attr: str, vals: list[float]) -> str:
            return f'<animate attributeName="{attr}" values="{";".join(f"{v:.1f}" for v in vals)}" dur="{dur}s" repeatCount="indefinite"/>'

        g.append(
            f'<line x1="{xs[0]:.1f}" y1="{ys[0]:.1f}" x2="{x2s[0]:.1f}" y2="{y2s[0]:.1f}" stroke="{ACCENT}" stroke-width="2.5">'
            f'{anim("x1", xs)}{anim("y1", ys)}{anim("x2", x2s)}{anim("y2", y2s)}</line>'
            f'<circle cx="{xs[0]:.1f}" cy="{ys[0]:.1f}" r="6" fill="{ACCENT}" stroke="{ACCENT}">{anim("cx", xs)}{anim("cy", ys)}</circle>'
        )
        (ex, ey), _ = fn(1.0)
        g.append(
            f'<text x="{ex:.1f}" y="{ey + 22:.1f}" text-anchor="middle" font-size="11" fill="{ACCENT}" opacity="0">'
            f"TransformedPosition{_show(t0 + 0.55 * phase, t1, dur)}</text>"
        )
        # text panel
        tx = 540
        g.append(f'<text x="{tx}" y="80" font-size="11" fill="{MUTED}">Mode</text>')
        g.append(f'<text x="{tx}" y="98" font-size="12" font-weight="600" fill="{INK}" font-family="Consolas, Menlo, monospace">{name}</text>')
        for j, (pname, pval) in enumerate(params):
            g.append(f'<text x="{tx}" y="{122 + j * 34}" font-size="11" fill="{MUTED}" font-family="Consolas, Menlo, monospace">{escape(pname)}</text>')
            g.append(f'<text x="{tx + 10}" y="{137 + j * 34}" font-size="11" fill="{ACCENT2}">{escape(pval)}</text>')
        e_mm = mm((ex, ey))
        g.append(f'<text x="{tx}" y="242" font-size="11" fill="{MUTED}">Position (WCS)</text>')
        g.append(f'<text x="{tx}" y="258" font-size="12" fill="{INK}" font-family="Consolas, Menlo, monospace">X {px_mm[0]:.0f}  Y {px_mm[1]:.0f}</text>')
        g.append(f'<text x="{tx}" y="282" font-size="11" fill="{MUTED}">TransformedPosition (WCS)</text>')
        g.append(f'<text x="{tx}" y="298" font-size="12" fill="{ACCENT}" font-family="Consolas, Menlo, monospace">X {e_mm[0]:.0f}  Y {e_mm[1]:.0f}</text>')
        g.append(f'<text x="{tx}" y="322" font-size="12" fill="{INK}">{orient}</text>')
        g.append("</g>")
        body.append("".join(g))
    body.append(f'<text x="540" y="356" font-size="11" fill="{MUTED}">values in mm; the robot does not move</text>')
    defs = (
        '<defs><marker id="add_arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{ACCENT2}"/></marker></defs>'
    )
    return card(w, h, defs + "".join(body), "Shift position")


# ------------------------------------------------------------------ MC_UnitMeasurementFB


def add_unit_measurement() -> str:
    """The TCP moves on a curve from A to B; vector length, segment length and time grow."""
    w, h = 760, 400
    dur = 9.0
    n = 360
    a, c, b = (110.0, 250.0), (310.0, -10.0), (510.0, 250.0)  # quadratic Bezier, 1 px = 1 mm
    pts = []
    for i in range(401):
        u = i / 400
        pts.append(((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]))
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i - 1], pts[i]))
    total = cum[-1]

    def at(dist: float) -> tuple[float, float]:
        for i in range(1, len(cum)):
            if cum[i] >= dist:
                f = (dist - cum[i - 1]) / (cum[i] - cum[i - 1] or 1)
                return pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f
        return pts[-1]

    t_edge1, t_go, t_stop, t_edge2 = 0.08, 0.12, 0.72, 0.76
    frames, seg = [], []
    for k in range(n + 1):
        t = k / n
        s = _profile((t - t_go) / (t_stop - t_go), 0.3)
        frames.append(at(s * total))
        seg.append(s * total)

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">UnitMeasurement: what the three MeasuringMode values measure</text>',
        f'<text x="20" y="48" font-size="12" fill="{MUTED}">First rising edge of NewMeasurement at A starts, the next one at B ends the measurement</text>',
    ]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    body.append(f'<polyline points="{poly}" fill="none" stroke="{LINE}" stroke-width="2"/>')
    body.append(f'<circle cx="{a[0]}" cy="{a[1]}" r="4" fill="#ffffff" stroke="{INK}"/><text x="{a[0] - 10}" y="{a[1] + 4}" text-anchor="end" font-size="12" fill="{INK}">A</text>')
    body.append(f'<circle cx="{b[0]}" cy="{b[1]}" r="4" fill="#ffffff" stroke="{INK}"/><text x="{b[0] + 10}" y="{b[1] + 4}" font-size="12" fill="{INK}">B</text>')
    # travelled path (segment length) and straight line (vector length) to the current TCP
    dash = f"{total:.1f}"
    offs = ";".join(f"{total - d:.1f}" for d in seg)
    body.append(
        f'<polyline points="{poly}" fill="none" stroke="{ACCENT2}" stroke-width="3" stroke-dasharray="{dash} {dash}" stroke-dashoffset="{total:.1f}">'
        f'<animate attributeName="stroke-dashoffset" values="{offs}" dur="{dur}s" repeatCount="indefinite"/></polyline>'
    )
    x2s = ";".join(f"{x:.1f}" for x, _ in frames)
    y2s = ";".join(f"{y:.1f}" for _, y in frames)
    body.append(
        f'<line x1="{a[0]}" y1="{a[1]}" x2="{a[0]}" y2="{a[1]}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4">'
        f'<animate attributeName="x2" values="{x2s}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="y2" values="{y2s}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )
    body.append(f'<g>{_move(frames, dur)}<circle cx="0" cy="0" r="7" fill="{INK}"/><circle cx="0" cy="0" r="2.5" fill="#ffffff"/></g>')
    # values, updated in steps
    tx = 560
    labels = [
        ("VECTOR_LENGTH", "straight distance A to TCP", ACCENT),
        ("SEGMENT_LENGTH", "length of the path travelled", ACCENT2),
        ("TIME_DURATION", "time since the start", INK),
    ]
    for j, (name, text, color) in enumerate(labels):
        y = 90 + j * 70
        body.append(f'<text x="{tx}" y="{y}" font-size="12" font-weight="600" fill="{color}" font-family="Consolas, Menlo, monospace">{name}</text>')
        body.append(f'<text x="{tx}" y="{y + 16}" font-size="11" fill="{MUTED}">{text}</text>')
    steps = 24
    marks = [t_edge1 + (t_stop - t_edge1) * i / steps for i in range(steps + 1)]
    for i, t0 in enumerate(marks):
        t1 = marks[i + 1] if i < steps else 0.97
        k = int(round(t0 * n))
        tcp = frames[k]
        vals = [f"{math.dist(a, tcp):.1f} mm", f"{seg[k]:.1f} mm", f"{(t0 - t_edge1) * dur * 1000:.0f} ms"]
        for j, v in enumerate(vals):
            body.append(f'<text x="{tx}" y="{90 + j * 70 + 36}" font-size="14" fill="{INK}" font-family="Consolas, Menlo, monospace" opacity="0">{v}{_show(t0, t1, dur)}</text>')
    body.append(f'<text x="{tx}" y="{300}" font-size="11" fill="{MUTED}" opacity="0">second edge at B: OutCmd.Result = the value of the chosen mode{_show(t_edge2, 0.97, dur)}</text>')
    # signals
    lx, lw = 190.0, 540.0
    y0 = 318
    body.append(_trace(lx, y0, lw, "NewMeasurement", [(t_edge1, t_edge1 + 0.05), (t_edge2, t_edge2 + 0.05)], ACCENT))
    body.append(_trace(lx, y0 + 22, lw, "TCP moving", [(t_go, t_stop)], MUTED))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 38, dur))
    return card(w, h, "".join(body), "Unit measurement")
