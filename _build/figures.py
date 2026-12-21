"""Drawings and animations of the wiki (one function per figure, used as {{figure NAME}}).

The animations use SVG/SMIL (``<animate>``); they run when the SVG is shown as an image, also in
the GitHub wiki. Robot motions are computed, not sketched: a planar two-link arm, joint or
Cartesian interpolation, trapezoidal velocity profile.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

DUR = 6.0  # seconds per animation loop
STEPS = 60


def _profile(tau: float, ramp: float = 0.25) -> float:
    """Normalized distance s(t) of a trapezoidal velocity profile (t, s in 0..1)."""
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return 0.5 * vmax / ramp * tau * tau
    if tau < 1.0 - ramp:
        return 0.5 * vmax * ramp + vmax * (tau - ramp)
    r = 1.0 - tau
    return 1.0 - 0.5 * vmax / ramp * r * r


def _velocity(tau: float, ramp: float = 0.25) -> float:
    vmax = 1.0 / (1.0 - ramp)
    if tau < ramp:
        return vmax * tau / ramp
    if tau < 1.0 - ramp:
        return vmax
    return vmax * (1.0 - tau) / ramp


L1, L2 = 1.0, 0.8


def _ik(x: float, y: float) -> tuple[float, float]:
    """Joint angles of the planar arm for the TCP (x, y), elbow up."""
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    q2 = -math.acos(max(-1.0, min(1.0, c2)))
    q1 = math.atan2(y, x) - math.atan2(L2 * math.sin(q2), L1 + L2 * math.cos(q2))
    return q1, q2


def _fk(q1: float, q2: float) -> tuple[tuple[float, float], tuple[float, float]]:
    ex, ey = L1 * math.cos(q1), L1 * math.sin(q1)
    return (ex, ey), (ex + L2 * math.cos(q1 + q2), ey + L2 * math.sin(q1 + q2))


def _arm_panel(ox: float, oy: float, scale: float, title: str, poses: list[tuple[float, float]], color: str) -> str:
    """Arm animated through ``poses`` (joint angles), with the path of the TCP."""

    def pt(x: float, y: float) -> str:
        return f"{ox + x * scale:.1f},{oy - y * scale:.1f}"

    frames = []
    trail = []
    for q in poses:
        e, t = _fk(*q)
        frames.append(f"{pt(0, 0)} {pt(*e)} {pt(*t)}")
        trail.append(pt(*t))
    s = [
        f'<text x="{ox - 0.2 * scale:.0f}" y="{oy - 1.95 * scale:.0f}" font-size="13" font-weight="600" fill="{INK}">{escape(title)}</text>',
        f'<rect x="{ox - 14:.0f}" y="{oy:.0f}" width="28" height="10" fill="{MUTED}"/>',
        f'<polyline points="{" ".join(trail)}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="5 4" opacity="0.55"/>',
    ]
    # TCP path drawn while moving
    total = len(trail)
    s.append(
        f'<polyline points="{" ".join(trail)}" fill="none" stroke="{color}" stroke-width="3" '
        f'stroke-dasharray="2000" stroke-dashoffset="2000">'
        f'<animate attributeName="stroke-dashoffset" values="2000;0;0" keyTimes="0;0.75;1" dur="{DUR}s" repeatCount="indefinite"/></polyline>'
    )
    hold = [frames[-1]] * (total // 3)
    values = ";".join(frames + hold)
    s.append(
        f'<polyline points="{frames[0]}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">'
        f'<animate attributeName="points" values="{values}" dur="{DUR}s" repeatCount="indefinite"/></polyline>'
    )
    p1 = trail[0].split(",")
    p2 = trail[-1].split(",")
    for label, p in (("start", p1), ("target", p2)):
        s.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="5" fill="{CARD_BG}" stroke="{INK}" stroke-width="2"/>')
        s.append(f'<text x="{float(p[0]) + 8:.0f}" y="{float(p[1]) - 8:.0f}" font-size="12" fill="{INK}">{label}</text>')
    return "".join(s)


CARD_BG = "#ffffff"


def linear_vs_joint() -> str:
    """The same start and target: linear (Cartesian) and joint-interpolated motion."""
    start, target = (1.45, 0.45), (0.35, 1.45)
    q_start, q_target = _ik(*start), _ik(*target)
    lin, joint = [], []
    for i in range(STEPS + 1):
        s = _profile(i / STEPS)
        lin.append(_ik(start[0] + (target[0] - start[0]) * s, start[1] + (target[1] - start[1]) * s))
        joint.append((q_start[0] + (q_target[0] - q_start[0]) * s, q_start[1] + (q_target[1] - q_start[1]) * s))
    scale = 120
    w, h = 760, 440
    body = [
        _arm_panel(90, 270, scale, "Linear: MoveLinearAbsolute", lin, ACCENT),
        _arm_panel(460, 270, scale, "Joint interpolated: MoveDirectAbsolute", joint, ACCENT2),
    ]
    # velocity profile with a cursor
    gx, gy, gw, gh = 90, 320, 600, 80
    pts = " ".join(f"{gx + gw * i / 100:.1f},{gy + gh - gh * 0.75 * _velocity(i / 100):.1f}" for i in range(101))
    body += [
        f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<polyline points="{pts}" fill="{FILL}" stroke="{INK}" stroke-width="1.6"/>',
        f'<text x="{gx - 8}" y="{gy + 12}" text-anchor="end" font-size="11" fill="{MUTED}">v</text>',
        f'<text x="{gx + gw}" y="{gy + gh + 16}" text-anchor="end" font-size="11" fill="{MUTED}">t</text>',
        f'<text x="{gx + 8}" y="{gy + 12}" font-size="11" fill="{MUTED}">velocity of the motion: accelerate, constant, decelerate</text>',
        f'<line x1="{gx}" y1="{gy - 4}" x2="{gx}" y2="{gy + gh}" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="x1" values="{gx};{gx + gw};{gx + gw}" keyTimes="0;0.75;1" dur="{DUR}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{gx};{gx + gw};{gx + gw}" keyTimes="0;0.75;1" dur="{DUR}s" repeatCount="indefinite"/></line>',
    ]
    return card(w, h, "".join(body), "Linear and joint-interpolated motion")


def _keyed(n: int) -> str:
    return ";".join(f"{0.75 * i / n:.4f}" for i in range(n + 1)) + ";1"


def command_flow() -> str:
    """PLC and RC: command telegram, acknowledgement, execution, done."""
    w, h = 720, 300
    xp, xr = 150, 570
    s = [
        f'<rect x="{xp - 90}" y="20" width="180" height="40" rx="6" fill="{FILL}" stroke="{ACCENT}"/>',
        f'<text x="{xp}" y="45" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">PLC / Python / C++ (client)</text>',
        f'<rect x="{xr - 90}" y="20" width="180" height="40" rx="6" fill="{FILL}" stroke="{ACCENT2}"/>',
        f'<text x="{xr}" y="45" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">Robot controller (server)</text>',
        f'<line x1="{xp}" y1="60" x2="{xp}" y2="{h - 16}" stroke="{LINE}" stroke-width="2"/>',
        f'<line x1="{xr}" y1="60" x2="{xr}" y2="{h - 16}" stroke="{LINE}" stroke-width="2"/>',
    ]
    msgs = [
        (90, "→", "command: type, parameters, sequence number", ACCENT),
        (140, "←", "response: command buffered (CommandBuffered)", ACCENT2),
        (190, "←", "response: active / progress (Active)", ACCENT2),
        (240, "←", "response: done or error (Done / Error, ErrorID)", ACCENT2),
    ]
    for i, (y, d, text, color) in enumerate(msgs):
        x1, x2 = (xp, xr) if d == "→" else (xr, xp)
        s.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="2" marker-end="url(#arrow{i})"/>')
        s.append(
            f'<defs><marker id="arrow{i}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">'
            f'<path d="M0,0 L10,4 L0,8 Z" fill="{color}"/></marker></defs>'
        )
        s.append(f'<text x="{(xp + xr) / 2}" y="{y - 7}" text-anchor="middle" font-size="12" fill="{INK}">{escape(text)}</text>')
        begin = i * 1.2
        s.append(
            f'<circle r="6" fill="{color}" opacity="0"><animate attributeName="cx" values="{x1};{x2}" dur="1s" begin="{begin}s;anim{i}.end+3.8s" id="anim{i}"/>'
            f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.9;1" dur="1s" begin="{begin}s;anim{i}.end+3.8s"/>'
            f'<set attributeName="cy" to="{y}"/></circle>'
        )
    return card(w, h, "".join(s), "Command and responses")


def _bezier(p0: tuple[float, float], c: tuple[float, float], p1: tuple[float, float], n: int = 24) -> list[tuple[float, float]]:
    return [
        (
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1],
        )
        for t in (i / n for i in range(n + 1))
    ]


def _resample(path: list[tuple[float, float]], s: float) -> tuple[float, float]:
    """Point at the normalized arc length s (0..1) of a polyline."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = s * sum(seg)
    for (a, b), L in zip(zip(path, path[1:]), seg):
        if d <= L:
            t = d / L if L else 0.0
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d -= L
    return path[-1]


