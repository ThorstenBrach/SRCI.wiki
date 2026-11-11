"""Figures of the concept pages MotionParameters, PositionsAndFrames, FunctionBlockBehavior and
OperationModes ({{figure cb_...}}).

- cb_rate_profiles: VelocityRate, AccelerationRate and JerkRate change the velocity profile and the
  duration of the same motion.
- cb_blending_modes: the geometric blending modes (zone around the corner) and the two modes that work
  on the velocity (DEFINED_VELOCITY, RAMP_OVERLAP).
- cb_ori_modes: the four OriMode values on the same circular path.
- cb_tool_and_frame: the same position numbers with another FrameNo or ToolNo.
- cb_arm_config: one Cartesian target, two arm poses; a joint turned by 360 degrees.
- cb_command_states: the life of a motion command and the outputs of its block.
- cb_step_mode: StepMode EXACT_STOP and BLENDING with ManualStep in T1/T2 External.

Same style as ``figures.py``: SVG with SMIL animations on a light card, 760 px wide, computed
motions (trapezoidal and jerk-limited profiles, a planar arm). The small helpers are copied from
``figures.py`` (it imports this module, so no import back).
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "cb_rate_profiles",
    "cb_blending_modes",
    "cb_ori_modes",
    "cb_tool_and_frame",
    "cb_arm_config",
    "cb_command_states",
    "cb_step_mode",
]

Pt = tuple[float, float]
WHITE = "#ffffff"
PURPLE = "#8250df"
W = 760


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


def _text(x: float, y: float, s: str, size: int = 12, color: str = INK, anchor: str = "start", weight: str = "normal", extra: str = "") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(s)}{extra}</text>')


def _pts(path: list[Pt]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in path)


def _moving_dot(frames: list[Pt], dur: float, color: str, r: float = 7) -> str:
    xs = ";".join(f"{x:.1f}" for x, _ in frames)
    ys = ";".join(f"{y:.1f}" for _, y in frames)
    return (f'<circle cx="{frames[0][0]:.1f}" cy="{frames[0][1]:.1f}" r="{r}" fill="{color}" stroke="{WHITE}" stroke-width="1.5">'
            f'<animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/></circle>')


def _cursor(x0: float, x1: float, y0: float, y1: float, dur: float, until: float = 1.0) -> str:
    kt = "0;1" if until >= 1.0 else f"0;{until:.4f};1"
    vx = f"{x0:.1f};{x1:.1f}" if until >= 1.0 else f"{x0:.1f};{x1:.1f};{x1:.1f}"
    return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0:.1f}" y2="{y1:.1f}" stroke="{WARN}" stroke-width="2">'
            f'<animate attributeName="x1" values="{vx}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{vx}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/></line>')


def _axes(x0: float, y0: float, w: float, h: float, ylabel: str = "v", xlabel: str = "t") -> str:
    return (f'<line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="{MUTED}"/>'
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{MUTED}"/>'
            + _text(x0 - 6, y0 + 10, ylabel, 11, MUTED, "end")
            + _text(x0 + w, y0 + h + 14, xlabel, 11, MUTED, "end"))


def _bezier(p0: Pt, c: Pt, p1: Pt, n: int = 24) -> list[Pt]:
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]


def _length(path: list[Pt]) -> float:
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def _resample(path: list[Pt], s: float) -> Pt:
    """Point at the normalized arc length s (0..1) of a polyline."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = max(0.0, min(1.0, s)) * sum(seg)
    for (a, b), L in zip(zip(path, path[1:]), seg):
        if d <= L:
            t = d / L if L else 0.0
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d -= L
    return path[-1]


def _toward(a: Pt, b: Pt, d: float) -> Pt:
    """Point at distance d from b in the direction of a."""
    L = math.dist(a, b)
    return (b[0] + (a[0] - b[0]) * d / L, b[1] + (a[1] - b[1]) * d / L)


def _trap_s(tau: float, ramp: float = 0.25) -> float:
    """Normalized distance s(t) of a trapezoidal velocity profile (t, s in 0..1)."""
    tau = max(0.0, min(1.0, tau))
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return 0.5 * vmax / ramp * tau * tau
    if tau < 1.0 - ramp:
        return 0.5 * vmax * ramp + vmax * (tau - ramp)
    r = 1.0 - tau
    return 1.0 - 0.5 * vmax / ramp * r * r


def _motion(dist: float, v: float, a: float, j: float | None, dt: float = 0.002) -> tuple[list[float], list[float], float]:
    """Velocity and distance over time of a point-to-point motion (symmetric profile).

    Acceleration phase: the acceleration rises with the jerk j (None = at once) to a, stays, falls
    back to 0; then constant velocity; braking mirrored. Returns v(t), s(t) sampled every dt and the
    duration. v must be reachable within dist (checked by the caller's choice of values).
    """
    t1 = 0.0 if j is None else a / j  # time to reach the full acceleration
    ta = v / a + t1  # duration of the acceleration phase
    cruise = (dist - v * ta) / v
    if cruise < 0:
        raise ValueError("top speed not reached - choose other values")
    total = 2 * ta + cruise

    def acc(t: float) -> float:
        if t < ta:
            u = t
        elif t < ta + cruise:
            return 0.0
        else:
            u = total - t
            return -acc_up(u)
        return acc_up(u)

    def acc_up(u: float) -> float:
        if u <= 0:
            return 0.0
        if t1 > 0 and u < t1:
            return a * u / t1
        if t1 > 0 and u > ta - t1:
            return a * max(0.0, ta - u) / t1
        return a

    vs, ss = [0.0], [0.0]
    t = 0.0
    while t < total:
        t += dt
        vv = max(0.0, vs[-1] + acc(t - dt / 2) * dt)
        vs.append(vv)
        ss.append(ss[-1] + (vs[-2] + vv) / 2 * dt)
    scale = dist / ss[-1]  # remove the small integration error
    return vs, [s * scale for s in ss], total


