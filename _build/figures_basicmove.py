"""Figures of the block pages BasicMove, Spline, SuperImposing and SearchHardstop ({{figure bm_...}}).

Same style as ``figures.py``: SVG with SMIL animations on a light card, 760 px wide, computed
motions (trapezoidal velocity profiles, a planar two-link arm, interpolated splines).
The small helpers are copied from ``figures.py`` (it imports this module, so no import back).
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "bm_speed_override",
    "bm_jog_modes",
    "bm_jog_incremental",
    "bm_return_modes",
    "bm_spline",
    "bm_dynamic_spline",
    "bm_superimposed",
    "bm_search_hard_stop",
]

WHITE = "#ffffff"
Point = tuple[float, float]


# ------------------------------------------------------------------ helpers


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


def _move(t: float, t0: float, t1: float, ramp: float = 0.3) -> float:
    """0 before t0, trapezoidal 0..1 between t0 and t1, 1 after t1."""
    if t <= t0:
        return 0.0
    if t >= t1:
        return 1.0
    return _profile((t - t0) / (t1 - t0), ramp)


def _smooth(t: float, t0: float, t1: float) -> float:
    if t <= t0:
        return 0.0
    if t >= t1:
        return 1.0
    u = (t - t0) / (t1 - t0)
    return u * u * (3 - 2 * u)


def _discrete_show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _text(x: float, y: float, s: str, size: int = 12, color: str = INK, weight: str = "", anchor: str = "", extra: str = "") -> str:
    w = f' font-weight="{weight}"' if weight else ""
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}"{w}{a}{extra}>{escape(s)}</text>'


def _timed_text(x: float, y: float, s: str, t0: float, t1: float, dur: float, size: int = 13, color: str = INK, weight: str = "600") -> str:
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}"{w} opacity="0">{escape(s)}{_discrete_show(t0, t1, dur)}</text>'


def _dot(frames: list[Point], dur: float, r: float = 10, color: str = INK, opacity: float = 0.85, hollow: bool = False) -> str:
    xs = ";".join(f"{x:.1f}" for x, _ in frames)
    ys = ";".join(f"{y:.1f}" for _, y in frames)
    paint = f'fill="{WHITE}" stroke="{color}" stroke-width="2"' if hollow else f'fill="{color}"'
    return (
        f'<circle cx="{frames[0][0]:.1f}" cy="{frames[0][1]:.1f}" r="{r}" {paint} opacity="{opacity}">'
        f'<animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )


def _cursor(x0: float, y0: float, y1: float, w: float, dur: float) -> str:
    """Vertical time cursor sweeping from x0 to x0 + w once per loop."""
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.8">'
        f'<animate attributeName="x1" from="{x0}" to="{x0 + w}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{x0}" to="{x0 + w}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _marker(p: Point, label: str, color: str = INK, dx: float = 8, dy: float = -10, size: int = 12) -> str:
    return (
        f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="5" fill="{WHITE}" stroke="{color}" stroke-width="2"/>'
        + _text(p[0] + dx, p[1] + dy, label, size, color)
    )


def _poly(points: list[Point]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def _axes(x0: float, y0: float, w: float, h: float, ylabel: str, xlabel: str = "t") -> str:
    return (
        f'<line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="{MUTED}"/>'
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{MUTED}"/>'
        + _text(x0 - 6, y0 + 10, ylabel, 11, MUTED, anchor="end")
        + _text(x0 + w, y0 + h + 14, xlabel, 11, MUTED, anchor="end")
    )


def _signal(x0: float, y0: float, w: float, h: float, highs: list[tuple[float, float]], color: str, label: str) -> str:
    """Binary signal over the loop time (0..1), TRUE in the intervals of ``highs``."""
    pts = [(x0, y0 + h)]
    for a, b in highs:
        pts += [(x0 + w * a, y0 + h), (x0 + w * a, y0), (x0 + w * b, y0), (x0 + w * b, y0 + h)]
    pts.append((x0 + w, y0 + h))
    fills = "".join(
        f'<rect x="{x0 + w * a:.1f}" y="{y0}" width="{w * (b - a):.1f}" height="{h}" fill="{color}" opacity="0.08"/>' for a, b in highs
    )
    return fills + f'<polyline points="{_poly(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>' + _text(x0 - 8, y0 + h - 2, label, 12, INK, anchor="end")


def _catmull_rom(points: list[Point], n: int = 24) -> list[list[Point]]:
    """Interpolating spline through all points; one list of samples per segment."""
    ext = [points[0], *points, points[-1]]
    segs = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        seg = []
        for k in range(n + 1):
            t = k / n
            t2, t3 = t * t, t * t * t
            seg.append(
                tuple(
                    0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)
                    for j in (0, 1)
                )
            )
        segs.append(seg)
    return segs


def _arc(path: list[Point]) -> list[float]:
    """Cumulated length at every sample of a polyline."""
    acc = [0.0]
    for a, b in zip(path, path[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    return acc


def _at(path: list[Point], acc: list[float], d: float) -> Point:
    """Point at the arc length d of a polyline (acc from _arc)."""
    d = min(max(d, 0.0), acc[-1])
    for i in range(1, len(acc)):
        if d <= acc[i]:
            L = acc[i] - acc[i - 1]
            t = (d - acc[i - 1]) / L if L else 0.0
            a, b = path[i - 1], path[i]
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return path[-1]


# ------------------------------------------------------------------ speed override


def _override_run(ov: list[tuple[float, float]], length: float, n: int = 1000) -> tuple[list[float], list[float]]:
    """Velocity and distance over the loop time of a motion of ``length`` with the override steps ``ov``.

    ``ov``: (from time, override 0..1). The robot accelerates or brakes with a limited
    acceleration towards override * programmed speed and brakes in time to stop at the end."""
    acc_max, t_start = 6.0, 0.04
    v, s = 0.0, 0.0
    vs, ss = [], []
    for i in range(n + 1):
        t = i / n
        dt = 1.0 / n
        target = 0.0
        if t >= t_start and s < length:
            target = [o for t0, o in ov if t >= t0][-1]
            if length - s <= v * v / (2 * acc_max) + 1e-6:
                target = 0.0
        if v < target:
            v = min(target, v + acc_max * dt)
        else:
            v = max(target, v - acc_max * dt)
        s = min(length, s + v * dt)
        if s >= length:
            v = 0.0
        vs.append(v)
        ss.append(s)
    return vs, ss


def bm_speed_override() -> str:
    """A running linear motion: the override is changed to 40 % and back to 100 %."""
    w, h, dur = 760, 420, 10.0
    length = 0.55
    vs, ss = _override_run([(0.0, 1.0), (0.30, 0.4), (0.60, 1.0)], length)
    v100, s100 = _override_run([(0.0, 1.0)], length)
    end = next(i for i, s in enumerate(ss) if s >= length) / (len(ss) - 1)
    end100 = next(i for i, s in enumerate(s100) if s >= length) / (len(s100) - 1)

    tx0, tx1, ty = 70.0, 690.0, 92.0
    body = [
        _text(20, 28, "ChangeSpeedOverride during a motion: the speed changes, the path stays the same", 14, INK, "600"),
        f'<line x1="{tx0}" y1="{ty}" x2="{tx1}" y2="{ty}" stroke="{ACCENT}" stroke-width="3"/>',
        _marker((tx0, ty), "start", INK, -14, -14),
        _marker((tx1, ty), "target", INK, -20, -14),
        _text(tx0, ty + 30, "path of the motion (e.g. MoveLinearAbsolute)", 12, ACCENT),
    ]
    step = 10
    frames = [(tx0 + (tx1 - tx0) * s / length, ty) for s in ss[::step]]
    frames100 = [(tx0 + (tx1 - tx0) * s / length, ty) for s in s100[::step]]
    body.append(_dot(frames100, dur, 9, MUTED, 0.9, hollow=True))
    body.append(_dot(frames, dur, 10, INK))
    body.append(_text(tx1 - 260, ty + 30, "hollow: the same motion at 100 % for comparison", 11, MUTED))

    # velocity lane
    gx, gy, gw, gh = 70.0, 160.0, 620.0, 110.0
    vmax = 1.0

    def vpts(prof: list[float]) -> str:
        k = len(prof) - 1
        return _poly([(gx + gw * i / k, gy + gh - gh * 0.85 * v / vmax) for i, v in enumerate(prof)][::4])

    body += [
        _text(gx, gy - 10, "TCP speed", 13, INK, "600"),
        _axes(gx, gy, gw, gh, "v"),
        f'<polyline points="{vpts(v100)}" fill="none" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="5 4"/>',
        f'<polyline points="{vpts(vs)}" fill="{FILL}" fill-opacity="0.6" stroke="{ACCENT}" stroke-width="2"/>',
    ]
    events = [(0.30, "Override := 40 %"), (0.60, "Override := 100 %"), (end100, "Done at 100 %"), (end, "Done")]
    for k, (at, label) in enumerate(events):
        x = gx + gw * at
        color = MUTED if "100 %" in label and "Done" in label else WARN
        body.append(f'<line x1="{x:.1f}" y1="{gy}" x2="{x:.1f}" y2="{gy + gh + 6 + (k % 2) * 14}" stroke="{color}" stroke-dasharray="4 3"/>')
        body.append(_text(x + 3, gy + gh + 16 + (k % 2) * 14, label, 11, color))

    # override lane
    oy, oh = 330.0, 50.0
    opts = [(gx, oy), (gx + gw * 0.30, oy), (gx + gw * 0.30, oy + oh * 0.6), (gx + gw * 0.60, oy + oh * 0.6), (gx + gw * 0.60, oy), (gx + gw, oy)]
    body += [
        _text(gx, oy - 12, "Override (AxesGroup.Cyclic.RobToPlc.Override)", 13, INK, "600"),
        f'<line x1="{gx}" y1="{oy + oh}" x2="{gx + gw}" y2="{oy + oh}" stroke="{MUTED}"/>',
        f'<polyline points="{_poly(opts)}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>',
        _text(gx + 8, oy - 2 + 14, "100 %", 11, ACCENT2),
        _text(gx + gw * 0.30 + 8, oy + oh * 0.6 + 14, "40 %", 11, ACCENT2),
        _text(gx + gw * 0.60 + 8, oy + 14, "100 %", 11, ACCENT2),
        _cursor(gx, gy - 4, oy + oh, gw, dur),
    ]
    return card(w, h, "".join(body), "Speed override")


# ------------------------------------------------------------------ jogging

L1, L2, TOOL = 1.0, 0.8, 0.32


def _ik(x: float, y: float) -> tuple[float, float]:
    """Joint angles of the planar arm for the flange (x, y), elbow up."""
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    q2 = -math.acos(max(-1.0, min(1.0, c2)))
    q1 = math.atan2(y, x) - math.atan2(L2 * math.sin(q2), L1 + L2 * math.cos(q2))
    return q1, q2


def _fk(q1: float, q2: float) -> tuple[Point, Point]:
    ex, ey = L1 * math.cos(q1), L1 * math.sin(q1)
    return (ex, ey), (ex + L2 * math.cos(q1 + q2), ey + L2 * math.sin(q1 + q2))


def _jog_m(t: float) -> float:
    """Jog motion over the loop: + direction, stand, - direction back, stand."""
    return _move(t, 0.10, 0.40, 0.2) - _move(t, 0.55, 0.85, 0.2)


def _jog_panel(ox: float, oy: float, scale: float, kind: str, dur: float, n: int = 120) -> str:
    def px(p: Point) -> Point:
        return (ox + p[0] * scale, oy - p[1] * scale)

    tip0 = (1.05, 0.38)
    tool_dir = math.radians(-60 if kind == "tool" else -90)
    frames_arm, frames_tool, trail = [], [], []
    f0 = (tip0[0] - TOOL * math.cos(tool_dir), tip0[1] - TOOL * math.sin(tool_dir))
    q0 = _ik(*f0)
    for k in range(n + 1):
        m = _jog_m(k / n)
        if kind == "axes":
            q = (q0[0] + math.radians(28) * m, q0[1])
            ang = tool_dir + (q[0] - q0[0])
            e, f = _fk(*q)
            tip = (f[0] + TOOL * math.cos(ang), f[1] + TOOL * math.sin(ang))
        else:
            if kind == "frame":
                tip = (tip0[0] + 0.42 * m, tip0[1])
            else:
                tip = (tip0[0] + 0.36 * m * math.cos(tool_dir), tip0[1] + 0.36 * m * math.sin(tool_dir))
            f = (tip[0] - TOOL * math.cos(tool_dir), tip[1] - TOOL * math.sin(tool_dir))
            e, f = _fk(*_ik(*f))
        frames_arm.append(f"{_poly([px((0, 0)), px(e), px(f)])}")
        frames_tool.append(f"{_poly([px(f), px(tip)])}")
        trail.append(px(tip))
    s = [
        f'<rect x="{ox - 16:.0f}" y="{oy:.0f}" width="32" height="10" fill="{MUTED}"/>',
        f'<polyline points="{_poly(trail[: n // 2])}" fill="none" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="5 4" opacity="0.7"/>',
        f'<polyline points="{frames_arm[0]}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">'
        f'<animate attributeName="points" values="{";".join(frames_arm)}" dur="{dur}s" repeatCount="indefinite"/></polyline>',
        f'<polyline points="{frames_tool[0]}" fill="none" stroke="{ACCENT2}" stroke-width="4" stroke-linecap="round">'
        f'<animate attributeName="points" values="{";".join(frames_tool)}" dur="{dur}s" repeatCount="indefinite"/></polyline>',
    ]
    if kind == "frame":
        fx, fy = ox - 44, oy - 16
        s += [
            f'<line x1="{fx}" y1="{fy}" x2="{fx + 26}" y2="{fy}" stroke="{WARN}" stroke-width="2"/>',
            f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="{fy - 26}" stroke="{WARN}" stroke-width="2"/>',
            _text(fx + 18, fy - 4, "X", 10, WARN),
            _text(fx + 4, fy - 20, "Y", 10, WARN),
            _text(fx - 6, fy - 34, "frame FrameNo", 10, WARN),
        ]
    if kind == "tool":
        tp = px(tip0)
        d = (math.cos(tool_dir), -math.sin(tool_dir))
        s += [
            f'<line x1="{tp[0]:.1f}" y1="{tp[1]:.1f}" x2="{tp[0] + 48 * d[0]:.1f}" y2="{tp[1] + 48 * d[1]:.1f}" stroke="{WARN}" stroke-width="2" stroke-dasharray="4 3"/>',
            _text(tp[0] + 48 * d[0] + 4, tp[1] + 48 * d[1] - 2, "tool Z", 10, WARN),
        ]
    if kind == "axes":
        s.append(
            f'<path d="M{ox + 34:.1f},{oy - 20:.1f} A 40 40 0 0 0 {ox + 20:.1f},{oy - 36:.1f}" fill="none" stroke="{WARN}" stroke-width="2"/>'
            + _text(ox + 40, oy - 30, "joint 1", 11, WARN)
        )
    return "".join(s)


def bm_jog_modes() -> str:
    """The three jog modes: the same bit moves a joint, the TCP along a frame axis or along a tool axis."""
    w, h, dur = 760, 380, 8.0
    panels = [
        (60.0, "JOG_AXES", "the bit turns one joint", "axes", "X_J1_Pos", "X_J1_Neg"),
        (310.0, "JOG_FRAME", "the TCP moves along an axis of the frame", "frame", "X_J1_Pos", "X_J1_Neg"),
        (555.0, "JOG_TOOL", "the TCP moves along an axis of the tool", "tool", "Z_J3_Pos", "Z_J3_Neg"),
    ]
    body = [_text(20, 28, "GroupJog: what a direction bit of ParCmd.Control moves, depending on ParCmd.Mode", 14, INK, "600")]
    for ox, title, sub, kind, pos, neg in panels:
        body.append(_text(ox - 30, 62, title, 13, INK, "600"))
        body.append(_text(ox - 30, 80, sub, 11, MUTED))
        body.append(_jog_panel(ox, 270, 92, kind, dur))
        body.append(_text(ox - 30, 306, "Control:", 12, MUTED))
        body.append(_timed_text(ox + 22, 306, f"{pos} = TRUE", 0.10, 0.40, dur, 12, ACCENT))
        body.append(_timed_text(ox + 22, 306, f"{neg} = TRUE", 0.55, 0.85, dur, 12, ACCENT))
        body.append(_timed_text(ox + 22, 306, "all FALSE: stands", 0.0, 0.10, dur, 12, MUTED, ""))
        body.append(_timed_text(ox + 22, 306, "all FALSE: stands", 0.40, 0.55, dur, 12, MUTED, ""))
        body.append(_timed_text(ox + 22, 306, "all FALSE: stands", 0.85, 1.0, dur, 12, MUTED, ""))
    body.append(_text(20, 345, "The robot moves while a bit is TRUE and stops when it is reset. The tool (green) keeps its orientation in", 11, MUTED))
    body.append(_text(20, 361, "JOG_FRAME and JOG_TOOL; in JOG_AXES it turns with the joint. Positive and negative bit of one axis together is an error.", 11, MUTED))
    return card(w, h, "".join(body), "Jog modes")


def bm_jog_incremental() -> str:
    """Continuous jogging (increment 0) and incremental jogging (a fixed step per bit)."""
    w, h, dur = 760, 432, 10.0
    x0, gw = 190.0, 540.0
    n = 400

    def pos_cont(t: float) -> float:
        # constant speed while the bit is TRUE (0.10..0.50), short ramps
        v = lambda u: min(1.0, max(0.0, (u - 0.10) / 0.04)) if u < 0.50 else max(0.0, 1.0 - (u - 0.50) / 0.04)  # noqa: E731
        steps = 200
        return sum(v(t * i / steps) for i in range(steps)) * t / steps

    full = pos_cont(1.0)
    steps = [(0.10, 0.24), (0.40, 0.54), (0.70, 0.84)]

    def pos_inc(t: float) -> float:
        return sum(_move(t, a, b, 0.3) for a, b in steps)

    body = [_text(20, 28, "GroupJog: continuous and incremental", 14, INK, "600")]
    # continuous
    y = 60.0
    body.append(_text(20, y, "IncrementalTranslation = 0 (continuous)", 13, ACCENT, "600"))
    body.append(_signal(x0, y + 14, gw, 20, [(0.10, 0.50)], ACCENT, "Control.X_J1_Pos"))
    py, ph = y + 50, 70.0
    pts = [(x0 + gw * i / n, py + ph - ph * pos_cont(i / n) / full) for i in range(0, n + 1, 4)]
    body.append(_axes(x0, py, gw, ph, "position", ""))
    body.append(f'<polyline points="{_poly(pts)}" fill="none" stroke="{ACCENT}" stroke-width="2"/>')
    body.append(_text(x0 + gw * 0.52, py + 18, "the robot stops when the bit is reset", 11, MUTED))
    body.append(_cursor(x0, y + 10, py + ph, gw, dur))
    # incremental
    y = 220.0
    body.append(_text(20, y, "IncrementalTranslation = 10 mm (one step per rising edge)", 13, ACCENT2, "600"))
    bits = [(a, b + 0.03) for a, b in steps]
    body.append(_signal(x0, y + 14, gw, 20, bits, ACCENT, "Control.X_J1_Pos"))
    py, ph = y + 50, 90.0
    pts = [(x0 + gw * i / n, py + ph - ph * pos_inc(i / n) / 3.0) for i in range(0, n + 1, 4)]
    body.append(_axes(x0, py, gw, ph, "", ""))
    body.append(_text(x0 - 48, py + ph + 4, "position", 11, MUTED, anchor="end"))
    for k in range(1, 4):
        yy = py + ph - ph * k / 3.0
        body.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0 + gw}" y2="{yy:.1f}" stroke="{LINE}" stroke-dasharray="3 3"/>')
        body.append(_text(x0 - 6, yy + 4, f"{10 * k} mm", 10, MUTED, anchor="end"))
    body.append(f'<polyline points="{_poly(pts)}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>')
    reached = [(b, steps[i + 1][0]) for i, (_, b) in enumerate(steps[:-1])] + [(steps[-1][1], 1.0)]
    body.append(_signal(x0, py + ph + 14, gw, 18, reached, ACCENT2, "OutCmd.DistanceReached"))
    body.append(_cursor(x0, y + 10, py + ph + 32, gw, dur))
    body.append(_text(20, 418, "Keep the bit TRUE until DistanceReached: resetting it earlier ends the step before the distance is reached.", 11, MUTED))
    return card(w, h, "".join(body), "Continuous and incremental jogging")


# ------------------------------------------------------------------ ReturnToPrimary


def bm_return_modes() -> str:
    """ReturnToPrimary: back to the interruption point or to the end point of the interrupted motion."""
    w, h, dur = 760, 330, 8.0
    n = 160
    body = [_text(20, 28, "ReturnToPrimary: where the robot goes back to (ReturnMode)", 14, INK, "600")]
    for ox, title, mode in ((20.0, "INTERRUPT_POSITION (default)", "int"), (395.0, "END_POSITION", "end")):
        s, e = (ox + 30, 190.0), (ox + 330, 190.0)
        ip = (ox + 140, 190.0)
        jog = (ox + 190, 100.0)
        target = ip if mode == "int" else e
        frames = []
        for k in range(n + 1):
            m = _move(k / n, 0.15, 0.65, 0.3)
            frames.append((jog[0] + (target[0] - jog[0]) * m, jog[1] + (target[1] - jog[1]) * m))
        mid = ((jog[0] + target[0]) / 2, (jog[1] + target[1]) / 2)
        body += [
            _text(ox + 10, 62, title, 13, INK, "600"),
            f'<line x1="{s[0]}" y1="{s[1]}" x2="{e[0]}" y2="{e[1]}" stroke="{ACCENT}" stroke-width="3"/>',
            _text(s[0], s[1] + 26, "interrupted motion (primary sequence)", 11, ACCENT),
            _text(mid[0] + (-12 if mode == "int" else 8), mid[1] + (4 if mode == "int" else -2), "≤ DistanceLimit", 10, ACCENT2, anchor="end" if mode == "int" else "start"),
            _marker(s, "start", INK, -14, -12, 11),
            _marker(e, "end point", INK, -26, -12, 11),
            f'<circle cx="{ip[0]}" cy="{ip[1]}" r="6" fill="{WHITE}" stroke="{WARN}" stroke-width="2"/>',
            _text(ip[0] - 40, ip[1] + 44, "interruption point", 11, WARN),
            f'<polyline points="{_poly([ip, jog])}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="2 4"/>',
            _text(jog[0] + 10, jog[1] - 6, "jogged to here", 11, MUTED),
            f'<polyline points="{_poly([jog, target])}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
            _dot(frames, dur, 10, INK),
            _timed_text(ox + 10, 262, "Enable TRUE: the robot returns", 0.10, 0.65, dur, 12, ACCENT2),
            _timed_text(ox + 10, 262, "Done: GroupContinue can resume", 0.65, 0.97, dur, 12, ACCENT2),
        ]
    body.append(_text(20, 300, "TrajectoryMode LINEAR_MOVEMENT shown. The return is refused if the robot is farther from the target than", 11, MUTED))
    body.append(_text(20, 316, "DistanceLimit (when > 0).", 11, MUTED))
    return card(w, h, "".join(body), "ReturnToPrimary modes")


# ------------------------------------------------------------------ splines


def bm_spline() -> str:
    """CreateSpline stores the points, MoveSpline runs the stored spline as one motion."""
    w, h, dur = 760, 380, 12.0
    pts = [(90.0, 260.0), (200.0, 130.0), (330.0, 230.0), (450.0, 110.0), (570.0, 240.0), (680.0, 140.0)]
    segs = _catmull_rom(pts)
    path = [p for i, seg in enumerate(segs) for p in (seg if i == 0 else seg[1:])]
    acc = _arc(path)
    seg_len = [_arc(seg)[-1] for seg in segs]
    t_create = [0.04 + 0.045 * i for i in range(len(pts))]
    t0, t1 = 0.40, 0.88
    n = 240
    frames = []
    for k in range(n + 1):
        frames.append(_at(path, acc, acc[-1] * _move(k / n, t0, t1, 0.25)))
    body = [
        _text(20, 28, "CreateSpline stores the points, MoveSpline runs them as one smooth motion", 14, INK, "600"),
        f'<polyline points="{_poly(path)}" fill="none" stroke="{ACCENT2}" stroke-width="3" opacity="0">{_discrete_show(0.36, 0.995, dur)}</polyline>',
    ]
    for i, (p, tc) in enumerate(zip(pts, t_create)):
        body.append(
            f'<g opacity="0">{_discrete_show(tc, 0.995, dur)}'
            f'<circle cx="{p[0]}" cy="{p[1]}" r="6" fill="{WHITE}" stroke="{ACCENT}" stroke-width="2"/>'
            + _text(p[0] - 30, p[1] + (26 if p[1] > 200 else -14), f"SplineData[{i + 1}]", 11, ACCENT)
            + "</g>"
        )
    body.append(_dot(frames, dur, 10, INK))
    # segment index while moving
    d = 0.0
    bounds = []
    for L in seg_len:
        bounds.append((d / acc[-1], (d + L) / acc[-1]))
        d += L

    def time_of(frac: float) -> float:
        for k in range(n + 1):
            if _move(k / n, t0, t1, 0.25) >= frac:
                return k / n
        return t1

    by = 320.0
    body.append(_text(20, by, "step", 12, MUTED))
    body.append(_timed_text(20, by + 22, "Execute CreateSpline (SplineID 1): the points are sent one after the other", 0.02, 0.33, dur))
    body.append(_timed_text(20, by + 22, "CreateSpline Done: the spline is stored on the robot controller", 0.33, t0, dur))
    body.append(_timed_text(20, by + 22, "Execute MoveSpline (SplineID 1): one motion through the stored points", t0, t1, dur))
    body.append(_timed_text(20, by + 22, "MoveSpline Done - the spline stays stored until DeleteSpline", t1, 0.995, dur))
    body.append(_text(560, by, "OutCmd.ActualIndex", 12, MUTED))
    for i, (a, b) in enumerate(bounds):
        body.append(_timed_text(560, by + 22, f"{i + 1}", time_of(a) if i else t0, time_of(b) if i < len(bounds) - 1 else t1, dur, 13, ACCENT2))
    body.append(_text(20, by + 48, "Curve drawn for an interpolating Mode (e.g. C_SPLINES). How the path follows the points depends on Mode.", 11, MUTED))
    return card(w, h, "".join(body), "Create and move a spline")


def bm_dynamic_spline() -> str:
    """DynamicSpline: points are sent while the robot already moves; it starts at StartPosition."""
    w, h, dur = 760, 380, 12.0
    xs = [80 + 85.0 * i for i in range(8)]
    ys = [240.0, 150.0, 210.0, 120.0, 230.0, 140.0, 200.0, 120.0]
    pts = list(zip(xs, ys))
    t_send = [0.04 + 0.065 * i for i in range(len(pts))]
    start_pos = 3
    t0, t1 = t_send[start_pos - 1] + 0.02, 0.88
    segs = _catmull_rom(pts)
    path = [p for i, seg in enumerate(segs) for p in (seg if i == 0 else seg[1:])]
    acc = _arc(path)
    n = 240
    frames = [_at(path, acc, acc[-1] * _move(k / n, t0, t1, 0.15)) for k in range(n + 1)]
    body = [_text(20, 28, "DynamicSpline: the robot starts while further points are still sent", 14, INK, "600")]
    for i, seg in enumerate(segs):
        body.append(f'<polyline points="{_poly(seg)}" fill="none" stroke="{ACCENT2}" stroke-width="3" opacity="0">{_discrete_show(t_send[i + 1], 0.995, dur)}</polyline>')
    for i, (p, ts) in enumerate(zip(pts, t_send)):
        body.append(
            f'<g opacity="0">{_discrete_show(ts, 0.995, dur)}'
            f'<circle cx="{p[0]}" cy="{p[1]}" r="6" fill="{WHITE}" stroke="{ACCENT}" stroke-width="2"/>'
            + _text(p[0] - 4, p[1] + (24 if p[1] > 180 else -12), f"{i + 1}", 11, ACCENT)
            + "</g>"
        )
    body.append(_dot(frames, dur, 10, INK))
    by = 300.0
    body.append(_text(20, by, "step", 12, MUTED))
    body.append(_timed_text(20, by + 22, "Enable TRUE: the points are sent one after the other", 0.0, t0, dur))
    body.append(_timed_text(20, by + 22, f"{start_pos} points buffered = StartPosition: the motion starts", t0, t0 + 0.12, dur))
    body.append(_timed_text(20, by + 22, "the robot moves, further points follow", t0 + 0.12, t1, dur))
    body.append(_timed_text(20, by + 22, "OutCmd.TrajectoryCompleted", t1, 0.995, dur, 13, ACCENT2))
    body.append(_text(560, by, "OutCmd.Buffered", 12, MUTED))
    for i, ts in enumerate(t_send):
        body.append(_timed_text(560, by + 22, str(i + 1), ts, t_send[i + 1] if i + 1 < len(t_send) else 0.995, dur, 13, ACCENT))
    body.append(_text(20, by + 50, f"StartPosition = {start_pos}. Blue: points on the robot controller, green: path that is known so far.", 11, MUTED))
    return card(w, h, "".join(body), "Dynamic spline")


# ------------------------------------------------------------------ superimposing


def bm_superimposed() -> str:
    """MoveSuperImposed (one offset) and MoveSuperImposedDynamic (offset follows a sensor)."""
    w, h, dur = 760, 440, 10.0
    n = 200
    x0, x1 = 80.0, 680.0
    body = [_text(20, 28, "Superimposed offset on a running motion (Manipulation = TRUE in the motion block)", 14, INK, "600")]

    # one offset
    y, dy = 150.0, -55.0
    t_off0, t_off1 = 0.35, 0.55
    frames, trail = [], []
    for k in range(n + 1):
        t = k / n
        x = x0 + (x1 - x0) * _move(t, 0.05, 0.85, 0.2)
        p = (x, y + dy * _smooth(t, t_off0, t_off1))
        frames.append(p)
        trail.append(p)
    body += [
        _text(20, 62, "MoveSuperImposed: one offset (here Offset.Y)", 13, INK, "600"),
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4"/>',
        _text(x0, y + 22, "programmed path", 11, ACCENT),
        f'<polyline points="{_poly(trail)}" fill="none" stroke="{ACCENT2}" stroke-width="3" opacity="0.8"/>',
        _marker((x1, y), "programmed target", ACCENT, -100, 22, 11),
        _marker((x1, y + dy), "shifted target", ACCENT2, -90, -10, 11),
        f'<line x1="{x1 + 22}" y1="{y}" x2="{x1 + 22}" y2="{y + dy}" stroke="{WARN}" stroke-width="2"/>',
        _text(x1 + 27, y + dy / 2 + 4, "Offset", 11, WARN),
        _dot(frames, dur, 10, INK),
        _timed_text(420, 62, "Execute MoveSuperImposed", t_off0, 0.70, dur, 12, WARN),
        _timed_text(420, 62, "Done at the shifted target", 0.85, 0.995, dur, 12, ACCENT2),
    ]

    # dynamic offset
    y = 330.0

    def seam(x: float) -> float:
        u = (x - x0) / (x1 - x0)
        return y - 38 * math.sin(math.pi * u) * (0.6 + 0.4 * math.sin(3 * math.pi * u))

    frames, trail, arrows = [], [], []
    for k in range(n + 1):
        t = k / n
        x = x0 + (x1 - x0) * _move(t, 0.05, 0.85, 0.2)
        # the robot follows the seam with a small delay (offset value of a few cycles before)
        xd = x0 + (x1 - x0) * _move(max(0.0, t - 0.015), 0.05, 0.85, 0.2)
        p = (x, seam(xd))
        frames.append(p)
        trail.append(p)
        arrows.append(f"{x:.1f},{y:.1f} {x:.1f},{p[1]:.1f}")
    seam_pts = [(x0 + (x1 - x0) * i / 100, seam(x0 + (x1 - x0) * i / 100)) for i in range(101)]
    body += [
        _text(20, 232, "MoveSuperImposedDynamic: while enabled, every change of Offset is followed (e.g. seam tracking)", 13, INK, "600"),
        f'<polyline points="{_poly(seam_pts)}" fill="none" stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>',
        _text(x0 + 250, seam(x0 + 250) - 18, "seam measured by a sensor", 11, MUTED),
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4"/>',
        _text(x0, y + 22, "programmed path", 11, ACCENT),
        f'<polyline points="{_poly(trail)}" fill="none" stroke="{ACCENT2}" stroke-width="2" opacity="0.7"/>',
        f'<polyline points="{arrows[0]}" fill="none" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="points" values="{";".join(arrows)}" dur="{dur}s" repeatCount="indefinite"/></polyline>',
        _dot(frames, dur, 10, INK),
        _text(20, 400, "red: the current Offset (ParCmd.Offset, set by the PLC in every cycle). Enabled = TRUE during the whole motion.", 11, MUTED),
        _text(20, 416, "OutCmd.OffsetReached is TRUE when the robot has reached the current offset.", 11, MUTED),
    ]
    return card(w, h, "".join(body), "Superimposed offset")


# ------------------------------------------------------------------ search hard stop


def bm_search_hard_stop() -> str:
    """SearchHardStop with and without contact: stop at the limit, InClamping, Done."""
    w, h, dur = 760, 450, 10.0
    n = 250
    y_start, y_target, y_surface = 110.0, 262.0, 225.0
    m0, m1 = 0.08, 0.70
    body = [_text(20, 28, "SearchHardStop: move towards Position and stop at contact", 14, INK, "600")]

    def nominal(t: float) -> float:
        return y_start + (y_target - y_start) * _move(t, m0, m1, 0.2)

    t_contact = next(k / n for k in range(n + 1) if nominal(k / n) >= y_surface)
    t_limit = t_contact + 0.05

    def with_part(t: float) -> tuple[float, float]:
        if t < t_contact:
            return nominal(t), 0.0
        u = min(1.0, (t - t_contact) / (t_limit - t_contact))
        return y_surface + 3 * math.sin(u * math.pi / 2), u

    for ox, title, part in ((40.0, "part present", True), (400.0, "no part", False)):
        cx = ox + 150
        tool_frames, force = [], []
        for k in range(n + 1):
            t = k / n
            if part:
                yy, f = with_part(t)
            else:
                yy, f = nominal(t), 0.0
            tool_frames.append(yy)
            force.append(f)
        values = ";".join(f"0,{yy - y_start:.1f}" for yy in tool_frames)
        body += [
            _text(ox, 62, title, 13, INK, "600"),
            f'<rect x="{ox}" y="285" width="300" height="8" fill="{MUTED}"/>',
        ]
        if part:
            body += [
                f'<rect x="{cx - 80}" y="{y_surface}" width="160" height="{285 - y_surface}" fill="{FILL}" stroke="{INK}" stroke-width="1.5"/>',
                _text(cx - 74, 278, "part", 11, MUTED),
            ]
        body += [
            f'<line x1="{cx - 40}" y1="{y_target}" x2="{cx + 40}" y2="{y_target}" stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="4 3"/>',
            _text(cx + 86, y_target + 4, "Position (target)", 11, ACCENT),
        ]
        body.append(
            f'<g><animateTransform attributeName="transform" type="translate" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<rect x="{cx - 14}" y="{y_start - 60}" width="28" height="40" rx="3" fill="{INK}" opacity="0.85"/>'
            f'<rect x="{cx - 4}" y="{y_start - 20}" width="8" height="20" fill="{ACCENT2}"/></g>'
        )
        # outputs
        sy = 318.0
        t_done = t_limit if part else m1
        body.append(_text(ox, sy, "OutCmd.InClamping", 12, MUTED))
        body.append(_text(ox, sy + 20, "Done", 12, MUTED))
        if part:
            body.append(_timed_text(ox + 130, sy, "TRUE", t_limit, 0.995, dur, 12, ACCENT2))
            body.append(_timed_text(ox + 130, sy, "FALSE", 0.0, t_limit, dur, 12, MUTED, ""))
        else:
            body.append(_text(ox + 130, sy, "FALSE", 12, MUTED))
        body.append(_timed_text(ox + 130, sy + 20, "TRUE", t_done, 0.995, dur, 12, ACCENT2))
        body.append(_timed_text(ox + 130, sy + 20, "FALSE", 0.0, t_done, dur, 12, MUTED, ""))
        if part:
            gx, gy, gw, gh = ox + 60, 360.0, 240.0, 50.0
            fpts = [(gx + gw * k / n, gy + gh - gh * 0.8 * f) for k, f in enumerate(force)]
            body += [
                _axes(gx, gy, gw, gh, "force"),
                f'<line x1="{gx}" y1="{gy + gh * 0.2}" x2="{gx + gw}" y2="{gy + gh * 0.2}" stroke="{WARN}" stroke-dasharray="4 3"/>',
                _text(gx + 4, gy + gh * 0.2 - 4, "limit (DetectionVector)", 10, WARN),
                f'<polyline points="{_poly(fpts[::2])}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>',
                _cursor(gx, gy, gy + gh, gw, dur),
            ]
        else:
            body.append(_text(ox, 380, "No contact: the robot reaches Position.", 11, MUTED))
            body.append(_text(ox, 396, "Done comes without InClamping.", 11, MUTED))
    body.append(_text(20, 436, "With contact the robot stops when the watched value (DetectionMode) reaches the limit; it stands and keeps pressing.", 11, MUTED))
    return card(w, h, "".join(body), "Search hard stop")