def blending() -> str:
    """Two buffered linear motions P1 -> P2 -> P3: exact stop and blended corner, with the speed."""
    w, h = 760, 430
    p1, p2, p3 = (70.0, 270.0), (310.0, 100.0), (570.0, 270.0)
    radius = 80.0

    def toward(a: tuple[float, float], b: tuple[float, float], d: float) -> tuple[float, float]:
        L = math.dist(a, b)
        return (b[0] + (a[0] - b[0]) * d / L, b[1] + (a[1] - b[1]) * d / L)

    s_in, s_out = toward(p1, p2, radius), toward(p3, p2, radius)
    blended = [p1, s_in, *_bezier(s_in, p2, s_out)[1:-1], s_out, p3]

    # time behavior: exact stop = two complete motions (each accelerates and stops),
    # blended = one continuous motion over the whole path (the robot does not stop at P2)
    n = 120
    t_exact, t_blend = 0.80, 0.62  # share of the animation loop
    ex_frames, bl_frames, v_ex, v_bl = [], [], [], []
    for i in range(n + 1):
        t = i / n
        if t <= t_exact:
            u = t / t_exact
            seg, tau = (0, u * 2) if u < 0.5 else (1, u * 2 - 1)
            a, b = (p1, p2) if seg == 0 else (p2, p3)
            k = _profile(tau)
            ex_frames.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
            v_ex.append(_velocity(tau))
        else:
            ex_frames.append(p3)
            v_ex.append(0.0)
        if t <= t_blend:
            tau = t / t_blend
            bl_frames.append(_resample(blended, _profile(tau, 0.18)))
            v_bl.append(_velocity(tau, 0.18) * 2 * t_exact / (2 * t_blend) * 0.78)
        else:
            bl_frames.append(p3)
            v_bl.append(0.0)

    def pts(path: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in path)

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Two buffered motions P1 → P2 → P3</text>',
        f'<circle cx="{p2[0]}" cy="{p2[1]}" r="{radius}" fill="none" stroke="{MUTED}" stroke-dasharray="3 4"/>',
        f'<text x="{p2[0] + radius + 6:.0f}" y="{p2[1] - 30:.0f}" font-size="11" fill="{MUTED}">blending zone</text>',
        f'<text x="{p2[0] + radius + 6:.0f}" y="{p2[1] - 16:.0f}" font-size="11" fill="{MUTED}">(radius = BlendingParameter)</text>',
        f'<polyline points="{pts([p1, p2, p3])}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>',
        f'<polyline points="{pts(blended)}" fill="none" stroke="{ACCENT2}" stroke-width="2.5"/>',
    ]
    for label, p in (("P1", p1), ("P2", p2), ("P3", p3)):
        body.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="5" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
        ly = p[1] - 12 if label == "P2" else p[1] + 22
        body.append(f'<text x="{p[0] - 8}" y="{ly}" font-size="12" fill="{INK}">{label}</text>')
    for frames, color in ((ex_frames, ACCENT), (bl_frames, ACCENT2)):
        xs = ";".join(f"{x:.1f}" for x, _ in frames)
        ys = ";".join(f"{y:.1f}" for _, y in frames)
        body.append(
            f'<circle r="8" fill="{color}" opacity="0.9"><animate attributeName="cx" values="{xs}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{ys}" dur="{DUR}s" repeatCount="indefinite"/></circle>'
        )
    gx, gy, gw, gh = 70, 330, 620, 70
    vmax = max(v_ex + v_bl)
    for v, color in ((v_ex, ACCENT), (v_bl, ACCENT2)):
        line = " ".join(f"{gx + gw * i / n:.1f},{gy + gh - gh * 0.9 * vi / vmax:.1f}" for i, vi in enumerate(v))
        body.append(f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2"/>')
    body += [
        f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<text x="{gx - 8}" y="{gy + 10}" text-anchor="end" font-size="11" fill="{MUTED}">v</text>',
        f'<text x="{gx + gw}" y="{gy + gh + 16}" text-anchor="end" font-size="11" fill="{MUTED}">t</text>',
        f'<rect x="{gx}" y="{gy - 24}" width="14" height="4" fill="{ACCENT}"/><text x="{gx + 20}" y="{gy - 18}" font-size="11" fill="{INK}">EXACT_STOP: stops at P2</text>',
        f'<rect x="{gx + 200}" y="{gy - 24}" width="14" height="4" fill="{ACCENT2}"/><text x="{gx + 220}" y="{gy - 18}" font-size="11" fill="{INK}">blended (e.g. CORNER_DISTANCE): no stop, shorter cycle time</text>',
        f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="x1" from="{gx}" to="{gx + gw}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{gx}" to="{gx + gw}" dur="{DUR}s" repeatCount="indefinite"/></line>',
    ]
    return card(w, h, "".join(body), "Exact stop and blending")


def _lane(x0: float, y0: float, w: float, h: float, profile: list[float], color: str, label: str, events: list[tuple[float, str]]) -> str:
    """Velocity over time (profile values 0..1, equidistant) with an animated cursor and events."""
    n = len(profile) - 1
    pts = " ".join(f"{x0 + w * i / n:.1f},{y0 + h - h * 0.85 * v:.1f}" for i, v in enumerate(profile))
    s = [
        f'<text x="{x0}" y="{y0 - 8}" font-size="13" font-weight="600" fill="{INK}">{escape(label)}</text>',
        f'<line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="{MUTED}"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{MUTED}"/>',
        f'<text x="{x0 - 6}" y="{y0 + 10}" text-anchor="end" font-size="11" fill="{MUTED}">v</text>',
        f'<text x="{x0 + w}" y="{y0 + h + 14}" text-anchor="end" font-size="11" fill="{MUTED}">t</text>',
        f'<polyline points="{pts}" fill="{FILL}" stroke="{color}" stroke-width="2"/>',
    ]
    for k, (at, text) in enumerate(events):
        x = x0 + w * at
        s.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0 + h + 4 + (k % 2) * 13}" stroke="{WARN}" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{x + 3:.1f}" y="{y0 + h + 14 + (k % 2) * 13}" font-size="11" fill="{WARN}">{escape(text)}</text>')
    s.append(
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="x1" from="{x0}" to="{x0 + w}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{x0}" to="{x0 + w}" dur="{DUR}s" repeatCount="indefinite"/></line>'
    )
    return "".join(s)