def _sample(values: list[float], dt: float, t: float) -> float:
    i = int(t / dt)
    if i >= len(values) - 1:
        return values[-1]
    f = t / dt - i
    return values[i] + (values[i + 1] - values[i]) * f


# ------------------------------------------------------------------ cb_rate_profiles


def cb_rate_profiles() -> str:
    """The same distance with different VelocityRate, AccelerationRate and JerkRate."""
    dur = 10.0
    lanes = [
        ("VelocityRate 100 % and 50 %", "lower top speed, same ramps",
         (1.0, 2.5, None), (0.5, 2.5, None), "100 %", "50 %"),
        ("AccelerationRate 100 % and 30 %", "same top speed, flatter ramps",
         (1.0, 2.5, None), (1.0, 0.75, None), "100 %", "30 %"),
        ("JerkRate 100 % and 20 %", "softer start and end of every ramp",
         (1.0, 2.5, 50.0), (1.0, 2.5, 6.0), "100 %", "20 %"),
    ]
    dt = 0.002
    computed = []
    for lane in lanes:
        ref = _motion(2.0, *lane[2], dt=dt)
        var = _motion(2.0, *lane[3], dt=dt)
        computed.append((ref, var))
    t_max = max(max(r[2], v[2]) for r, v in computed)
    t_axis = t_max * 1.08  # time shown on the chart
    end_frac = 0.92  # share of the loop used for the time axis, then hold
    n = 160

    cx0, cw, ch = 70, 400, 74
    tx0, tx1 = 520, 720
    body = [
        _text(20, 28, "Rates in % of the reference dynamics: the same distance, three times two settings", 14, INK, weight="600"),
    ]
    for k, ((title, note, _, _, l_ref, l_var), (ref, var)) in enumerate(zip(lanes, computed)):
        y0 = 62 + k * 132
        body.append(_text(cx0, y0 - 8, title, 13, INK, weight="600"))
        body.append(_text(cx0 + 250, y0 - 8, note, 11, MUTED))
        body.append(_axes(cx0, y0, cw, ch))
        for (vs, _, total), color, dash in ((ref, MUTED, ' stroke-dasharray="5 4"'), (var, ACCENT, "")):
            pts = []
            for i in range(n + 1):
                t = t_axis * i / n
                v = _sample(vs, dt, t) if t <= total else 0.0
                pts.append((cx0 + cw * i / n, y0 + ch - ch * 0.82 * v))
            body.append(f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
        body.append(_cursor(cx0, cx0 + cw, y0, y0 + ch, dur, end_frac))
        # distance track with two dots
        for j, ((_, ss, total), color, label) in enumerate(((ref, MUTED, l_ref), (var, ACCENT, l_var))):
            ty = y0 + 22 + j * 34
            body.append(f'<line x1="{tx0}" y1="{ty}" x2="{tx1}" y2="{ty}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>')
            body.append(f'<line x1="{tx1}" y1="{ty - 9}" x2="{tx1}" y2="{ty + 9}" stroke="{INK}" stroke-width="2"/>')
            body.append(_text(tx0 - 8, ty + 4, label, 11, color, "end"))
            frames = []
            for i in range(n + 1):
                f = i / n
                t = min(f / end_frac, 1.0) * t_axis
                s = (_sample(ss, dt, t) if t <= total else ss[-1]) / ss[-1]
                frames.append((tx0 + (tx1 - tx0) * s, ty))
            body.append(_moving_dot(frames, dur, color, 6))
        ratio = var[2] / ref[2]
        body.append(_text(tx0, y0 + ch + 10, f"takes {ratio:.1f} × as long", 11, ACCENT))
    body.append(_text(20, 62 + 3 * 132 - 18, "Dashed: the motion with 100 %. The override scales all of it once more.", 11, MUTED))
    return card(W, 62 + 3 * 132, "".join(body), "Dynamics rates")


# ------------------------------------------------------------------ cb_blending_modes


def cb_blending_modes() -> str:
    """Geometric blending modes (zone around P2) and the velocity-based ones."""
    dur = 8.0
    h = 548
    body = [_text(20, 28, "BlendingMode: where the robot leaves the corner P2 (schematic, the robot computes the real curve)", 14, INK, weight="600")]
    panels = [
        ("CORNER_DISTANCE", "BlendingParameter[0] = radius r", "r", "r"),
        ("MAX_CORNER_DEVIATION", "BlendingParameter[0] = deviation d", "d", "d"),
        ("CORNER_DISTANCE_2R", "[0] = r1 before, [1] = r2 after", "r1", "r2"),
    ]
    pw = 240
    for k, (name, par, la, lb) in enumerate(panels):
        ox = 20 + k * (pw + 6)
        p1, p2, p3 = (ox + 20.0, 232.0), (ox + pw * 0.45, 128.0), (ox + pw - 18.0, 232.0)
        u1 = ((p1[0] - p2[0]) / math.dist(p1, p2), (p1[1] - p2[1]) / math.dist(p1, p2))
        u2 = ((p3[0] - p2[0]) / math.dist(p3, p2), (p3[1] - p2[1]) / math.dist(p3, p2))
        if name == "CORNER_DISTANCE":
            ra = rb = 44.0
        elif name == "CORNER_DISTANCE_2R":
            ra, rb = 26.0, 56.0
        else:
            d = 14.0  # largest distance of the path from P2
            mid = (0.25 * (u1[0] + u2[0]), 0.25 * (u1[1] + u2[1]))
            ra = rb = d / math.hypot(*mid)
        a, b = _toward(p1, p2, ra), _toward(p3, p2, rb)
        curve = _bezier(a, p2, b)
        path = [p1, *curve, p3]
        body.append(f'<rect x="{ox}" y="44" width="{pw}" height="226" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(_text(ox + 10, 62, name, 12, INK, weight="600"))
        body.append(f'<polyline points="{_pts([p1, p2, p3])}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4 4"/>')
        if name == "MAX_CORNER_DEVIATION":
            m = curve[len(curve) // 2]
            body.append(f'<line x1="{p2[0]:.1f}" y1="{p2[1]:.1f}" x2="{m[0]:.1f}" y2="{m[1]:.1f}" stroke="{WARN}" stroke-width="2"/>')
            body.append(_text(p2[0] + 8, (p2[1] + m[1]) / 2 + 4, la, 12, WARN, weight="600"))
        else:
            for r, lab, side in ((ra, la, -1), (rb, lb, 1)):
                if name == "CORNER_DISTANCE" and side == 1:
                    continue
                body.append(f'<circle cx="{p2[0]:.1f}" cy="{p2[1]:.1f}" r="{r:.1f}" fill="none" stroke="{WARN}" stroke-dasharray="3 3"/>')
            for pt, lab in ((a, la), (b, lb)):
                body.append(f'<line x1="{p2[0]:.1f}" y1="{p2[1]:.1f}" x2="{pt[0]:.1f}" y2="{pt[1]:.1f}" stroke="{WARN}" stroke-width="1.5"/>')
                mx, my = (p2[0] + pt[0]) / 2, (p2[1] + pt[1]) / 2
                body.append(_text(mx + (8 if pt[0] > p2[0] else -8), my - 4, lab, 11, WARN, "start" if pt[0] > p2[0] else "end", "600"))
        body.append(f'<polyline points="{_pts(path)}" fill="none" stroke="{ACCENT2}" stroke-width="2.5"/>')
        for lab, p in (("P1", p1), ("P2", p2), ("P3", p3)):
            body.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>')
            body.append(_text(p[0] - 6, p[1] + (-10 if lab == "P2" else 18), lab, 11))
        frames = [_resample(path, _trap_s(min(i / 100 / 0.8, 1.0), 0.2)) for i in range(101)]
        body.append(_moving_dot(frames, dur, ACCENT2, 6))
        body.append(_text(ox + 10, 262, par, 11, MUTED))

    # velocity based modes: overlap of braking and acceleration
    def lane(y0: float, title: str, start2: float, note: str) -> str:
        x0, w, hh = 70, 620, 70
        n = 200
        ramp = 0.12
        m1 = (0.04, 0.50)  # start, end of motion 1 (fractions of the time axis)
        len2 = 0.42
        v1, v2, tot = [], [], []
        for i in range(n + 1):
            t = i / n

            def tri(t: float, a: float, b: float) -> float:
                if t <= a or t >= b:
                    return 0.0
                if t < a + ramp:
                    return (t - a) / ramp
                if t > b - ramp:
                    return (b - t) / ramp
                return 1.0

            a1 = tri(t, *m1)
            a2 = tri(t, start2, start2 + len2)
            v1.append(a1)
            v2.append(a2)
            tot.append(a1 + a2)
        s = [_text(x0, y0 - 8, title, 12, INK, weight="600"), _axes(x0, y0, w, hh)]
        for vals, color, dash in ((v1, ACCENT, ' stroke-dasharray="5 3"'), (v2, ACCENT2, ' stroke-dasharray="5 3"'), (tot, INK, "")):
            pts = [(x0 + w * i / n, y0 + hh - hh * 0.8 * v) for i, v in enumerate(vals)]
            s.append(f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="{2.4 if color == INK else 1.6}"{dash}/>')
        xs = x0 + w * start2
        s.append(f'<line x1="{xs:.1f}" y1="{y0}" x2="{xs:.1f}" y2="{y0 + hh + 4}" stroke="{WARN}" stroke-dasharray="4 3"/>')
        s.append(_text(xs + 4, y0 + hh + 15, note, 11, WARN))
        s.append(_cursor(x0, x0 + w, y0, y0 + hh, dur))
        return "".join(s)

    body.append(lane(312, "DEFINED_VELOCITY: motion 2 starts when motion 1 has braked down to the given velocity", 0.50 - 0.12 * 0.7,
                     "motion 1 at 30 %: motion 2 starts"))
    body.append(lane(430, "RAMP_OVERLAP: braking of motion 1 and acceleration of motion 2 overlap", 0.50 - 0.12 * 0.5,
                     "50 % of the ramp overlap"))
    body.append(f'<rect x="470" y="{h - 16}" width="14" height="3" fill="{ACCENT}"/>' + _text(490, h - 11, "motion 1", 11))
    body.append(f'<rect x="560" y="{h - 16}" width="14" height="3" fill="{ACCENT2}"/>' + _text(580, h - 11, "motion 2", 11))
    body.append(f'<rect x="650" y="{h - 16}" width="14" height="3" fill="{INK}"/>' + _text(670, h - 11, "robot", 11))
    return card(W, h, "".join(body), "Blending modes")


# ------------------------------------------------------------------ planar arm (for cb_ori_modes, cb_tool_and_frame, cb_arm_config)


def _ik2(x: float, y: float, l1: float, l2: float, up: bool = True) -> tuple[float, float]:
    """Joint angles of a planar two-link arm for the point (x, y) in math coordinates."""
    c2 = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q2 = math.acos(max(-1.0, min(1.0, c2)))
    q2 = -q2 if up else q2
    q1 = math.atan2(y, x) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    return q1, q2


def _fk2(q1: float, q2: float, l1: float, l2: float) -> tuple[Pt, Pt]:
    e = (l1 * math.cos(q1), l1 * math.sin(q1))
    return e, (e[0] + l2 * math.cos(q1 + q2), e[1] + l2 * math.sin(q1 + q2))


# ------------------------------------------------------------------ cb_ori_modes


def cb_ori_modes() -> str:
    """OriMode on the same circular path: how the tool turns between start and target."""
    dur = 9.0
    h = 492
    a0, a1 = math.radians(-90), math.radians(-40)  # tool direction at start and target (math angles)
    body = [_text(20, 28, "OriMode: the same path and the same start and target orientation, four ways to turn the tool", 14, INK, weight="600")]
    modes = [
        ("LINEAR_INTERPOLATED", "turns evenly from start to target orientation", ACCENT),
        ("JOINT_INTERPOLATED", "the wrist joint moves evenly - the turn in space is not even", PURPLE),
        ("FIX", "the orientation does not change during the motion", ACCENT2),
        ("PATH", "the orientation stays the same relative to the path", WARN),
    ]
    pw, ph = 350, 200
    nfr = 90
    for k, (name, note, color) in enumerate(modes):
        ox = 20 + (k % 2) * (pw + 20)
        oy = 44 + (k // 2) * (ph + 14)
        body.append(f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(_text(ox + 10, oy + 18, name, 12, INK, weight="600"))
        body.append(_text(ox + 10, oy + ph - 10, note, 11, MUTED))
        # circular arc from S to T (screen coordinates), centre below
        sx, tx, yb = ox + 60.0, ox + pw - 80.0, oy + 140.0
        mid = (sx + tx) / 2
        half = (tx - sx) / 2
        bulge = 48.0
        rad = (half * half + bulge * bulge) / (2 * bulge)
        cy = yb - bulge + rad
        phi0 = math.atan2(yb - cy, sx - mid)
        phi1 = math.atan2(yb - cy, tx - mid)
        # angles in math orientation (y up): use screen angle with flipped y
        arc = []
        for i in range(61):
            ph_ = phi0 + (phi1 - phi0) * i / 60
            arc.append((mid + rad * math.cos(ph_), cy + rad * math.sin(ph_)))
        body.append(f'<polyline points="{_pts(arc)}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="5 4"/>')

        def tangent(s: float) -> float:
            p, q = _resample(arc, max(0.0, s - 0.01)), _resample(arc, min(1.0, s + 0.01))
            return math.atan2(-(q[1] - p[1]), q[0] - p[0])  # math angle

        # planar arm base for JOINT_INTERPOLATED (math coordinates relative to a base below the arc)
        base = (mid, oy + ph + 120.0)
        l1, l2 = 150.0, 140.0

        def q12(p: Pt) -> float:
            q1, q2 = _ik2(p[0] - base[0], base[1] - p[1], l1, l2, True)
            return q1 + q2

        g0, g1 = q12(arc[0]), q12(arc[-1])

        def angle(s: float) -> float:
            if name == "LINEAR_INTERPOLATED":
                return a0 + (a1 - a0) * s
            if name == "FIX":
                return a0
            if name == "PATH":
                return a0 + (tangent(s) - tangent(0.0))
            # wrist joint interpolated: tool angle = q1 + q2 + q3, q3 linear between its end values
            p = _resample(arc, s)
            q3 = (a0 - g0) + ((a1 - g1) - (a0 - g0)) * s
            return q12(p) + q3

        def tool(s: float) -> str:
            p = _resample(arc, s)
            a = angle(s)
            L = 38.0
            back = (p[0] - L * math.cos(a), p[1] + L * math.sin(a))  # flange side
            nx, ny = -math.sin(a) * 10, -math.cos(a) * 10
            return _pts([(back[0] + nx, back[1] + ny), (back[0] - nx, back[1] - ny), back, p])

        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            body.append(f'<polyline points="{tool(s)}" fill="none" stroke="{color}" stroke-width="1.5" opacity="0.30"/>')
        frames = [tool(_trap_s(min(i / nfr / 0.8, 1.0), 0.2)) for i in range(nfr + 1)]
        body.append(f'<polyline points="{frames[0]}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round">'
                    f'<animate attributeName="points" values="{";".join(frames)}" dur="{dur}s" repeatCount="indefinite"/></polyline>')
        for lab, p in (("start", arc[0]), ("target", arc[-1])):
            body.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>')
            body.append(_text(p[0] + (-12 if lab == "start" else 10), p[1] + 18, lab, 11, INK, "end" if lab == "start" else "start"))
    body.append(_text(20, h - 12, "Faint: the tool at 0, 25, 50, 75 and 100 % of the path. Which modes a robot offers differs; see the vendor pages.", 11, MUTED))
    return card(W, h, "".join(body), "OriMode")


# ------------------------------------------------------------------ cb_tool_and_frame


def _frame_axes(o: Pt, ang: float, label: str, color: str = INK, L: float = 46) -> str:
    """Axes X (red) and Y (green) of a frame at o, rotated by ang (degrees, counter-clockwise)."""
    a = math.radians(ang)
    xe = (o[0] + L * math.cos(a), o[1] - L * math.sin(a))
    ye = (o[0] - L * math.sin(a), o[1] - L * math.cos(a))
    return (f'<line x1="{o[0]:.1f}" y1="{o[1]:.1f}" x2="{xe[0]:.1f}" y2="{xe[1]:.1f}" stroke="{WARN}" stroke-width="2.5"/>'
            f'<line x1="{o[0]:.1f}" y1="{o[1]:.1f}" x2="{ye[0]:.1f}" y2="{ye[1]:.1f}" stroke="{ACCENT2}" stroke-width="2.5"/>'
            + _text(xe[0] + 3, xe[1] + 4, "X", 10, WARN) + _text(ye[0] - 3, ye[1] - 3, "Y", 10, ACCENT2, "end")
            + _text(o[0] + 4, o[1] + 15, label, 11, color))


def cb_tool_and_frame() -> str:
    """The same numbers in a position mean another place with another FrameNo or ToolNo."""
    dur = 10.0
    h = 400
    body = [_text(20, 28, "The same position numbers - another FrameNo or ToolNo is another place", 14, INK, weight="600")]
    # ---- left: FrameNo (top view)
    body.append(f'<rect x="20" y="44" width="350" height="310" rx="6" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(30, 62, "Position X = 120, Y = 60 [mm, scaled]", 12, INK, weight="600"))
    w0 = (60.0, 300.0)
    f1, f1ang = (175.0, 250.0), 30.0
    body.append(_frame_axes(w0, 0, "frame 0 (world)"))
    body.append(f'<rect x="{f1[0] - 10:.0f}" y="{f1[1] - 105:.0f}" width="135" height="115" rx="5" fill="none" stroke="{MUTED}" stroke-dasharray="4 3" '
                f'transform="rotate({-f1ang} {f1[0]} {f1[1]})"/>')
    body.append(_frame_axes(f1, f1ang, "frame 1 (table)", MUTED))
    px, py = 120 * 0.9, 60 * 0.9  # scaled coordinates

    def place(o: Pt, ang: float) -> tuple[Pt, Pt]:
        a = math.radians(ang)
        corner = (o[0] + px * math.cos(a), o[1] - px * math.sin(a))
        p = (corner[0] - py * math.sin(a), corner[1] - py * math.cos(a))
        return corner, p

    c0, p0 = place(w0, 0)
    c1, p1 = place(f1, f1ang)
    for (o, c, p, t0, t1, lab) in ((w0, c0, p0, 0.0, 0.5, "FrameNo = 0"), (f1, c1, p1, 0.5, 1.0, "FrameNo = 1")):
        body.append(f'<g opacity="0"><polyline points="{_pts([o, c, p])}" fill="none" stroke="{ACCENT}" stroke-dasharray="4 3"/>'
                    + _text(30, 345, lab + ": the robot goes here", 12, ACCENT, weight="600") + _show(t0, t1, dur) + "</g>")
    # moving TCP
    frames = []
    for i in range(101):
        f = i / 100
        if f < 0.40:
            s = 0.0
        elif f < 0.5:
            s = _trap_s((f - 0.40) / 0.10)
        elif f < 0.90:
            s = 1.0
        else:
            s = 1.0 - _trap_s((f - 0.90) / 0.10)
        frames.append((p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s))
    body.append(_moving_dot(frames, dur, ACCENT, 7))

    # ---- right: ToolNo (side view), target T fixed
    ox = 390
    body.append(f'<rect x="{ox}" y="44" width="350" height="310" rx="6" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(ox + 10, 62, "Target T, the tool tip of ToolNo shall be there", 12, INK, weight="600"))
    base = (ox + 70.0, 320.0)
    T = (ox + 250.0, 250.0)
    tool_len = 62.0
    l1, l2 = 150.0, 130.0
    body.append(f'<rect x="{base[0] - 22:.0f}" y="{base[1]:.0f}" width="44" height="12" fill="{MUTED}"/>')
    body.append(f'<line x1="{ox + 10}" y1="{base[1] + 12:.0f}" x2="{ox + 340}" y2="{base[1] + 12:.0f}" stroke="{MUTED}"/>')
    body.append(f'<circle cx="{T[0]}" cy="{T[1]}" r="6" fill="none" stroke="{WARN}" stroke-width="2"/>' + _text(T[0] + 10, T[1] + 18, "T", 12, WARN, weight="600"))

    def arm(flange: Pt) -> tuple[str, Pt]:
        q1, q2 = _ik2(flange[0] - base[0], base[1] - flange[1], l1, l2, True)
        e, t = _fk2(q1, q2, l1, l2)
        pe = (base[0] + e[0], base[1] - e[1])
        pt = (base[0] + t[0], base[1] - t[1])
        return _pts([base, pe, pt]), pt

    fl0 = T  # tool 0: the flange itself goes to T
    fl1 = (T[0], T[1] - tool_len)  # tool 1 points down: flange above T
    frames_arm, frames_tool = [], []
    for i in range(101):
        f = i / 100
        if f < 0.40:
            s = 0.0
        elif f < 0.5:
            s = _trap_s((f - 0.40) / 0.10)
        elif f < 0.90:
            s = 1.0
        else:
            s = 1.0 - _trap_s((f - 0.90) / 0.10)
        fl = (fl0[0] + (fl1[0] - fl0[0]) * s, fl0[1] + (fl1[1] - fl0[1]) * s)
        a, pt = arm(fl)
        frames_arm.append(a)
        frames_tool.append(_pts([pt, (pt[0], pt[1] + tool_len)]))
    body.append(f'<polyline points="{frames_arm[0]}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">'
                f'<animate attributeName="points" values="{";".join(frames_arm)}" dur="{dur}s" repeatCount="indefinite"/></polyline>')
    body.append(f'<polyline points="{frames_tool[0]}" fill="none" stroke="{ACCENT}" stroke-width="5" stroke-linecap="round" opacity="0">'
                f'<animate attributeName="points" values="{";".join(frames_tool)}" dur="{dur}s" repeatCount="indefinite"/>{_show(0.5, 1.0, dur)}</polyline>')
    body.append(f'<g opacity="0">{_text(ox + 10, 345, "ToolNo = 0: the flange goes to T", 12, ACCENT, weight="600")}{_show(0.0, 0.5, dur)}</g>')
    body.append(f'<g opacity="0">{_text(ox + 10, 345, "ToolNo = 1 (gripper): its tip goes to T", 12, ACCENT, weight="600")}{_show(0.5, 1.0, dur)}</g>')
    body.append(_text(20, h - 16, "Teach and move with the same ToolNo and FrameNo; reading blocks with -1 report the ones the robot uses now.", 11, MUTED))
    return card(W, h, "".join(body), "Tool and frame")


# ------------------------------------------------------------------ cb_arm_config


def cb_arm_config() -> str:
    """One Cartesian target, two arm configurations; a joint turned by 360 degrees."""
    dur = 10.0
    h = 380
    body = [_text(20, 28, "Configuration and turn number: what X, Y, Z, Rx, Ry, Rz alone do not tell", 14, INK, weight="600")]
    # ---- left: elbow up / elbow down
    body.append(f'<rect x="20" y="44" width="400" height="290" rx="6" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(30, 62, "Same TCP position, two arm poses", 12, INK, weight="600"))
    base = (110.0, 250.0)
    l1, l2 = 130.0, 130.0
    T = (280.0, 140.0)
    rel = (T[0] - base[0], base[1] - T[1])
    up = _ik2(*rel, l1, l2, True)
    dn = _ik2(*rel, l1, l2, False)

    def pose(q: tuple[float, float]) -> str:
        e, t = _fk2(*q, l1, l2)
        return _pts([base, (base[0] + e[0], base[1] - e[1]), (base[0] + t[0], base[1] - t[1])])

    for q, lab in ((up, "Elbow UP"), (dn, "Elbow DOWN")):
        e, _ = _fk2(*q, l1, l2)
        body.append(f'<polyline points="{pose(q)}" fill="none" stroke="{MUTED}" stroke-width="5" stroke-linecap="round" opacity="0.30"/>')
        body.append(_text(base[0] + e[0] + (8 if lab == "Elbow DOWN" else -8), base[1] - e[1] + (18 if lab == "Elbow DOWN" else -8), lab, 11, MUTED,
                          "start" if lab == "Elbow DOWN" else "end"))
    # joint interpolated change between the two (the TCP leaves T on the way)
    frames, tcp = [], []
    for i in range(101):
        f = i / 100
        if f < 0.30:
            s = 0.0
        elif f < 0.50:
            s = _trap_s((f - 0.30) / 0.20)
        elif f < 0.80:
            s = 1.0
        else:
            s = 1.0 - _trap_s((f - 0.80) / 0.20)
        q = (up[0] + (dn[0] - up[0]) * s, up[1] + (dn[1] - up[1]) * s)
        frames.append(pose(q))
        _, t = _fk2(*q, l1, l2)
        tcp.append((base[0] + t[0], base[1] - t[1]))
    body.append(f'<polyline points="{_pts(tcp[30:51])}" fill="none" stroke="{WARN}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    body.append(f'<polyline points="{frames[0]}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">'
                f'<animate attributeName="points" values="{";".join(frames)}" dur="{dur}s" repeatCount="indefinite"/></polyline>')
    body.append(f'<rect x="{base[0] - 20:.0f}" y="{base[1]:.0f}" width="40" height="{300 - base[1]:.0f}" fill="{MUTED}"/>')
    body.append(f'<circle cx="{T[0]}" cy="{T[1]}" r="6" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>' + _text(T[0] + 12, T[1] + 4, "target", 11, ACCENT))
    body.append(_text(30, 322, "Changing the pose means leaving the target (dashed).", 11, WARN))
    # ---- right: turn number
    ox = 440
    body.append(f'<rect x="{ox}" y="44" width="300" height="290" rx="6" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(ox + 10, 62, "Same orientation, J6 one turn further", 12, INK, weight="600"))
    c = (ox + 150.0, 185.0)
    r = 70.0
    body.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="{r}" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>')
    for deg in range(0, 360, 30):
        a = math.radians(deg)
        body.append(f'<line x1="{c[0] + (r - 8) * math.cos(a):.1f}" y1="{c[1] - (r - 8) * math.sin(a):.1f}" '
                    f'x2="{c[0] + r * math.cos(a):.1f}" y2="{c[1] - r * math.sin(a):.1f}" stroke="{MUTED}"/>')
    start_deg = 30.0
    # pointer turns from 30 deg to 390 deg and back; the angle display follows
    n = 100
    rot = []
    for i in range(n + 1):
        f = i / n
        if f < 0.25:
            s = 0.0
        elif f < 0.50:
            s = _trap_s((f - 0.25) / 0.25)
        elif f < 0.75:
            s = 1.0
        else:
            s = 1.0 - _trap_s((f - 0.75) / 0.25)
        rot.append(-(start_deg + 360.0 * s))  # SVG rotates clockwise
    body.append(f'<g><animateTransform attributeName="transform" type="rotate" values="{";".join(f"{v:.1f} {c[0]} {c[1]}" for v in rot)}" '
                f'dur="{dur}s" repeatCount="indefinite"/>'
                f'<line x1="{c[0]}" y1="{c[1]}" x2="{c[0] + r - 12}" y2="{c[1]}" stroke="{ACCENT}" stroke-width="5" stroke-linecap="round"/></g>')
    body.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="6" fill="{INK}"/>')
    body.append(f'<g opacity="0">{_text(c[0], c[1] + r + 26, "J6 = 30°", 13, INK, "middle", "600")}{_show(0.0, 0.25, dur)}</g>')
    body.append(f'<g opacity="0">{_text(c[0], c[1] + r + 26, "J6 = 390°", 13, ACCENT, "middle", "600")}{_show(0.50, 0.75, dur)}</g>')
    body.append(f'<g opacity="0">{_text(c[0], c[1] + r + 26, "turning ...", 13, MUTED, "middle")}{_show(0.25, 0.50, dur)}</g>')
    body.append(f'<g opacity="0">{_text(c[0], c[1] + r + 26, "turning back ...", 13, MUTED, "middle")}{_show(0.75, 1.0, dur)}</g>')
    body.append(_text(ox + 10, 300, "The tool points the same way; cables and", 11, MUTED))
    body.append(_text(ox + 10, 316, "hoses are wound up. TurnNumber tells them apart.", 11, MUTED))
    body.append(_text(20, h - 18, "ConfigMode / TurnMode: SAME keeps the current pose, FREE lets the robot choose, USE_CONFIG / USE_TURN_NUMBER uses the stored one.", 11, INK))
    return card(W, h, "".join(body), "Arm configuration")


# ------------------------------------------------------------------ cb_command_states


def cb_command_states() -> str:
    """Life of a motion command: states reported by the robot controller and the block outputs."""
    dur = 12.0
    h = 400
    body = [_text(20, 28, "A motion command from the rising edge of Execute to Done - and the outputs of its block", 14, INK, weight="600")]
    nodes = {
        "CREATED": (120, 110, "sent, no answer yet"),
        "BUFFERED": (270, 110, "in the robot's buffer"),
        "ACTIVE": (420, 110, "the robot moves on it"),
        "INTERRUPTED": (420, 230, "paused on the path"),
        "DONE": (600, 110, "target reached"),
        "ABORTED": (600, 210, "replaced or stopped"),
        "ERROR": (270, 230, "refused or failed"),
    }
    bw, bh = 120, 40
    for name, (x, y, note) in nodes.items():
        color = WARN if name in ("ABORTED", "ERROR") else ACCENT2 if name == "DONE" else ACCENT
        body.append(f'<rect x="{x - bw / 2}" y="{y - bh / 2}" width="{bw}" height="{bh}" rx="8" fill="{WHITE}" stroke="{color}" stroke-width="2"/>')
        body.append(_text(x, y + 5, name, 12, INK, "middle", "600"))
        body.append(_text(x, y + bh / 2 + 14, note, 10, MUTED, "middle"))

    def arrow(a: Pt, b: Pt, label: str = "", dy: float = -6, color: str = MUTED, dash: bool = False) -> str:
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        hx, hy = b[0] - 9 * math.cos(ang), b[1] - 9 * math.sin(ang)
        px, py = -math.sin(ang) * 4, math.cos(ang) * 4
        d = ' stroke-dasharray="4 3"' if dash else ""
        s = (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{color}" stroke-width="1.5"{d}/>'
             f'<polygon points="{b[0]:.1f},{b[1]:.1f} {hx + px:.1f},{hy + py:.1f} {hx - px:.1f},{hy - py:.1f}" fill="{color}"/>')
        if label:
            s += _text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, label, 10, color, "middle")
        return s

    body.append(_text(14, 84, "Execute ↑", 11, ACCENT, weight="600"))
    body.append(arrow((18, 110), (120 - bw / 2, 110)))
    body.append(arrow((120 + bw / 2, 110), (270 - bw / 2, 110)))
    body.append(arrow((270 + bw / 2, 110), (420 - bw / 2, 110)))
    body.append(arrow((420 + bw / 2, 110), (600 - bw / 2, 110)))
    body.append(arrow((405, 130), (405, 210)))
    body.append(_text(399, 174, "GroupInterrupt", 10, MUTED, "end"))
    body.append(arrow((435, 210), (435, 130)))
    body.append(_text(441, 174, "GroupContinue", 10, MUTED))
    body.append(arrow((420 + bw / 2, 124), (600 - bw / 2, 200), "", 0, WARN, True))
    body.append(_text(512, 150, "ABORT / GroupStop", 10, WARN))
    body.append(arrow((270, 130), (270, 210), "", 0, WARN, True))
    body.append(arrow((150, 130), (270 - bw / 2, 222), "", 0, WARN, True))
    # token along CREATED -> BUFFERED -> ACTIVE -> INTERRUPTED -> ACTIVE -> DONE
    stops = [("CREATED", 0.04), ("BUFFERED", 0.16), ("ACTIVE", 0.30), ("INTERRUPTED", 0.48), ("ACTIVE", 0.64), ("DONE", 0.80)]
    xs, ys, kt = [], [], []
    prev = None
    for name, t in stops:
        x, y, _ = nodes[name]
        if prev is not None:
            xs.append(prev[0])
            ys.append(prev[1])
            kt.append(t - 0.04)
        xs.append(x)
        ys.append(y - 28)
        kt.append(t)
        prev = (x, y - 28)
    xs = [nodes["CREATED"][0]] + xs + [nodes["DONE"][0]]
    ys = [nodes["CREATED"][1] - 28] + ys + [nodes["DONE"][1] - 28]
    kt = [0.0] + kt + [1.0]
    body.append(f'<circle r="7" fill="{WARN}" cx="{xs[0]}" cy="{ys[0]}">'
                f'<animate attributeName="cx" values="{";".join(f"{v:.0f}" for v in xs)}" keyTimes="{";".join(f"{v:.3f}" for v in kt)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="cy" values="{";".join(f"{v:.0f}" for v in ys)}" keyTimes="{";".join(f"{v:.3f}" for v in kt)}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    # output lamps
    lamps = [
        ("Busy", [(0.04, 0.80)]),
        ("CommandBuffered", [(0.16, 0.92)]),
        ("Active", [(0.30, 0.48), (0.64, 0.80)]),
        ("CommandInterrupted", [(0.48, 0.64)]),
        ("Done", [(0.80, 0.92)]),
    ]
    lx, ly = 40, 300
    body.append(_text(lx - 20, ly - 12, "Outputs of the block", 12, INK, weight="600"))
    body.append(_text(lx + 560, ly - 12, "Execute ↓ at 92 %: all reset", 11, MUTED, "end"))
    for k, (name, spans) in enumerate(lamps):
        x = lx + k * 140
        body.append(f'<circle cx="{x}" cy="{ly + 12}" r="9" fill="{WHITE}" stroke="{INK}" stroke-width="1.5"/>')
        for a, b in spans:
            body.append(f'<circle cx="{x}" cy="{ly + 12}" r="7" fill="{ACCENT2}" opacity="0">{_show(a, b, dur)}</circle>')
        body.append(_text(x + 14, ly + 16, name, 11))
    body.append(_text(20, ly + 52, "Only one of Active, CommandInterrupted, Done, CommandAborted and Error is TRUE at a time.", 11, MUTED))
    body.append(_text(20, ly + 68, "CommandBuffered stays TRUE once set, until Execute falls. Blocks that do not move skip ACTIVE.", 11, MUTED))
    body.append(f'<line x1="20" y1="383" x2="740" y2="383" stroke="{LINE}" stroke-width="3"/>')
    body.append(_cursor(20, 740, 377, 389, dur))
    return card(W, h, "".join(body), "Command states")


# ------------------------------------------------------------------ cb_step_mode


def cb_step_mode() -> str:
    """StepMode EXACT_STOP and BLENDING: where the robot waits for the next rising edge of ManualStep."""
    dur = 12.0
    h = 470
    body = [_text(20, 28, "T1/T2 External with StepMode: one rising edge of ManualStep releases the robot to the next stop", 14, INK, weight="600")]
    releases = [0.04, 0.34, 0.64]  # rising edges of ManualStep (fractions of the loop)
    move = 0.22  # duration of one step
    pw = 350

    def panel(ox: float, title: str, blended: bool, color: str) -> tuple[str, list[Pt]]:
        p = [(ox + 30.0, 210.0), (ox + 120.0, 90.0), (ox + 220.0, 210.0), (ox + pw - 30.0, 90.0)]
        s = [f'<rect x="{ox}" y="44" width="{pw}" height="200" rx="6" fill="{FILL}" stroke="{LINE}"/>', _text(ox + 10, 62, title, 12, INK, weight="600"),
             f'<polyline points="{_pts(p)}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4 4"/>']
        if blended:
            r = 34.0
            a1, b1 = _toward(p[0], p[1], r), _toward(p[2], p[1], r)
            a2, b2 = _toward(p[1], p[2], r), _toward(p[3], p[2], r)
            c1, c2 = _bezier(a1, p[1], b1), _bezier(a2, p[2], b2)
            path = [p[0], *c1, *c2, p[3]]
            # stops where the active segment changes: middle of each blend
            m1, m2 = c1[len(c1) // 2], c2[len(c2) // 2]
            pieces = [[p[0], *c1[: len(c1) // 2 + 1]], [*c1[len(c1) // 2:], *c2[: len(c2) // 2 + 1]], [*c2[len(c2) // 2:], p[3]]]
            waits = [m1, m2]
        else:
            path = p
            pieces = [[p[0], p[1]], [p[1], p[2]], [p[2], p[3]]]
            waits = [p[1], p[2]]
        s.append(f'<polyline points="{_pts(path)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        for k, q in enumerate(p):
            s.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="4" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>')
            s.append(_text(q[0] - 6, q[1] + (18 if q[1] > 150 else -10), f"P{k}", 11))
        for q in waits:
            s.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="9" fill="none" stroke="{WARN}" stroke-width="2"/>')
        frames = []
        for i in range(241):
            f = i / 240
            pos = pieces[0][0]
            for k, r0 in enumerate(releases):
                if f >= r0:
                    u = min(1.0, (f - r0) / move)
                    pos = _resample(pieces[k], _trap_s(u, 0.3))
            frames.append(pos)
        s.append(_moving_dot(frames, dur, color, 7))
        return "".join(s), waits

    s1, _ = panel(20, "StepMode EXACT_STOP: stops at every target", False, ACCENT)
    s2, _ = panel(390, "StepMode BLENDING: stops where the next segment begins", True, ACCENT2)
    body += [s1, s2]
    body.append(_text(20, 238 + 22, "red circle = the robot waits here (the block of the next motion shows CommandInterrupted or CommandBuffered)", 11, WARN))
    # signal lanes
    x0, gw = 150, 580

    def digital(y: float, label: str, spans: list[tuple[float, float]], color: str) -> str:
        pts = []
        level = None
        for t in sorted({0.0, 1.0, *[a for a, _ in spans], *[b for _, b in spans]}):
            new = y if any(a <= t < b for a, b in spans) else y + 18
            x = x0 + gw * t
            if level is not None:
                pts.append((x, level))
            pts.append((x, new))
            level = new
        return _text(20, y + 14, label, 12) + f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="2"/>'

    body.append(digital(285, "enabling switch", [(0.0, 1.01)], INK))
    body.append(digital(320, "HoldToRun", [(0.0, 1.01)], INK))
    body.append(digital(355, "ManualStep", [(r, r + 0.05) for r in releases], ACCENT))

    def vel(y: float, label: str, color: str) -> str:
        n = 240
        pts = []
        for i in range(n + 1):
            f = i / n
            v = 0.0
            for r0 in releases:
                if r0 <= f <= r0 + move:
                    u = (f - r0) / move
                    v = min(1.0, u / 0.3, (1 - u) / 0.3)
            pts.append((x0 + gw * f, y + 26 - 24 * v))
        return _text(20, y + 18, label, 12) + f'<polyline points="{_pts(pts)}" fill="{FILL}" stroke="{color}" stroke-width="2"/>'

    body.append(vel(385, "velocity", ACCENT))
    body.append(_text(20, 448, "Between the steps the robot stands. GroupContinue is not allowed in these modes (16#8C10).", 11, MUTED))
    body.append(_cursor(x0, x0 + gw, 280, 415, dur))
    return card(W, h, "".join(body), "StepMode")
