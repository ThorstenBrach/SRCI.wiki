"""Figures of the block pages Calculation, ConveyorTracking, ForceControl and Trigger.

Every public function returns one SVG (used as {{figure NAME}}). Like figures.py: SMIL animations,
computed paths, a light card, labels in English.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "calc_tool_measurement",
    "calc_frame_three_points",
    "calc_conveyor_tracking",
    "calc_force_limit_control",
    "calc_trigger_motion",
    "calc_trigger_limit",
    "calc_react_at_trigger",
    "calc_wait_commands",
]

PURPLE = "#8250df"
PART = "#bf8700"
WHITE = "#ffffff"


# ------------------------------------------------------------------ helpers (copied from figures.py)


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


def _velocity(tau: float, ramp: float = 0.25) -> float:
    if tau <= 0.0 or tau >= 1.0:
        return 0.0
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return vmax * tau / ramp
    if tau < 1.0 - ramp:
        return vmax
    return vmax * (1.0 - tau) / ramp


def _show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _title(text: str) -> str:
    return f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">{escape(text)}</text>'


def _text(x: float, y: float, text: str, size: int = 12, color: str = INK, anchor: str = "start", weight: str = "normal", extra: str = "") -> str:
    w = f' font-weight="{weight}"' if weight != "normal" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}"{w}>{escape(text)}{extra}</text>'


def _cursor(x0: float, y0: float, x1: float, y1: float, dur: float) -> str:
    """Vertical time cursor sweeping from x0 to x1."""
    return (
        f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0:.1f}" y2="{y1:.1f}" stroke="{WARN}" stroke-width="2" opacity="0.8">'
        f'<animate attributeName="x1" values="{x0:.1f};{x1:.1f}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0:.1f};{x1:.1f}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _move(frames: list[tuple[float, float]], dur: float) -> str:
    """animateTransform (translate) through the frames."""
    v = ";".join(f"{x:.1f},{y:.1f}" for x, y in frames)
    return f'<animateTransform attributeName="transform" type="translate" values="{v}" dur="{dur}s" repeatCount="indefinite"/>'


def _lamp(cx: float, cy: float, spans: list[tuple[float, float]], dur: float, color: str = ACCENT2) -> str:
    """Lamp that is on during the spans (fractions of the loop)."""
    vals, times = [WHITE], ["0"]
    for a, b in spans:
        vals += [color, WHITE]
        times += [f"{a:.4f}", f"{b:.4f}"]
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" stroke="{INK}" fill="{WHITE}">'
        f'<animate attributeName="fill" values="{";".join(vals)}" keyTimes="{";".join(times)}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )


def _axes(x0: float, y0: float, w: float, h: float, ylabel: str, tlabel: str = "t") -> str:
    return (
        f'<line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="{MUTED}"/>'
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{MUTED}"/>'
        + _text(x0 - 6, y0 + 10, ylabel, 11, MUTED, "end")
        + _text(x0 + w, y0 + h + 14, tlabel, 11, MUTED, "end")
    )


def _curve(x0: float, y0: float, w: float, h: float, values: list[float], vmax: float, color: str, fill: str = "none") -> str:
    n = len(values) - 1
    pts = " ".join(f"{x0 + w * i / n:.1f},{y0 + h - h * v / vmax:.1f}" for i, v in enumerate(values))
    return f'<polyline points="{pts}" fill="{fill}" stroke="{color}" stroke-width="2"/>'


def _ramp(segments: list[tuple[float, float, float]], n: int = 200) -> list[float]:
    """Piecewise linear values: (t_start, t_end, v_end), each segment starts at the previous end."""
    out = []
    for i in range(n + 1):
        t = i / n
        v, prev_v = 0.0, 0.0
        for t0, t1, v1 in segments:
            if t0 <= t <= t1:
                v = prev_v + (v1 - prev_v) * ((t - t0) / (t1 - t0) if t1 > t0 else 1.0)
                break
            prev_v = v1
            v = v1 if t > t1 else v
        out.append(max(0.0, v))
    return out


def _lane(x0: float, y0: float, w: float, h: float, profile: list[float], color: str, label: str,
          events: list[tuple[float, str]], dur: float) -> str:
    """Velocity over time (values 0..1) with an animated cursor and events below the axis."""
    s = [
        _text(x0, y0 - 8, label, 13, INK, weight="600"),
        _axes(x0, y0, w, h, "v"),
        _curve(x0, y0, w, h, [v * 0.85 for v in profile], 1.0, color, FILL),
    ]
    for k, (at, text) in enumerate(events):
        x = x0 + w * at
        s.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0 + h + 4 + (k % 2) * 13}" stroke="{WARN}" stroke-dasharray="4 3"/>')
        s.append(_text(x + 3, y0 + h + 14 + (k % 2) * 13, text, 11, WARN))
    s.append(_cursor(x0, y0, x0 + w, y0 + h, dur))
    return "".join(s)


def _two_link(base: tuple[float, float], target: tuple[float, float], l1: float, l2: float, elbow_up: bool = True) -> tuple[float, float]:
    """Elbow point of a planar two-link arm (SVG coordinates, y down) reaching ``target``."""
    fx, fy = target[0] - base[0], base[1] - target[1]
    d = min(l1 + l2 - 0.5, max(abs(l1 - l2) + 0.5, math.hypot(fx, fy)))
    c2 = (d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q2 = math.acos(max(-1.0, min(1.0, c2))) * (-1 if elbow_up else 1)
    if fx < 0:
        q2 = -q2
    q1 = math.atan2(fy, fx) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    return base[0] + l1 * math.cos(q1), base[1] - l1 * math.sin(q1)


def _arrow(x1: float, y1: float, x2: float, y2: float, color: str, width: float = 2.5) -> str:
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - 9 * math.cos(a) + 4.5 * math.sin(a), y2 - 9 * math.sin(a) - 4.5 * math.cos(a))
    p2 = (x2 - 9 * math.cos(a) - 4.5 * math.sin(a), y2 - 9 * math.sin(a) + 4.5 * math.cos(a))
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"/>'
        f'<path d="M{x2:.1f},{y2:.1f} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="{color}"/>'
    )


# ------------------------------------------------------------------ Calculation


def calc_tool_measurement() -> str:
    """CalculateTool: four flange poses with the tool tip at the same fixed point give the TCP."""
    w, h = 760, 400
    dur = 12.0
    n = 240
    tip = (200.0, 290.0)
    length = 110.0
    base = (400.0, 330.0)
    l1, l2 = 170.0, 150.0
    poses = [-55.0, -18.0, 20.0, 50.0]  # tool direction, degrees from the vertical
    # timeline: move into pose 1, dwell (teach), move into pose 2, ...
    move_t, dwell_t = 0.9, 0.7
    keys: list[tuple[float, float]] = []  # (time [s], angle)
    t = 0.3
    keys.append((0.0, poses[0]))
    teach_times = []
    for i, a in enumerate(poses):
        if i > 0:
            t += move_t
        keys.append((t, a))
        t += dwell_t
        keys.append((t, a))
        teach_times.append(t - dwell_t * 0.4)
    t_done = t + 0.3
    keys.append((dur * 0.88, poses[-1]))
    keys.append((dur, poses[0]))

    def angle_at(tt: float) -> float:
        for (ta, aa), (tb, ab) in zip(keys, keys[1:]):
            if ta <= tt <= tb:
                if tb == ta or aa == ab:
                    return aa
                return aa + (ab - aa) * _profile((tt - ta) / (tb - ta), 0.3)
        return keys[-1][1]

    def flange(a: float) -> tuple[float, float]:
        r = math.radians(a)
        return tip[0] + length * math.sin(r), tip[1] - length * math.cos(r)

    arm_frames, tool_frames = [], []
    for k in range(n + 1):
        a = angle_at(k / n * dur)
        f = flange(a)
        r = math.radians(a)
        wrist = (f[0] + 40 * math.sin(r), f[1] - 40 * math.cos(r))
        e = _two_link(base, wrist, l1, l2)
        arm_frames.append(f"{base[0]:.1f},{base[1]:.1f} {e[0]:.1f},{e[1]:.1f} {wrist[0]:.1f},{wrist[1]:.1f} {f[0]:.1f},{f[1]:.1f}")
        tool_frames.append(f"{f[0]:.1f},{f[1]:.1f} {tip[0]:.1f},{tip[1]:.1f}")
    body = [
        _title("CalculateTool: the same point in several orientations gives the TCP"),
        # fixed reference spike
        f'<path d="M{tip[0] - 16},{tip[1] + 42} L{tip[0]},{tip[1] + 4} L{tip[0] + 16},{tip[1] + 42} Z" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        f'<rect x="{tip[0] - 40}" y="{tip[1] + 42}" width="80" height="10" fill="{MUTED}"/>',
        _text(tip[0], tip[1] + 70, "fixed reference point", 11, MUTED, "middle"),
        f'<rect x="{base[0] - 24}" y="{base[1]}" width="48" height="14" rx="3" fill="{MUTED}"/>',
        f'<polyline points="{arm_frames[0]}" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity="0.8">'
        f'<animate attributeName="points" values="{";".join(arm_frames)}" dur="{dur}s" repeatCount="indefinite"/></polyline>',
        f'<polyline points="{tool_frames[0]}" fill="none" stroke="{ACCENT}" stroke-width="5" stroke-linecap="round">'
        f'<animate attributeName="points" values="{";".join(tool_frames)}" dur="{dur}s" repeatCount="indefinite"/></polyline>',
        f'<circle cx="{tip[0]}" cy="{tip[1]}" r="4" fill="{WARN}"/>',
    ]
    for i, (a, tt) in enumerate(zip(poses, teach_times)):
        f = flange(a)
        t0 = tt / dur
        body.append(
            f'<g opacity="0"><line x1="{f[0]:.1f}" y1="{f[1]:.1f}" x2="{tip[0]}" y2="{tip[1]}" stroke="{ACCENT2}" stroke-dasharray="4 3"/>'
            f'<circle cx="{f[0]:.1f}" cy="{f[1]:.1f}" r="6" fill="{WHITE}" stroke="{ACCENT2}" stroke-width="2.5"/>'
            f'{_text(f[0] + (-12 if a < 0 else 12), f[1] - 10, f"P{i}", 12, ACCENT2, "end" if a < 0 else "start", "600")}'
            f'{_show(t0, 0.97, dur)}</g>'
        )
    # explanation on the right
    tx = 490
    lines = [
        (0.0, "Move the tool tip to a fixed point and"),
        (0.0, "teach the flange pose – each time with"),
        (0.0, "another orientation (PositionsArray[0..3])."),
    ]
    for i, (_, text) in enumerate(lines):
        body.append(_text(tx, 70 + i * 18, text, 12))
    for i, tt in enumerate(teach_times):
        body.append(_text(tx, 140 + i * 18, f"PositionsArray[{i}] := flange pose P{i}", 12, ACCENT2, extra=_show(tt / dur, 0.97, dur), weight="600").replace("<text ", '<text opacity="0" ', 1))
    td = t_done / dur
    res = [
        "CalculateTool, Mode = FOUR_POINT_METHOD:",
        "the point that stays still in all poses = TCP",
        "OutCmd.ToolData: X, Y, Z of the TCP [mm]",
        "OutCmd.TCPMeanError / TCPMaxError [mm]",
    ]
    for i, text in enumerate(res):
        body.append(_text(tx, 228 + i * 18, text, 12, INK if i else WARN, weight="600" if i == 0 else "normal", extra=_show(td, 0.97, dur)).replace("<text ", '<text opacity="0" ', 1))
    body.append(_text(20, h - 16, "The robot only knows the flange poses. Store the result with WriteToolData.", 11, MUTED))
    return card(w, h, "".join(body), "Tool measurement")


def calc_frame_three_points() -> str:
    """CalculateFrame, three-point method: origin, a point on +X and a point in the XY plane."""
    w, h = 760, 400
    dur = 10.0
    ang = math.radians(-12.0)  # rotation of the table (SVG, y down)
    ox, oy = 270.0, 300.0  # origin of the new frame

    def tp(x: float, y: float) -> tuple[float, float]:
        """Table coordinates (x right, y up) to SVG."""
        return ox + x * math.cos(ang) + y * math.sin(ang), oy + x * math.sin(ang) - y * math.cos(ang)

    corners = [tp(-50, -40), tp(330, -40), tp(330, 160), tp(-50, 160)]
    px, pxy = (220.0, 0.0), (110.0, 120.0)
    p_o, p_x, p_xy = tp(0, 0), tp(*px), tp(*pxy)
    x_end, y_end = tp(300, 0), tp(0, 145)
    foot = tp(pxy[0], 0)
    t_pts = [0.08, 0.22, 0.36]
    t_x, t_y, t_res = 0.50, 0.62, 0.74
    body = [
        _title("CalculateFrame, THREE_POINT_METHOD: a user frame from three taught points"),
        f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in corners)}" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        _text(corners[0][0] + 8, corners[0][1] - 8, "table (top view)", 11, MUTED),
        # world frame at the robot base
        f'<circle cx="80" cy="310" r="20" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        _arrow(80, 310, 140, 310, WARN, 2),
        _arrow(80, 310, 80, 250, ACCENT2, 2),
        _text(40, 348, "robot base: world (frame 0)", 11, MUTED),
    ]
    for (p, label, note), t0 in zip(
        ((p_o, "Origin", "the new origin"), (p_x, "Position_X", "a point on the +X axis"), (p_xy, "Position_XY", "any point in the XY plane, +Y side")), t_pts
    ):
        body.append(
            f'<g opacity="0"><circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="7" fill="{ACCENT}"/>'
            f'{_text(p[0] + 10, p[1] - 10, label, 12, ACCENT, weight="600")}'
            f'{_text(p[0] + 10, p[1] + 18, note, 11, MUTED)}{_show(t0, 0.97, dur)}</g>'
        )
    # X axis grows from the origin through Position_X
    for (end, color, t0, label) in ((x_end, WARN, t_x, "X"), (y_end, ACCENT2, t_y, "Y")):
        body.append(
            f'<g opacity="0"><line x1="{p_o[0]:.1f}" y1="{p_o[1]:.1f}" x2="{p_o[0]:.1f}" y2="{p_o[1]:.1f}" stroke="{color}" stroke-width="4">'
            f'<animate attributeName="x2" values="{p_o[0]:.1f};{p_o[0]:.1f};{end[0]:.1f};{end[0]:.1f}" keyTimes="0;{t0:.4f};{t0 + 0.08:.4f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{p_o[1]:.1f};{p_o[1]:.1f};{end[1]:.1f};{end[1]:.1f}" keyTimes="0;{t0:.4f};{t0 + 0.08:.4f};1" dur="{dur}s" repeatCount="indefinite"/></line>'
            f'{_text(end[0] + 6, end[1] + 4, label, 14, color, weight="600")}{_show(t0, 0.97, dur)}</g>'
        )
    # right angle: Y is perpendicular to X, on the side of Position_XY
    body.append(
        f'<g opacity="0"><line x1="{p_xy[0]:.1f}" y1="{p_xy[1]:.1f}" x2="{foot[0]:.1f}" y2="{foot[1]:.1f}" stroke="{MUTED}" stroke-dasharray="4 3"/>{_show(t_y, 0.97, dur)}</g>'
    )
    steps = [
        (t_pts[0], t_x, "Teach the three points (in frame FrameNo) and send them."),
        (t_x, t_y, "Origin → Position_X gives the direction of +X."),
        (t_y, t_res, "+Y is at right angles to X, on the side of Position_XY; Z = X × Y."),
        (t_res, 0.97, "Result: OutCmd.Position (origin + rotation) relative to ReferenceFrame → WriteFrameData."),
    ]
    for t0, t1, text in steps:
        body.append(_text(20, h - 16, text, 12, INK, weight="600", extra=_show(t0, t1, dur)).replace("<text ", '<text opacity="0" ', 1))
    return card(w, h, "".join(body), "Frame from three points")


# ------------------------------------------------------------------ Conveyor tracking


def calc_conveyor_tracking() -> str:
    """Top view: a part on the belt is detected, the robot synchronizes, picks it while moving and places it."""
    w, h = 760, 440
    dur = 14.0
    n = 280
    speed = 60.0  # px/s of the belt
    belt_y0, belt_y1 = 150.0, 230.0
    part_y = 190.0
    x_part0 = 40.0
    origin_x = 60.0
    sensor_x = 150.0
    z_start, z_in, z_out, z_end = 250.0, 330.0, 560.0, 640.0
    wait = (290.0, 105.0)
    place = (660.0, 92.0)
    t_sensor = (sensor_x - x_part0) / speed
    t_in = (z_start - x_part0) / speed
    t_sync = t_in + 1.5
    t_down, t_grip, t_up = t_sync + 0.8, t_sync + 1.3, t_sync + 1.8
    t_leave = t_sync + 3.0
    t_place = t_leave + 2.0
    t_release = t_place + 0.6
    t_back = t_release + 1.6

    def part_on_belt(t: float) -> tuple[float, float]:
        return x_part0 + speed * t, part_y

    def lerp(a: tuple[float, float], b: tuple[float, float], s: float) -> tuple[float, float]:
        return a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s

    tcp, part, radius = [], [], []
    for k in range(n + 1):
        t = k / n * dur
        if t < t_in:
            p = wait
        elif t < t_sync:
            p = lerp(wait, part_on_belt(t), _profile((t - t_in) / (t_sync - t_in), 0.4))
        elif t < t_leave:
            p = part_on_belt(t)
        elif t < t_place:
            p = lerp(part_on_belt(t_leave), place, _profile((t - t_leave) / (t_place - t_leave), 0.3))
        elif t < t_release:
            p = place
        elif t < t_back:
            p = lerp(place, wait, _profile((t - t_release) / (t_back - t_release), 0.3))
        else:
            p = wait
        tcp.append(p)
        if t < t_grip:
            part.append(part_on_belt(t))
        elif t < t_release:
            part.append(p)
        else:
            part.append(place)
        # height of the TCP shown as the size of the gripper ring: small = down at the part
        if t_sync <= t < t_up:
            z = 1.0 - (_profile((t - t_sync) / (t_down - t_sync), 0.3) if t < t_down else 1.0 if t < t_grip else 1.0 - _profile((t - t_grip) / (t_up - t_grip), 0.3))
        elif t_place - 0.01 <= t < t_release:
            z = 0.4
        else:
            z = 1.0
        radius.append(10.0 + 8.0 * z)

    body = [
        _title("Conveyor tracking: detect, synchronize, pick while the belt moves"),
        f'<rect x="30" y="{belt_y0}" width="700" height="{belt_y1 - belt_y0}" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
    ]
    # moving belt marks
    for i in range(0, 720, 40):
        body.append(
            f'<line x1="{30 + i}" y1="{belt_y0}" x2="{30 + i}" y2="{belt_y1}" stroke="{LINE}" stroke-width="2">'
            f'<animate attributeName="x1" values="{30 + i};{70 + i}" dur="{40 / speed:.3f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{30 + i};{70 + i}" dur="{40 / speed:.3f}s" repeatCount="indefinite"/></line>'
        )
    body += [
        f'<rect x="20" y="{belt_y0 - 2}" width="10" height="{belt_y1 - belt_y0 + 4}" fill="{WHITE}"/>',
        f'<rect x="730" y="{belt_y0 - 2}" width="10" height="{belt_y1 - belt_y0 + 4}" fill="{WHITE}"/>',
        _arrow(origin_x, belt_y1 - 12, origin_x + 50, belt_y1 - 12, WARN, 2),
        _text(origin_x - 4, belt_y1 + 16, "ConveyorOrigin", 11, WARN),
        # part sensor
        f'<line x1="{sensor_x}" y1="{belt_y0 - 14}" x2="{sensor_x}" y2="{belt_y1 + 6}" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="3 3"/>',
        f'<rect x="{sensor_x - 6}" y="{belt_y0 - 26}" width="12" height="12" fill="{PURPLE}"/>',
        _text(sensor_x + 10, belt_y0 - 16, "part sensor", 11, PURPLE),
    ]
    # zones
    zy = belt_y1 + 30
    for x0, x1, label, color in ((z_start, z_in, "sync-in zone", ACCENT), (z_in, z_out, "robot follows the part", ACCENT2), (z_out, z_end, "sync-out zone", WARN)):
        body.append(f'<rect x="{x0}" y="{belt_y0}" width="{x1 - x0}" height="{belt_y1 - belt_y0}" fill="{color}" opacity="0.07"/>')
        body.append(f'<line x1="{x0}" y1="{zy}" x2="{x1}" y2="{zy}" stroke="{color}" stroke-width="4"/>')
        body.append(_text((x0 + x1) / 2, zy + 16, label, 11, color, "middle"))
    for x in (z_start, z_in, z_out, z_end):
        body.append(f'<line x1="{x}" y1="{belt_y0}" x2="{x}" y2="{zy + 4}" stroke="{MUTED}" stroke-dasharray="2 3"/>')
    dims = [(z_start, "StartDistance", 0), (z_end, "EndDistance", 1)]
    for x, label, row in dims:
        y = zy + 34 + row * 16
        body.append(_arrow(origin_x, y, x, y, MUTED, 1.2))
        body.append(_text(x + 4, y + 4, label, 11, MUTED))
    body.append(_text(z_start + 2, belt_y0 - 6, "SyncInLength", 10, ACCENT))
    body.append(_text(z_out + 2, belt_y0 - 6, "SyncOutLength", 10, WARN))
    # place box
    body.append(f'<rect x="{place[0] - 34}" y="{place[1] - 22}" width="68" height="44" rx="4" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>')
    body.append(_text(place[0] - 42, place[1] + 4, "place", 11, MUTED, "end"))
    body.append(f'<circle cx="{wait[0]}" cy="{wait[1]}" r="3" fill="{MUTED}"/>')
    body.append(_text(wait[0] + 8, wait[1] - 22, "wait position", 11, MUTED))
    # part with the tracking frame
    ts = t_sensor / dur
    body.append(
        f'<g><g>{_move(part, dur)}<rect x="-16" y="-13" width="32" height="26" rx="3" fill="{PART}" stroke="{INK}"/>'
        f'<g opacity="0"><line x1="0" y1="0" x2="26" y2="0" stroke="{WARN}" stroke-width="2.5"/>'
        f'<line x1="0" y1="0" x2="0" y2="-26" stroke="{ACCENT2}" stroke-width="2.5"/>{_show(ts, t_release / dur, dur)}</g></g></g>'
    )
    # TCP / gripper ring (radius = height)
    rv = ";".join(f"{r:.1f}" for r in radius)
    body.append(
        f'<g>{_move(tcp, dur)}<circle cx="0" cy="0" r="18" fill="none" stroke="{INK}" stroke-width="4" opacity="0.85">'
        f'<animate attributeName="r" values="{rv}" dur="{dur}s" repeatCount="indefinite"/></circle>'
        f'<line x1="-5" y1="0" x2="5" y2="0" stroke="{INK}" stroke-width="2"/><line x1="0" y1="-5" x2="0" y2="5" stroke="{INK}" stroke-width="2"/></g>'
    )
    body.append(_text(40, 100, "ring smaller = TCP lower", 10, MUTED))
    # status
    sy = 382
    phases = [
        (0.0, t_sensor, "ActivateConveyorTracking enabled: the robot follows the belt travel", "ConveyorTrackingEnabled"),
        (t_sensor, t_in, "sensor: RedefineTrackingPos puts frame 5 on the part; SyncToConveyor waits", "WaitingForSynchronization"),
        (t_in, t_sync, "the part enters the sync-in zone: the robot catches up", "Synchronizing"),
        (t_sync, t_leave, "InSync: motions in frame 5 are relative to the part – down, grip, up", "Synchronous"),
        (t_leave, t_place, "a motion in another frame takes the part away from the belt", "Desynchronizing"),
        (t_place, dur, "place the part and wait for the next one", "ConveyorTrackingEnabled"),
    ]
    body.append(_text(20, sy, "what happens", 11, MUTED))
    body.append(_text(560, sy, "OutCmd.TrackingStatus", 11, MUTED))
    for t0, t1, text, flag in phases:
        a, b = t0 / dur, t1 / dur
        body.append(_text(20, sy + 22, text, 12, INK, weight="600", extra=_show(a, b, dur)).replace("<text ", '<text opacity="0" ', 1))
        body.append(_text(560, sy + 22, flag, 12, ACCENT2, weight="600", extra=_show(a, b, dur)).replace("<text ", '<text opacity="0" ', 1))
    body.append(_text(20, sy + 44, "The ring shows the TCP; frame 5 (red/green) moves with the part from the sensor on.", 11, MUTED))
    return card(w, h, "".join(body), "Conveyor tracking")


# ------------------------------------------------------------------ Force control


def calc_force_limit_control() -> str:
    """Side views with the force over time: ForceLimit caps the force, ForceControl holds a force."""
    w, h = 760, 450
    dur = 10.0
    n = 200
    surf = 190.0
    tool_len = 46.0

    # left: ForceLimit – the motion goes to a target below the surface, contact at t_c
    lx = 190.0
    y_start, y_target = 80.0, surf + 24.0 - tool_len
    t_c = 0.32
    lim = 0.8
    left_y, left_f = [], []
    for k in range(n + 1):
        t = k / n
        s = _profile(min(1.0, t / 0.55), 0.2)
        y = y_start + (y_target - y_start) * s
        y_tip = min(y + tool_len, surf)
        f = 0.0
        if y + tool_len >= surf and t >= t_c - 0.02:
            f = min(lim, (t - t_c) * 9.0) if t < 0.9 else max(0.0, lim - (t - 0.9) * 12)
        if t >= 0.9:  # program ends the motion (e.g. GroupStop) and moves up again
            y_tip = surf - 60 * _profile((t - 0.9) / 0.1)
        left_y.append(y_tip - tool_len)
        left_f.append(max(0.0, f))

    # right: ForceControl – approach, press with the target force and move along the surface
    rx0, rx1 = 470.0, 690.0
    target = 0.6
    right_p, right_f = [], []
    for k in range(n + 1):
        t = k / n
        if t < 0.2:
            p = (rx0, y_start + (surf - tool_len - y_start) * _profile(t / 0.2, 0.3))
            f = 0.0
        elif t < 0.3:
            p = (rx0, surf - tool_len)
            f = target * _profile((t - 0.2) / 0.1, 0.5) * 1.08
        elif t < 0.85:
            p = (rx0 + (rx1 - rx0) * _profile((t - 0.3) / 0.55, 0.15), surf - tool_len)
            f = target + 0.035 * math.sin((t - 0.3) * 60) * math.exp(-(t - 0.3) * 4) + 0.012 * math.sin(t * 90)
        else:
            p = (rx1, surf - tool_len - 60 * _profile((t - 0.85) / 0.15))
            f = max(0.0, target * (1 - (t - 0.85) / 0.03)) if t < 0.88 else 0.0
        right_p.append(p)
        right_f.append(max(0.0, f))

    def tool(frames: list[tuple[float, float]]) -> str:
        return (
            f'<g>{_move(frames, dur)}<rect x="-14" y="-20" width="28" height="20" rx="3" fill="{INK}" opacity="0.85"/>'
            f'<rect x="-4" y="0" width="8" height="{tool_len - 4}" fill="{ACCENT}"/>'
            f'<circle cx="0" cy="{tool_len - 4}" r="5" fill="{ACCENT}"/></g>'
        )

    body = [
        _title("ForceLimit caps the force – ForceControl holds a force"),
        _text(30, 56, "ForceLimit: the motion meets an obstacle", 13, INK, weight="600"),
        _text(410, 56, "ForceControl: press with the target force and move along", 13, INK, weight="600"),
        f'<rect x="80" y="{surf}" width="220" height="30" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        _text(190, surf + 46, "obstacle / part", 11, MUTED, "middle"),
        f'<circle cx="{lx}" cy="{y_target + tool_len - 4}" r="5" fill="none" stroke="{WARN}" stroke-width="2"/>',
        _text(lx + 10, y_target + tool_len, "programmed target", 10, WARN),
        tool([(lx, y) for y in left_y]),
        f'<rect x="420" y="{surf}" width="320" height="30" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        _text(580, surf + 46, "surface", 11, MUTED, "middle"),
        tool(right_p),
    ]
    # force graphs
    gy, gh, gw = 300, 90, 280
    for x0, values, line_v, label, color, note in (
        (60, left_f, lim, "ForceLimit[2]", WARN, "the force does not rise above the limit"),
        (440, right_f, target, "TargetValue[2]", ACCENT2, "held at the target (TargetWindow)"),
    ):
        body.append(_axes(x0, gy, gw, gh, "F"))
        ly = gy + gh - gh * line_v
        if color == ACCENT2:
            body.append(f'<rect x="{x0}" y="{ly - 6:.1f}" width="{gw}" height="12" fill="{ACCENT2}" opacity="0.12"/>')
        body.append(f'<line x1="{x0}" y1="{ly:.1f}" x2="{x0 + gw}" y2="{ly:.1f}" stroke="{color}" stroke-dasharray="5 4"/>')
        body.append(_text(x0 + gw - 4, ly - 6, label, 11, color, "end"))
        body.append(_curve(x0, gy, gw, gh, values, 1.0, ACCENT, FILL))
        body.append(_cursor(x0, gy, x0 + gw, gy + gh, dur))
        body.append(_text(x0 + 20, gy + gh + 16, note, 11, MUTED))
    # status texts
    body.append(_text(60, 290, "SpecifiedForceLimitReached", 11, WARN, weight="600", extra=_show(t_c + 0.08, 0.9, dur)).replace("<text ", '<text opacity="0" ', 1))
    body.append(_text(440, 290, "SpecifiedForceTorqueReached", 11, ACCENT2, weight="600", extra=_show(0.3, 0.85, dur)).replace("<text ", '<text opacity="0" ', 1))
    body.append(_text(20, h - 12, "Both are Enable blocks: they act on the motions of the robot while they are enabled. Values: OutCmd.ForceStatus.", 11, MUTED))
    return card(w, h, "".join(body), "Force limit and force control")


# ------------------------------------------------------------------ Triggers


def calc_trigger_motion() -> str:
    """SetTriggerMotion: start at 30 % from the start, stop a distance before the target (glue bead)."""
    w, h = 760, 420
    dur = 10.0
    n = 200
    x0, x1, y = 80.0, 680.0, 120.0
    t0m, t1m = 0.08, 0.80
    start_frac = 0.30
    stop_dist = 90.0  # px before the target
    xs, vs = [], []
    for k in range(n + 1):
        t = k / n
        tau = (t - t0m) / (t1m - t0m)
        xs.append(x0 + (x1 - x0) * _profile(tau))
        vs.append(_velocity(tau))
    x_on = x0 + (x1 - x0) * start_frac
    x_off = x1 - stop_dist
    t_on = next(k for k, x in enumerate(xs) if x >= x_on) / n
    t_off = next(k for k, x in enumerate(xs) if x >= x_off) / n
    bead = []
    for x in xs:
        bead.append(f"{max(0.0, min(x, x_off) - x_on):.1f}" if x >= x_on else "0")
    body = [
        _title("SetTriggerMotion: switch on and off at points of the motion"),
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ACCENT}" stroke-width="3"/>',
        f'<circle cx="{x0}" cy="{y}" r="5" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>',
        f'<circle cx="{x1}" cy="{y}" r="5" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>',
        _text(x0, y - 16, "start", 12, INK, "middle"),
        _text(x1, y - 16, "target", 12, INK, "middle"),
        # glue bead between the trigger points
        f'<rect x="{x_on:.1f}" y="{y + 8}" width="0" height="8" rx="3" fill="{PART}">'
        f'<animate attributeName="width" values="{";".join(bead)}" dur="{dur}s" repeatCount="indefinite"/></rect>',
        # trigger marks
        f'<line x1="{x_on:.1f}" y1="{y - 26}" x2="{x_on:.1f}" y2="{y + 24}" stroke="{ACCENT2}" stroke-width="2"/>',
        f'<line x1="{x_off:.1f}" y1="{y - 26}" x2="{x_off:.1f}" y2="{y + 24}" stroke="{WARN}" stroke-width="2"/>',
        _text(x_on, y - 32, "TriggerMode_1: 30 % from the start", 11, ACCENT2, "middle"),
        _text(x_off, y - 32, "TriggerMode_2: 20 mm before the target", 11, WARN, "middle"),
        # dimension lines
        _arrow(x0, y + 40, x_on, y + 40, ACCENT2, 1.2),
        _text((x0 + x_on) / 2, y + 56, "START_POSITION_DISTANCE_PERCENT", 10, ACCENT2, "middle"),
        _arrow(x1, y + 40, x_off, y + 40, WARN, 1.2),
        _text((x_off + x1) / 2, y + 56, "TARGET_POSITION_DISTANCE_ABSOLUTE", 10, WARN, "middle"),
        f'<circle r="10" cy="{y}" fill="{INK}" opacity="0.85"><animate attributeName="cx" values="{";".join(f"{x:.1f}" for x in xs)}" dur="{dur}s" repeatCount="indefinite"/></circle>',
    ]
    # velocity with markers
    gx, gy, gw, gh = 80, 220, 600, 70
    body += [
        _axes(gx, gy, gw, gh, "v"),
        _curve(gx, gy, gw, gh, [v * 0.8 for v in vs], 1.0 / 0.75, INK, FILL),
        f'<line x1="{gx + gw * t_on:.1f}" y1="{gy}" x2="{gx + gw * t_on:.1f}" y2="{gy + gh}" stroke="{ACCENT2}" stroke-dasharray="4 3"/>',
        f'<line x1="{gx + gw * t_off:.1f}" y1="{gy}" x2="{gx + gw * t_off:.1f}" y2="{gy + gh}" stroke="{WARN}" stroke-dasharray="4 3"/>',
        _cursor(gx, gy, gx + gw, gy + gh, dur),
        _text(gx + 8, gy + 12, "velocity of the motion", 11, MUTED),
    ]
    # chain and lamp
    ly = 330
    body += [
        _text(20, ly, "Motion EmitterID[0] = 3  →  SetTriggerMotion ListenerID = 3, EmitterID[0] = 8  →  action ListenerID = 8 (glue valve)", 12, INK),
        _text(20, ly + 26, "glue valve", 12, MUTED),
        _lamp(110, ly + 22, [(t_on, t_off)], dur),
        _text(130, ly + 26, "on between the two conditions", 12, INK),
        _text(20, ly + 56, "Other conditions: TCP velocity [%] or [mm/s], time [ms] – each counted from the start (START_…) or before the target (TARGET_…).", 11, MUTED),
    ]
    return card(w, h, "".join(body), "Motion trigger")


def calc_trigger_limit() -> str:
    """SetTriggerLimit: a monitored value crosses Data_1 (fire) and falls below Data_2 (reset)."""
    w, h = 760, 360
    dur = 10.0
    n = 300
    d1, d2 = 0.75, 0.45
    vals = []
    for k in range(n + 1):
        t = k / n
        v = 0.22 + 0.62 * math.exp(-((t - 0.25) / 0.07) ** 2) + 0.38 * math.exp(-((t - 0.52) / 0.05) ** 2) + 0.64 * math.exp(-((t - 0.78) / 0.06) ** 2)
        vals.append(v + 0.015 * math.sin(t * 140))
    spans, on, start = [], False, 0.0
    for k, v in enumerate(vals):
        t = k / n
        if not on and v >= d1:
            on, start = True, t
        elif on and v < d2:
            on = False
            spans.append((start, t))
    if on:
        spans.append((start, 1.0))
    gx, gy, gw, gh = 90, 60, 600, 160
    body = [
        _title("SetTriggerLimit: fire above Data_1, reset below Data_2"),
        _axes(gx, gy, gw, gh, "value"),
        f'<line x1="{gx}" y1="{gy + gh - gh * d1:.1f}" x2="{gx + gw}" y2="{gy + gh - gh * d1:.1f}" stroke="{WARN}" stroke-dasharray="6 4"/>',
        _text(gx + gw + 4, gy + gh - gh * d1 + 4, "Data_1", 12, WARN, weight="600"),
        f'<line x1="{gx}" y1="{gy + gh - gh * d2:.1f}" x2="{gx + gw}" y2="{gy + gh - gh * d2:.1f}" stroke="{ACCENT2}" stroke-dasharray="6 4"/>',
        _text(gx + gw + 4, gy + gh - gh * d2 + 4, "Data_2", 12, ACCENT2, weight="600"),
        _curve(gx, gy, gw, gh, vals, 1.0, ACCENT),
        _text(gx + 50, gy - 6, "e.g. current of joint 2 (Data_1[1] / Data_2[1])", 11, MUTED),
    ]
    for k, (a, b) in enumerate(spans):
        xa, xb = gx + gw * a, gx + gw * b
        body.append(f'<line x1="{xa:.1f}" y1="{gy}" x2="{xa:.1f}" y2="{gy + gh + 50}" stroke="{WARN}" stroke-dasharray="3 3"/>')
        body.append(f'<line x1="{xb:.1f}" y1="{gy}" x2="{xb:.1f}" y2="{gy + gh + 50}" stroke="{ACCENT2}" stroke-dasharray="3 3"/>')
    # small bump between the limits: no new trigger
    bump_x = gx + gw * 0.52
    body.append(_text(bump_x, gy + gh - gh * 0.62 - 8, "below Data_1: nothing", 10, MUTED, "middle"))
    # action lane
    ay = gy + gh + 26
    body.append(_text(20, ay + 14, "action", 12, INK))
    pts = [f"{gx},{ay + 18}"]
    for a, b in spans:
        xa, xb = gx + gw * a, gx + gw * b
        pts += [f"{xa:.1f},{ay + 18}", f"{xa:.1f},{ay}", f"{xb:.1f},{ay}", f"{xb:.1f},{ay + 18}"]
    pts.append(f"{gx + gw},{ay + 18}")
    body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>')
    body.append(_cursor(gx, gy, gx + gw, ay + 22, dur))
    body.append(_lamp(gx + gw + 30, ay + 9, spans, dur))
    ty = ay + 62
    body += [
        _text(20, ty, "Above Data_1 the trigger fires its EmitterID: the action starts. Below Data_2 the action is stopped again.", 12),
        _text(20, ty + 20, "With TRIGGER_MULTIPLE this repeats; with TRIGGER_ONCE the block is Done after the first time.", 12),
        _text(20, ty + 40, "Entries with 999999 are not watched.", 12, MUTED),
    ]
    return card(w, h, "".join(body), "Limit trigger")


def calc_react_at_trigger() -> str:
    """ReactAtTrigger: what the robot does when the trigger fires, for three reaction modes."""
    w, h = 760, 470
    dur = 8.0
    interrupt = _ramp([(0.0, 0.08, 1.0), (0.08, 0.30, 1.0), (0.30, 0.36, 0.0), (0.36, 0.58, 0.0), (0.58, 0.66, 1.0), (0.66, 0.82, 1.0), (0.82, 0.90, 0.0), (0.90, 1.0, 0.0)])
    stop = _ramp([(0.0, 0.08, 1.0), (0.08, 0.30, 1.0), (0.30, 0.36, 0.0), (0.36, 1.0, 0.0)])
    next_motion = _ramp([(0.0, 0.08, 1.0), (0.08, 0.30, 1.0), (0.30, 0.36, 0.0), (0.36, 0.40, 0.0), (0.40, 0.48, 0.7), (0.48, 0.70, 0.7), (0.70, 0.78, 0.0), (0.78, 1.0, 0.0)])
    body = [
        _lane(60, 40, 660, 80, interrupt, ACCENT, "INTERRUPT: pause on the path, GroupContinue completes the motion",
              [(0.30, "trigger fires"), (0.58, "GroupContinue")], dur),
        _lane(60, 185, 660, 80, stop, WARN, "GROUP_STOP: stop, the motion and the buffered motions are discarded",
              [(0.30, "trigger fires"), (0.36, "CommandAborted")], dur),
        _lane(60, 330, 660, 80, next_motion, PURPLE, "STOP_ACTUAL_MOTION_COMMAND: the running motion ends, the next one starts",
              [(0.30, "trigger fires"), (0.40, "next motion from the buffer")], dur),
    ]
    return card(w, h, "".join(body), "Reactions at a trigger")


def calc_wait_commands() -> str:
    """WaitTime and WaitForTrigger between two buffered motions."""
    w, h = 760, 420
    dur = 10.0
    wait_time = _ramp([(0.0, 0.06, 1.0), (0.06, 0.24, 1.0), (0.24, 0.30, 0.0), (0.30, 0.55, 0.0), (0.55, 0.61, 1.0), (0.61, 0.82, 1.0), (0.82, 0.88, 0.0), (0.88, 1.0, 0.0)])
    wait_trig = _ramp([(0.0, 0.06, 1.0), (0.06, 0.24, 1.0), (0.24, 0.30, 0.0), (0.30, 0.66, 0.0), (0.66, 0.72, 1.0), (0.72, 0.90, 1.0), (0.90, 0.96, 0.0), (0.96, 1.0, 0.0)])
    x0, lw = 60, 660
    body = [
        _lane(x0, 40, lw, 80, wait_time, ACCENT, "Move 1 → WaitTime (WaitTime = 500 ms) → Move 2",
              [(0.30, "Active, ElapsedTime counts"), (0.55, "time over: Done, Move 2 starts")], dur),
        _lane(x0, 190, lw, 80, wait_trig, ACCENT2, "Move 1 → WaitForTrigger (ListenerID = 7) → Move 2",
              [(0.30, "Active: the robot waits"), (0.66, "trigger 7 fires: Done, Move 2 starts")], dur),
    ]
    # input that fires the trigger
    iy = 330
    xa = x0 + lw * 0.66
    body += [
        _text(20, iy - 8, "input 3 (watched by SetTriggerRegister, EmitterID = 7)", 12, INK),
        f'<polyline points="{x0},{iy + 18} {xa:.1f},{iy + 18} {xa:.1f},{iy} {x0 + lw * 0.92:.1f},{iy} {x0 + lw * 0.92:.1f},{iy + 18} {x0 + lw},{iy + 18}" fill="none" stroke="{PURPLE}" stroke-width="2"/>',
        f'<line x1="{xa:.1f}" y1="{iy - 2}" x2="{xa:.1f}" y2="{iy + 22}" stroke="{WARN}" stroke-dasharray="3 3"/>',
        _cursor(x0, iy - 2, x0 + lw, iy + 22, dur),
        _text(20, iy + 54, "The pause runs in the robot controller: the PLC sends all three commands at once, the robot keeps the order.", 11, MUTED),
    ]
    return card(w, h, "".join(body), "Wait commands")