def _ramp_profile(segments: list[tuple[float, float, float]], n: int = 200) -> list[float]:
    """Piecewise linear velocity: (t_start, t_end, v_end) with v starting at the previous end."""
    out = []
    for i in range(n + 1):
        t = i / n
        v = 0.0
        prev_t, prev_v = 0.0, 0.0
        for t0, t1, v1 in segments:
            if t0 <= t <= t1:
                v = prev_v + (v1 - prev_v) * ((t - t0) / (t1 - t0) if t1 > t0 else 1)
                break
            prev_t, prev_v = t1, v1
            v = v1 if t > t1 else v
        out.append(max(0.0, v))
    return out


def interrupt_and_stop() -> str:
    """Velocity of a motion with GroupInterrupt + GroupContinue, and with GroupStop."""
    w, h = 760, 330
    interrupt = _ramp_profile([(0.0, 0.08, 1.0), (0.08, 0.30, 1.0), (0.30, 0.38, 0.0), (0.38, 0.55, 0.0), (0.55, 0.63, 1.0), (0.63, 0.82, 1.0), (0.82, 0.90, 0.0), (0.90, 1.0, 0.0)])
    stop = _ramp_profile([(0.0, 0.08, 1.0), (0.08, 0.30, 1.0), (0.30, 0.38, 0.0), (0.38, 1.0, 0.0)])
    body = [
        _lane(60, 40, 660, 90, interrupt, ACCENT, "GroupInterrupt, then GroupContinue: the motion is completed",
              [(0.30, "GroupInterrupt"), (0.55, "GroupContinue"), (0.90, "Done")]),
        _lane(60, 200, 660, 90, stop, WARN, "GroupStop: the motion and all buffered motions are discarded",
              [(0.30, "GroupStop"), (0.38, "CommandAborted, buffer empty")]),
    ]
    return card(w, h, "".join(body), "GroupInterrupt and GroupStop")


def telegram_layout() -> str:
    """Parts of one SRCI telegram (frame) in both directions."""
    w, h = 760, 290
    parts = [
        ("Header", 0.22, ACCENT, "every cycle: version,\nLifeSign, FastStop,\ntelegram numbers,\nstate, status word"),
        ("Optional cyclic data", 0.22, "#8250df", "chosen at start-up:\npositions, forces,\nsubprogram data"),
        ("Acyclic part", 0.46, ACCENT2, "sequence header and fragments of\ncommands and responses\n(acknowledged by the other side)"),
        ("Footer", 0.10, ACCENT, "LifeSign\n(copy)"),
    ]
    x0, y0, bw = 30, 70, 700
    s = [f'<text x="30" y="34" font-size="14" font-weight="600" fill="{INK}">One telegram (= one frame, e.g. 256 bytes), sent in every cycle in both directions</text>']
    x = x0
    for name, frac, color, note in parts:
        ww = bw * frac
        s.append(f'<rect x="{x:.0f}" y="{y0}" width="{ww - 4:.0f}" height="44" rx="5" fill="{FILL}" stroke="{color}" stroke-width="2"/>')
        s.append(f'<text x="{x + ww / 2 - 2:.0f}" y="{y0 + 27}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{escape(name)}</text>')
        for i, line in enumerate(note.split("\n")):
            s.append(f'<text x="{x + 4:.0f}" y="{y0 + 66 + i * 15}" font-size="11" fill="{MUTED}">{escape(line)}</text>')
        x += ww
    # fragments
    fy = y0 + 150
    fx = x0 + bw * 0.44
    s.append(f'<text x="{x0}" y="{fy + 18}" font-size="12" fill="{INK}">A long command does not fit into one telegram:</text>')
    for i in range(4):
        s.append(f'<rect x="{fx + i * 80:.0f}" y="{fy}" width="74" height="26" rx="4" fill="#ffffff" stroke="{ACCENT2}"/>')
        s.append(f'<text x="{fx + i * 80 + 37:.0f}" y="{fy + 17}" text-anchor="middle" font-size="11" fill="{INK}">fragment {i + 1}</text>')
    s.append(f'<text x="{fx}" y="{fy + 46}" font-size="11" fill="{MUTED}">sent in consecutive cycles, put together again by the receiver</text>')
    return card(w, h, "".join(s), "Telegram layout")


def aborting_modes() -> str:
    """Velocity of two motion commands: buffered, aborting, buffered with blending."""
    w, h = 760, 480
    buffered = _ramp_profile([(0.0, 0.08, 0.8), (0.08, 0.30, 0.8), (0.30, 0.38, 0.0), (0.38, 0.40, 0.0),
                              (0.40, 0.48, 1.0), (0.48, 0.80, 1.0), (0.80, 0.88, 0.0), (0.88, 1.0, 0.0)])
    abort = _ramp_profile([(0.0, 0.08, 0.8), (0.08, 0.22, 0.8), (0.22, 0.28, 1.0), (0.28, 0.60, 1.0),
                           (0.60, 0.68, 0.0), (0.68, 1.0, 0.0)])
    blended = _ramp_profile([(0.0, 0.08, 0.8), (0.08, 0.30, 0.8), (0.30, 0.34, 0.55), (0.34, 0.40, 1.0),
                             (0.40, 0.70, 1.0), (0.70, 0.78, 0.0), (0.78, 1.0, 0.0)])
    body = [
        _lane(60, 40, 660, 90, buffered, ACCENT, "AbortingMode BUFFER, EXACT_STOP: motion 2 starts when motion 1 stands",
              [(0.30, "motion 1 brakes"), (0.40, "motion 2 starts")]),
        _lane(60, 190, 660, 90, abort, WARN, "AbortingMode ABORT: motion 2 takes over at once, motion 1 is aborted",
              [(0.22, "motion 2 started: motion 1 CommandAborted")]),
        _lane(60, 340, 660, 90, blended, ACCENT, "AbortingMode BUFFER with blending: no stop between the motions",
              [(0.30, "blending zone: motion 2 takes over")]),
    ]
    return card(w, h, "".join(body), "BUFFER and ABORT")



# ------------------------------------------------------------------ animations of the guides


def _discrete_show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _path_frames(stops: list[tuple[str, tuple[float, float], float, str, str]], n: int) -> tuple[list[tuple[float, float]], list[tuple[float, float, str, str]]]:
    """Positions per frame for a list of (name, point, duration, step text, block) and the steps with their times.

    The first entry is the start point (duration = dwell at the start); every further entry is a motion
    to its point with a trapezoidal profile, or a dwell when the point does not change."""
    total = sum(d for _, _, d, _, _ in stops)
    frames, steps = [], []
    t = 0.0
    for i, (_, p, d, text, block) in enumerate(stops):
        steps.append((t / total, (t + d) / total, text, block))
        t += d
    for k in range(n + 1):
        tt = k / n * total
        acc = 0.0
        pos = stops[0][1]
        for i, (_, p, d, _, _) in enumerate(stops):
            if tt <= acc + d or i == len(stops) - 1:
                prev = stops[i - 1][1] if i > 0 else p
                tau = 0.0 if d == 0 else min(1.0, max(0.0, (tt - acc) / d))
                s = _profile(tau, 0.3)
                pos = (prev[0] + (p[0] - prev[0]) * s, prev[1] + (p[1] - prev[1]) * s)
                break
            acc += d
        frames.append(pos)
    return frames, steps


def pick_and_place() -> str:
    """Side view of a pick and place cycle with the step of the program and the gripper output."""
    w, h = 760, 400
    dur = 14.0
    n = 280
    home, a_pick, pick = (380.0, 80.0), (150.0, 130.0), (150.0, 236.0)
    a_place, place = (610.0, 130.0), (610.0, 236.0)
    stops = [
        ("home", home, 1.0, "10  robot at home", "MC_MoveAxesAbsoluteFB"),
        ("above pick", a_pick, 1.6, "20  above the part", "MC_MoveDirectOffsetFB"),
        ("pick", pick, 1.2, "30  down to the part (linear)", "MC_MoveLinearAbsoluteFB"),
        ("grip", pick, 0.8, "40  close the gripper", "MC_WriteDigitalOutputsFB"),
        ("up", a_pick, 1.0, "50  up (linear)", "MC_MoveLinearRelativeFB"),
        ("above place", a_place, 1.8, "60  above the place position", "MC_MoveDirectOffsetFB"),
        ("place", place, 1.2, "70  down (linear)", "MC_MoveLinearAbsoluteFB"),
        ("release", place, 0.8, "80  open the gripper", "MC_WriteDigitalOutputsFB"),
        ("up", a_place, 1.0, "90  up (linear)", "MC_MoveLinearRelativeFB"),
        ("home", home, 1.6, "100 back home, next cycle", "MC_MoveAxesAbsoluteFB"),
    ]
    frames, steps = _path_frames(stops, n)
    t_grip = steps[3][1]
    t_release = steps[7][1]
    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Pick and place: one cycle of the step chain</text>',
        f'<rect x="20" y="300" width="720" height="6" fill="{MUTED}"/>',
        f'<rect x="95" y="262" width="110" height="38" fill="{FILL}" stroke="{MUTED}"/>',
        f'<text x="150" y="324" text-anchor="middle" font-size="12" fill="{MUTED}">pick station</text>',
        f'<rect x="555" y="262" width="110" height="38" fill="{FILL}" stroke="{MUTED}"/>',
        f'<text x="610" y="324" text-anchor="middle" font-size="12" fill="{MUTED}">place station</text>',
    ]
    # taught points
    for label, p in (("home", home), ("above pick", a_pick), ("pick", pick), ("above place", a_place), ("place", place)):
        body.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="3.5" fill="#ffffff" stroke="{MUTED}"/>')
        dx = 10 if p[0] < 600 else -10
        anchor = "start" if p[0] < 600 else "end"
        body.append(f'<text x="{p[0] + dx}" y="{p[1] - 6}" text-anchor="{anchor}" font-size="11" fill="{MUTED}">{label}</text>')
    # path of the TCP
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in frames)
    body.append(f'<polyline points="{path}" fill="none" stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="5 4" opacity="0.5"/>')
    # the part: at the pick station, carried, at the place station
    part_frames = []
    for k, (x, y) in enumerate(frames):
        t = k / n
        if t < t_grip:
            part_frames.append(pick)
        elif t < t_release:
            part_frames.append((x, y))
        else:
            part_frames.append(place)
    pv = ";".join(f"{x - pick[0]:.1f},{y - pick[1]:.1f}" for x, y in part_frames)
    body.append(
        f'<g><rect x="{pick[0] - 18}" y="{pick[1] + 6}" width="36" height="20" rx="3" fill="#bf8700" stroke="{INK}"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{pv}" dur="{dur}s" repeatCount="indefinite"/></g>'
    )
    # arm: two links from a fixed base to the flange above the gripper (elbow up), and the gripper
    gv = ";".join(f"{x:.1f},{y:.1f}" for x, y in frames)
    base = (380.0, 300.0)
    l1, l2 = 175.0, 160.0
    arm_frames = []
    for x, y in frames:
        fx, fy = x - base[0], base[1] - (y - 46)
        d = min(l1 + l2 - 1, math.hypot(fx, fy))
        c2 = (d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2)
        q2 = -math.acos(max(-1.0, min(1.0, c2)))
        q1 = math.atan2(fy, fx) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
        if fx < 0:  # mirror the elbow so that it stays above the arm on both sides
            q2 = -q2
            q1 = math.atan2(fy, fx) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
        ex, ey = base[0] + l1 * math.cos(q1), base[1] - l1 * math.sin(q1)
        arm_frames.append(f"{base[0]:.1f},{base[1]:.1f} {ex:.1f},{ey:.1f} {x:.1f},{y - 46:.1f}")
    body.append(f'<rect x="{base[0] - 22}" y="{base[1] - 14}" width="44" height="14" rx="3" fill="{MUTED}"/>')
    body.append(
        f'<polyline points="{arm_frames[0]}" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity="0.8">'
        f'<animate attributeName="points" values="{";".join(arm_frames)}" dur="{dur}s" repeatCount="indefinite"/></polyline>'
    )
    open_x, closed_x = 24, 19
    finger = (
        f'<animate attributeName="x" values="{{a}};{{b}};{{a}}" keyTimes="0;{steps[3][0] + (t_grip - steps[3][0]) * 0.5:.4f};{steps[7][0] + (t_release - steps[7][0]) * 0.5:.4f}" '
        f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    )
    body.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="{gv}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<rect x="-6" y="-46" width="12" height="26" fill="{INK}"/>'
        f'<rect x="-28" y="-22" width="56" height="10" rx="2" fill="{ACCENT}"/>'
        f'<rect x="-{open_x}" y="-12" width="5" height="22" fill="{ACCENT}">{finger.format(a=-open_x, b=-closed_x - 1)}</rect>'
        f'<rect x="{open_x - 5}" y="-12" width="5" height="22" fill="{ACCENT}">{finger.format(a=open_x - 5, b=closed_x - 4)}</rect>'
        f'</g>'
    )
    # step, block and gripper output
    bx, by = 20, 352
    body.append(f'<text x="{bx}" y="{by}" font-size="12" fill="{MUTED}">step</text>')
    body.append(f'<text x="{bx + 300}" y="{by}" font-size="12" fill="{MUTED}">block</text>')
    for t0, t1, text, block in steps:
        body.append(f'<text x="{bx}" y="{by + 20}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(text)}{_discrete_show(t0, t1, dur)}</text>')
        body.append(f'<text x="{bx + 300}" y="{by + 20}" font-size="13" fill="{ACCENT}" opacity="0">{escape(block)}{_discrete_show(t0, t1, dur)}</text>')
    lamp_on = steps[3][0] + (t_grip - steps[3][0]) * 0.5
    lamp_off = steps[7][0] + (t_release - steps[7][0]) * 0.5
    body.append(f'<text x="{bx + 590}" y="{by}" font-size="12" fill="{MUTED}">output 1 (gripper)</text>')
    body.append(
        f'<circle cx="{bx + 600}" cy="{by + 15}" r="8" stroke="{INK}">'
        f'<animate attributeName="fill" values="#ffffff;{ACCENT2};#ffffff" keyTimes="0;{lamp_on:.4f};{lamp_off:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    body.append(f'<text x="{bx + 614}" y="{by + 20}" font-size="12" fill="{INK}">closed = green</text>')
    return card(w, h, "".join(body), "Pick and place")



def secondary_sequence() -> str:
    """Top view: a motion is interrupted, the robot is jogged away, returns to the path and continues."""
    w, h = 760, 400
    dur = 14.0
    n = 280
    p_start, p_end = (90.0, 250.0), (640.0, 250.0)
    p_int = (300.0, 250.0)
    p_jog = (360.0, 120.0)
    stops = [
        ("start", p_start, 0.6, "MoveLinear active (primary sequence)", "primary"),
        ("interrupt", p_int, 2.4, "MoveLinear active (primary sequence)", "primary"),
        ("stand", p_int, 1.2, "GroupInterrupt: stopped on the path, queue kept", "primary"),
        ("jog", p_jog, 2.4, "GroupJog: moved away by hand", "secondary"),
        ("stand2", p_jog, 1.0, "robot off the path: GroupContinue would be refused", "secondary"),
        ("return", p_int, 2.2, "ReturnToPrimary: back to the interruption point", "secondary"),
        ("back", p_int, 1.0, "on the path again (InPrimaryPos)", "primary"),
        ("continue", p_end, 2.6, "GroupContinue: MoveLinear completes, then Done", "primary"),
        ("end", p_end, 0.6, "Done", "primary"),
    ]
    frames, steps = _path_frames([(a, b, c, d, e) for a, b, c, d, e in stops], n)
    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Interrupt, jog, return, continue – seen from above</text>',
        f'<line x1="{p_start[0]}" y1="{p_start[1]}" x2="{p_end[0]}" y2="{p_end[1]}" stroke="{ACCENT}" stroke-width="3"/>',
        f'<text x="{p_start[0]}" y="{p_start[1] + 24}" font-size="12" fill="{ACCENT}">path of the primary sequence (MoveLinear)</text>',
        f'<circle cx="{p_int[0]}" cy="{p_int[1]}" r="6" fill="#ffffff" stroke="{WARN}" stroke-width="2"/>',
        f'<text x="{p_int[0] - 10}" y="{p_int[1] + 42}" font-size="11" fill="{WARN}">interruption point</text>',
        f'<polyline points="{p_int[0]},{p_int[1]} {p_jog[0]},{p_jog[1]}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
        f'<text x="{p_jog[0] + 10}" y="{p_jog[1] - 8}" font-size="11" fill="{ACCENT2}">secondary sequence: jog and return</text>',
    ]
    for label, p in (("start", p_start), ("target", p_end)):
        body.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="5" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
        body.append(f'<text x="{p[0] - 14}" y="{p[1] - 12}" font-size="12" fill="{INK}">{label}</text>')
    xs = ";".join(f"{x:.1f}" for x, _ in frames)
    ys = ";".join(f"{y:.1f}" for _, y in frames)
    body.append(
        f'<circle r="11" fill="{INK}" opacity="0.85"><animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    # status lines
    bx, by = 20, 315
    body.append(f'<text x="{bx}" y="{by}" font-size="12" fill="{MUTED}">what happens</text>')
    body.append(f'<text x="{bx + 470}" y="{by}" font-size="12" fill="{MUTED}">active sequence</text>')
    body.append(f'<text x="{bx + 610}" y="{by}" font-size="12" fill="{MUTED}">InPrimaryPos</text>')
    for (t0, t1, text, seq), (_, _, _, _, _) in zip(steps, stops):
        body.append(f'<text x="{bx}" y="{by + 22}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(text)}{_discrete_show(t0, t1, dur)}</text>')
        color = ACCENT if seq == "primary" else ACCENT2
        body.append(f'<text x="{bx + 470}" y="{by + 22}" font-size="13" font-weight="600" fill="{color}" opacity="0">{seq}{_discrete_show(t0, t1, dur)}</text>')
    off0, off1 = steps[3][0], steps[6][0]
    body.append(
        f'<text x="{bx + 610}" y="{by + 22}" font-size="13" font-weight="600" fill="{ACCENT2}">TRUE'
        f'<animate attributeName="opacity" values="1;0;1" keyTimes="0;{off0:.4f};{off1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></text>'
    )
    body.append(
        f'<text x="{bx + 610}" y="{by + 22}" font-size="13" font-weight="600" fill="{WARN}" opacity="0">FALSE'
        f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{off0:.4f};{off1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></text>'
    )
    body.append(f'<text x="{bx}" y="{by + 60}" font-size="11" fill="{MUTED}">The commands of the primary sequence are kept while the secondary sequence is active; GroupContinue resumes them.</text>')
    return card(w, h, "".join(body), "Primary and secondary sequence")



def trigger_chain() -> str:
    """Motion -> trigger function -> action: the output switches exactly at 30 % of the path."""
    w, h = 760, 430
    dur = 10.0
    n = 200
    x0, x1, y = 70.0, 690.0, 80.0
    t_move0, t_move1 = 0.10, 0.80  # share of the loop for the motion
    frac = 0.30
    xs, t_fire = [], None
    for k in range(n + 1):
        t = k / n
        if t < t_move0:
            s = 0.0
        elif t > t_move1:
            s = 1.0
        else:
            s = _profile((t - t_move0) / (t_move1 - t_move0))
        if t_fire is None and s >= frac:
            t_fire = t
        xs.append(x0 + (x1 - x0) * s)
    # the PLC would see the point one round trip later (a few cycles)
    t_plc = t_fire + 0.045
    k_plc = int(t_plc * n)
    x_plc = xs[k_plc]
    x_trig = x0 + (x1 - x0) * frac
    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">A trigger switches an output at 30 % of the path – in the robot controller</text>',
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ACCENT}" stroke-width="3"/>',
        f'<line x1="{x_trig:.1f}" y1="{y - 18}" x2="{x_trig:.1f}" y2="{y + 18}" stroke="{ACCENT2}" stroke-width="2"/>',
        f'<text x="{x_trig - 4:.1f}" y="{y - 24}" text-anchor="middle" font-size="11" fill="{ACCENT2}">30 %: trigger</text>',
        f'<line x1="{x_plc:.1f}" y1="{y - 10}" x2="{x_plc:.1f}" y2="{y + 30}" stroke="{WARN}" stroke-width="2" stroke-dasharray="4 3"/>',
        f'<text x="{x_plc + 4:.1f}" y="{y + 44}" font-size="11" fill="{WARN}">a PLC program would switch here (one round trip later)</text>',
        f'<circle r="10" cy="{y}" fill="{INK}" opacity="0.85"><animate attributeName="cx" values="{";".join(f"{x:.1f}" for x in xs)}" dur="{dur}s" repeatCount="indefinite"/></circle>',
    ]
    boxes = [
        (40, "MoveLinearAbsolute", "EmitterID[0] = 3", "fires 3 when it becomes active", ACCENT),
        (280, "SetTriggerMotion", "ListenerID 3 → EmitterID[0] = 8", "watches the path of the motion", "#8250df"),
        (520, "WriteDigitalOutputs", "ListenerID 8, trigger once", "the action: output on", ACCENT2),
    ]
    by, bw, bh = 170, 200, 70
    for i, (bx, name, ids, note, color) in enumerate(boxes):
        body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{FILL}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<text x="{bx + 10}" y="{by + 22}" font-size="13" font-weight="600" fill="{INK}">{escape(name)}</text>')
        body.append(f'<text x="{bx + 10}" y="{by + 42}" font-size="12" fill="{color}">{escape(ids)}</text>')
        body.append(f'<text x="{bx + 10}" y="{by + 60}" font-size="11" fill="{MUTED}">{escape(note)}</text>')
        if i < 2:
            ax = bx + bw
            body.append(f'<line x1="{ax}" y1="{by + bh / 2}" x2="{ax + 38}" y2="{by + bh / 2}" stroke="{MUTED}" stroke-width="2"/>')
            body.append(f'<path d="M{ax + 38},{by + bh / 2 - 5} L{ax + 46},{by + bh / 2} L{ax + 38},{by + bh / 2 + 5} Z" fill="{MUTED}"/>')
    # highlights: motion active at t_move0, trigger fires at t_fire
    def flash(bx: float, t: float, color: str) -> str:
        return (
            f'<rect x="{bx - 3}" y="{by - 3}" width="{bw + 6}" height="{bh + 6}" rx="8" fill="none" stroke="{color}" stroke-width="4" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{t:.4f};{min(t + 0.08, 0.99):.4f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
    body += [flash(40, t_move0, ACCENT), flash(280, t_move0 + 0.01, "#8250df"), flash(280, t_fire, "#8250df"), flash(520, t_fire + 0.005, ACCENT2)]
    # pulses along the arrows
    for (xa, xb), t in (((240, 286), t_move0), ((480, 526), t_fire)):
        body.append(
            f'<circle r="6" cy="{by + bh / 2}" fill="{WARN}" opacity="0"><animate attributeName="cx" values="{xa};{xa};{xb};{xb}" keyTimes="0;{t:.4f};{t + 0.04:.4f};1" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{t:.4f};{t + 0.04:.4f};1" dur="{dur}s" repeatCount="indefinite"/></circle>'
        )
    # output lamp and invocation counter of the action
    ly = 290
    body.append(f'<text x="520" y="{ly}" font-size="12" fill="{MUTED}">output</text>')
    body.append(
        f'<circle cx="580" cy="{ly - 4}" r="8" stroke="{INK}"><animate attributeName="fill" values="#ffffff;{ACCENT2};#ffffff" keyTimes="0;{t_fire:.4f};0.97" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    body.append(f'<text x="520" y="{ly + 24}" font-size="12" fill="{MUTED}">InvocationCounter</text>')
    for val, t0, t1 in (("0", 0.0, t_fire), ("1", t_fire, 1.0)):
        body.append(f'<text x="640" y="{ly + 24}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{val}{_discrete_show(t0, t1, dur)}</text>')
    body.append(
        f'<text x="40" y="{ly + 70}" font-size="12" fill="{INK}">The robot controller decides at the moment the TCP passes the point; the PLC is not involved.</text>'
    )
    body.append(
        f'<text x="40" y="{ly + 90}" font-size="12" fill="{INK}">The IDs connect the blocks: the EmitterID of one block is the ListenerID of the next.</text>'
    )
    return card(w, h, "".join(body), "Trigger chain")



def synchronization() -> str:
    """Tool data in the PLC and in the robot: compared at the start-up and copied in the chosen direction."""
    w, h = 760, 380
    dur = 12.0
    plc = ["100.0", "0.0", "55.5", "12.0"]
    rob = ["100.0", "80.0", "55.5", "0.0"]
    differ = [1, 3]
    phases = [
        (0.00, 0.50, "CLIENT_TO_SERVER", "the PLC values are written to the robot", "right"),
        (0.50, 1.00, "SERVER_TO_CLIENT", "the robot values are read into the PLC", "left"),
    ]
    tx_plc, tx_rob, ty = 80, 470, 110
    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Synchronization at the start-up: the same tools in the PLC and in the robot</text>',
        f'<text x="{tx_plc}" y="{ty - 22}" font-size="13" font-weight="600" fill="{ACCENT}">PLC: ToolData[ ]</text>',
        f'<text x="{tx_rob}" y="{ty - 22}" font-size="13" font-weight="600" fill="{ACCENT2}">robot controller: tools</text>',
    ]
    for i in range(4):
        y = ty + i * 34
        for x, color in ((tx_plc, ACCENT), (tx_rob, ACCENT2)):
            body.append(f'<rect x="{x}" y="{y}" width="210" height="28" rx="4" fill="{FILL}" stroke="{color}"/>')
            body.append(f'<text x="{x + 10}" y="{y + 19}" font-size="12" fill="{MUTED}">tool {i + 1}   Z =</text>')
    for (t0, t1, mode, text, direction) in phases:
        # values: before the copy the original values, after it the copied ones
        tc = t0 + 0.22
        for i in range(4):
            y = ty + i * 34 + 19
            for side, x, vals in (("plc", tx_plc, plc), ("rob", tx_rob, rob)):
                before = vals[i]
                after = (plc[i] if side == "rob" and direction == "right" else rob[i] if side == "plc" and direction == "left" else vals[i])
                changes = i in differ and before != after
                color = WARN if (i in differ) else INK
                body.append(f'<text x="{x + 120}" y="{y}" font-size="13" font-weight="600" fill="{color}" opacity="0">{before} mm{_discrete_show(t0, tc if changes else t1, dur)}</text>')
                if changes:
                    body.append(f'<text x="{x + 120}" y="{y}" font-size="13" font-weight="600" fill="{ACCENT2}" opacity="0">{after} mm{_discrete_show(tc, t1, dur)}</text>')
            if i in differ:
                x1, x2 = (tx_plc + 214, tx_rob - 6) if direction == "right" else (tx_rob - 6, tx_plc + 214)
                body.append(
                    f'<circle r="6" cy="{ty + i * 34 + 14}" fill="{WARN}" opacity="0">'
                    f'<animate attributeName="cx" values="{x1};{x1};{x2};{x2}" keyTimes="0;{t0 + 0.08:.4f};{tc:.4f};1" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{t0 + 0.08:.4f};{tc:.4f};1" dur="{dur}s" repeatCount="indefinite"/></circle>'
                )
        body.append(f'<text x="20" y="282" font-size="12" fill="{MUTED}" opacity="0">SynchronizationModes.Tool[DURING_START_UP]{_discrete_show(t0, t1, dur)}</text>')
        body.append(f'<text x="20" y="304" font-size="14" font-weight="600" fill="{INK}" opacity="0">{mode}: {escape(text)}{_discrete_show(t0, t1, dur)}</text>')
        body.append(f'<text x="560" y="304" font-size="13" fill="{MUTED}" opacity="0">Synchronized{_discrete_show(t0, t1, dur)}</text>')
        body.append(f'<text x="660" y="304" font-size="13" font-weight="600" fill="{WARN}" opacity="0">FALSE{_discrete_show(t0, t0 + 0.27, dur)}</text>')
        body.append(f'<text x="660" y="304" font-size="13" font-weight="600" fill="{ACCENT2}" opacity="0">TRUE{_discrete_show(t0 + 0.27, t1, dur)}</text>')
    body.append(f'<text x="20" y="340" font-size="11" fill="{MUTED}">Red: the entries that differ. They are copied in the direction of the mode; entries that are equal stay as they are.</text>')
    return card(w, h, "".join(body), "Synchronization")



def robot_states() -> str:
    """The three state machines of the robot during a typical scenario, active state highlighted."""
    w, h = 760, 360
    rows = [
        ("Interface (RI)", ["NOT_INITIALIZED", "INITIALIZED", "SYNCHRONIZED"]),
        ("Power (RA)", ["NOT_ENABLED", "ENABLED"]),
        ("Sequence (RA)", ["IDLE", "EXECUTING", "INTERRUPTED"]),
    ]
    scenario = [
        ("RobotTask Enable: connection set up", ("INITIALIZED", "NOT_ENABLED", "IDLE")),
        ("tools, frames, ... in step", ("SYNCHRONIZED", "NOT_ENABLED", "IDLE")),
        ("EnableRobot: drives on", ("SYNCHRONIZED", "ENABLED", "IDLE")),
        ("MoveLinearAbsolute: the robot moves", ("SYNCHRONIZED", "ENABLED", "EXECUTING")),
        ("GroupInterrupt: paused on the path", ("SYNCHRONIZED", "ENABLED", "INTERRUPTED")),
        ("GroupContinue: goes on", ("SYNCHRONIZED", "ENABLED", "EXECUTING")),
        ("safety stop: drives off, motion interrupted", ("SYNCHRONIZED", "NOT_ENABLED", "INTERRUPTED")),
        ("GroupReset + EnableRobot: drives on again", ("SYNCHRONIZED", "ENABLED", "INTERRUPTED")),
        ("GroupContinue: the motion is completed", ("SYNCHRONIZED", "ENABLED", "EXECUTING")),
        ("Done: nothing left to do", ("SYNCHRONIZED", "ENABLED", "IDLE")),
    ]
    dur = 2.0 * len(scenario)
    body = [f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Three state machines, one scenario</text>']
    y0, bw, bh, gap = 60, 170, 34, 18
    for r, (title, states) in enumerate(rows):
        y = y0 + r * 70
        body.append(f'<text x="20" y="{y + 22}" font-size="12" font-weight="600" fill="{MUTED}">{escape(title)}</text>')
        for c, st in enumerate(states):
            x = 150 + c * (bw + gap)
            body.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{FILL}" stroke="{LINE}" stroke-width="2"/>')
            # highlight while this state is active
            vals, times = [], []
            for k, (_, active) in enumerate(scenario):
                vals.append("1" if active[r] == st else "0")
                times.append(f"{k / len(scenario):.4f}")
            color = WARN if st in ("NOT_INITIALIZED", "NOT_ENABLED", "INTERRUPTED") else ACCENT2 if st in ("SYNCHRONIZED", "ENABLED", "EXECUTING") else ACCENT
            body.append(
                f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{color}" opacity="0">'
                f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(times)}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
            )
            body.append(f'<text x="{x + bw / 2}" y="{y + 22}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK}">{st}</text>')
    # caption of the scenario step
    for k, (text, _) in enumerate(scenario):
        t0, t1 = k / len(scenario), (k + 1) / len(scenario)
        body.append(f'<text x="20" y="290" font-size="14" font-weight="600" fill="{INK}" opacity="0">{k + 1}. {escape(text)}{_discrete_show(t0, t1, dur)}</text>')
    # progress bar
    body.append(f'<rect x="20" y="310" width="720" height="6" rx="3" fill="{LINE}"/>')
    body.append(
        f'<rect x="20" y="310" width="0" height="6" rx="3" fill="{ACCENT}"><animate attributeName="width" values="0;720" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    body.append(f'<text x="20" y="340" font-size="11" fill="{MUTED}">A safety stop does not abort the motion: it is interrupted and can be continued after the drives are on again.</text>')
    return card(w, h, "".join(body), "States")


def hold_to_run() -> str:
    """T1/T2 External: the motion runs only while the enabling switch and HoldToRun are active."""
    w, h = 760, 330
    dur = 10.0
    n = 200
    # signals over time (fractions of the loop)
    switch = [(0.05, 0.95)]
    hold = [(0.15, 0.45), (0.58, 0.90)]

    def on(t: float, spans: list[tuple[float, float]]) -> bool:
        return any(a <= t < b for a, b in spans)

    v = []
    cur = 0.0
    for k in range(n + 1):
        t = k / n
        target = 1.0 if on(t, switch) and on(t, hold) else 0.0
        cur += (target - cur) * 0.25
        v.append(cur)
    x0, gw = 150, 580

    def lane(y: float, label: str, spans: list[tuple[float, float]], color: str) -> str:
        pts = []
        for k in range(n + 1):
            t = k / n
            pts.append(f"{x0 + gw * t:.1f},{y + (0 if on(t, spans) else 22):.1f}")
        return (f'<text x="20" y="{y + 16}" font-size="12" fill="{INK}">{escape(label)}</text>'
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2"/>')

    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">T1 / T2 External: the robot moves only while both are active</text>',
        lane(50, "enabling switch", switch, INK),
        lane(100, "HoldToRun", hold, ACCENT),
    ]
    vy, vh = 160, 70
    pts = " ".join(f"{x0 + gw * k / n:.1f},{vy + vh - vh * vk:.1f}" for k, vk in enumerate(v))
    body += [
        f'<text x="20" y="{vy + 30}" font-size="12" fill="{INK}">velocity</text>',
        f'<line x1="{x0}" y1="{vy + vh}" x2="{x0 + gw}" y2="{vy + vh}" stroke="{MUTED}"/>',
        f'<polyline points="{pts}" fill="{FILL}" stroke="{ACCENT2}" stroke-width="2"/>',
        f'<line x1="{x0}" y1="40" x2="{x0}" y2="{vy + vh}" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="x1" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/></line>',
        f'<text x="{x0 + gw * 0.47:.0f}" y="{vy + vh + 18}" font-size="11" fill="{WARN}">released: the motion pauses (CommandInterrupted)</text>',
        f'<text x="20" y="{vy + vh + 50}" font-size="12" fill="{INK}">Some robots also wait for a new rising edge of HoldToRun for every buffered command.</text>',
        f'<text x="20" y="{vy + vh + 70}" font-size="12" fill="{INK}">In T1 External the robot limits the TCP speed to 250 mm/s itself.</text>',
    ]
    return card(w, h, "".join(body), "HoldToRun")



def user_frame() -> str:
    """Top view: positions taught in a user frame follow when the frame (the table) is moved."""
    w, h = 760, 380
    dur = 10.0
    ox, oy = 110, 300  # world origin (robot base)
    body = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">Positions in a user frame follow the frame</text>',
        f'<circle cx="{ox}" cy="{oy}" r="22" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>',
        f'<text x="{ox}" y="{oy + 40}" text-anchor="middle" font-size="11" fill="{MUTED}">robot base</text>',
        f'<line x1="{ox}" y1="{oy}" x2="{ox + 70}" y2="{oy}" stroke="{WARN}" stroke-width="3"/>',
        f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy - 70}" stroke="{ACCENT2}" stroke-width="3"/>',
        f'<text x="{ox + 74}" y="{oy + 4}" font-size="12" fill="{WARN}">X</text>',
        f'<text x="{ox - 4}" y="{oy - 76}" font-size="12" fill="{ACCENT2}">Y</text>',
        f'<text x="{ox + 8}" y="{oy - 30}" font-size="11" fill="{MUTED}">world (frame 0)</text>',
    ]
    # the table with frame 1 and three positions, moved and turned between two placements
    fx, fy = 0, 0
    table = (
        f'<rect x="-20" y="-150" width="230" height="170" rx="6" fill="{FILL}" stroke="{MUTED}" stroke-width="2"/>'
        f'<line x1="0" y1="0" x2="60" y2="0" stroke="{WARN}" stroke-width="2.5"/>'
        f'<line x1="0" y1="0" x2="0" y2="-60" stroke="{ACCENT2}" stroke-width="2.5"/>'
        f'<text x="6" y="14" font-size="11" fill="{INK}">frame 1</text>'
    )
    for i, (px, py) in enumerate(((60, -50), (120, -50), (120, -110))):
        table += f'<circle cx="{px}" cy="{py}" r="7" fill="{ACCENT}"/><text x="{px + 10}" y="{py + 4}" font-size="11" fill="{INK}">P{i + 1}</text>'
    a = (330, 270, 0)
    b = (420, 240, -25)
    vals = f"{a[0]},{a[1]};{a[0]},{a[1]};{b[0]},{b[1]};{b[0]},{b[1]};{a[0]},{a[1]}"
    rots = f"{a[2]};{a[2]};{b[2]};{b[2]};{a[2]}"
    kt = "0;0.30;0.45;0.80;1"
    body.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" values="{rots}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
        f'{table}</g></g>'
    )
    # caption switching between the two placements
    body.append(f'<text x="330" y="330" font-size="12" fill="{INK}" opacity="0">Frame 1 written with the old place of the table{_discrete_show(0.0, 0.30, dur)}</text>')
    body.append(f'<text x="330" y="330" font-size="12" fill="{WARN}" opacity="0">The table was moved: WriteFrameData with the new place{_discrete_show(0.30, 0.80, dur)}</text>')
    body.append(f'<text x="330" y="348" font-size="12" fill="{INK}" opacity="0">P1 … P3 are unchanged – the robot reaches them on the moved table.{_discrete_show(0.30, 0.80, dur)}</text>')
    body.append(f'<text x="330" y="330" font-size="12" fill="{INK}" opacity="0">and back{_discrete_show(0.80, 1.0, dur)}</text>')
    return card(w, h, "".join(body), "User frame")



# ------------------------------------------------------------------ figures of the block pages
# Figures of the function block pages live in figures_<group>.py next to this file; every public
# function there is available as {{figure NAME}} like the ones above.
def _load_block_figures() -> None:
    import importlib
    from pathlib import Path

    for path in sorted(Path(__file__).parent.glob("figures_*.py")):
        module = importlib.import_module(path.stem)
        for name in getattr(module, "__all__", []):
            if name in globals():
                raise ValueError(f"figure {name} of {path.name} exists already")
            globals()[name] = getattr(module, name)


_load_block_figures()
