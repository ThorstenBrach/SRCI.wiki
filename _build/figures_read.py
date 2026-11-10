"""Figures of the Read function block pages (used as {{figure NAME}}).

- rd_position_update_modes: when the outputs of the position read blocks change
  (single read, continuous read, cyclic read).
- rd_read_during_motion: ProcessingMode PARALLEL and BUFFERED of a read block during a motion.
- rd_dh_parameters: the Denavit-Hartenberg parameters of one link on a simple arm.

All values are computed (trapezoidal motion profile, DH transformation with a 3D projection).
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["rd_position_update_modes", "rd_read_during_motion", "rd_dh_parameters"]

W = 760
CARD_BG = "#ffffff"
PURPLE = "#8250df"


# ------------------------------------------------------------------ small helpers (copied style)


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


def _ramp_profile(segments: list[tuple[float, float, float]], n: int = 200) -> list[float]:
    """Piecewise linear velocity: (t_start, t_end, v_end) with v starting at the previous end."""
    out = []
    for i in range(n + 1):
        t = i / n
        v = 0.0
        prev_v = 0.0
        for t0, t1, v1 in segments:
            if t0 <= t <= t1:
                v = prev_v + (v1 - prev_v) * ((t - t0) / (t1 - t0) if t1 > t0 else 1)
                break
            prev_v = v1
            v = v1 if t > t1 else v
        out.append(max(0.0, v))
    return out


def _cursor(x0: float, x1: float, y0: float, y1: float, dur: float) -> str:
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.8">'
        f'<animate attributeName="x1" from="{x0}" to="{x1}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{x0}" to="{x1}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


def _reveal(x0: float, x1: float, y0: float, h: float, dur: float) -> str:
    """White cover that uncovers the area from left to right in step with the cursor."""
    w = x1 - x0
    return (
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{CARD_BG}">'
        f'<animate attributeName="x" from="{x0}" to="{x1}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="width" from="{w}" to="0" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )


def _bar(x0: float, w: float, y: float, t0: float, t1: float, color: str, label: str) -> str:
    """Thin bar for a BOOL output (TRUE between t0 and t1), label left of the plot."""
    return (
        f'<text x="{x0 - 8}" y="{y + 8}" text-anchor="end" font-size="11" fill="{MUTED}">{escape(label)}</text>'
        f'<line x1="{x0}" y1="{y + 4}" x2="{x0 + w}" y2="{y + 4}" stroke="{LINE}"/>'
        f'<rect x="{x0 + w * t0:.1f}" y="{y}" width="{w * (t1 - t0):.1f}" height="8" rx="2" fill="{color}" opacity="0.75"/>'
    )


# ------------------------------------------------------------------ position read blocks


def rd_position_update_modes() -> str:
    """Robot position over time and what three ways of reading it deliver."""
    dur = 12.0
    x0, pw = 190, 540
    t_start, t_end = 0.12, 0.78  # motion of the robot

    def pos(t: float) -> float:
        return _profile((t - t_start) / (t_end - t_start))

    lanes_top = 64
    lane_h, gap = 52, 34
    s: list[str] = [
        f'<text x="20" y="30" font-size="14" font-weight="600" fill="{INK}">When the position outputs change: single, continuous and cyclic read</text>',
        f'<text x="20" y="48" font-size="11" fill="{MUTED}">The robot moves from A to B (X of the TCP). Each lane shows the value the block delivers in OutCmd.</text>',
    ]

    def lane(k: int, title: str, color: str, samples: list[tuple[float, float]], bar: tuple[float, float, str] | None, events: list[tuple[float, str]]) -> None:
        y = lanes_top + k * (lane_h + gap)
        s.append(f'<text x="20" y="{y + 14}" font-size="12" font-weight="600" fill="{INK}">{escape(title[0])}</text>')
        for i, line in enumerate(title[1:]):
            s.append(f'<text x="20" y="{y + 29 + i * 13}" font-size="11" fill="{MUTED}">{escape(line)}</text>')
        s.append(f'<line x1="{x0}" y1="{y + lane_h}" x2="{x0 + pw}" y2="{y + lane_h}" stroke="{MUTED}"/>')
        s.append(f'<line x1="{x0}" y1="{y}" x2="{x0}" y2="{y + lane_h}" stroke="{MUTED}"/>')
        s.append(f'<text x="{x0 - 4}" y="{y + 9}" text-anchor="end" font-size="10" fill="{MUTED}">B</text>')
        s.append(f'<text x="{x0 - 4}" y="{y + lane_h}" text-anchor="end" font-size="10" fill="{MUTED}">A</text>')
        # true position as a light reference
        ref = " ".join(f"{x0 + pw * i / 200:.1f},{y + lane_h - (lane_h - 6) * pos(i / 200):.1f}" for i in range(201))
        s.append(f'<polyline points="{ref}" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        if samples:
            pts: list[str] = []
            for i, (t, v) in enumerate(samples):
                yy = y + lane_h - (lane_h - 6) * v
                if i:
                    pts.append(f"{x0 + pw * t:.1f},{float(pts[-1].split(',')[1]):.1f}")
                pts.append(f"{x0 + pw * t:.1f},{yy:.1f}")
            t_last = samples[-1][0] if bar is None else max(samples[-1][0], bar[1])
            hold_to = 1.0 if bar is None or bar[2] == "Done" else bar[1]
            pts.append(f"{x0 + pw * max(t_last, hold_to):.1f},{float(pts[-1].split(',')[1]):.1f}")
            s.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.2"/>')
            for t, v in samples:
                s.append(f'<circle cx="{x0 + pw * t:.1f}" cy="{y + lane_h - (lane_h - 6) * v:.1f}" r="2.2" fill="{color}"/>')
        if bar:
            s.append(_bar(x0, pw, y + lane_h + 8, bar[0], bar[1], color, bar[2]))
        for j, (t, text) in enumerate(events):
            x = x0 + pw * t
            s.append(f'<line x1="{x:.1f}" y1="{y - 2}" x2="{x:.1f}" y2="{y + lane_h}" stroke="{WARN}" stroke-dasharray="3 3"/>')
            s.append(f'<text x="{x + 3:.1f}" y="{y + 8 + j * 12}" font-size="10" fill="{WARN}">{escape(text)}</text>')

    # lane 0: the robot
    lane(0, ("Robot", "actual TCP position"), INK, [], None, [(t_start, "motion starts"), (t_end, "target reached")])
    y_robot = lanes_top
    real = " ".join(f"{x0 + pw * i / 200:.1f},{y_robot + lane_h - (lane_h - 6) * pos(i / 200):.1f}" for i in range(201))
    s.append(f'<polyline points="{real}" fill="none" stroke="{INK}" stroke-width="2.2"/>')

    # lane 1: single read (PARALLEL): one value at Done
    t_exec, t_done = 0.33, 0.37
    lane(1, ("ReadActualPositionFB", "PARALLEL: one value", "per rising edge of Execute"), ACCENT,
         [(t_done, pos(t_exec + 0.02))], (t_done, 1.0, "Done"), [(t_exec, "Execute"), (t_done, "Done")])

    # lane 2: continuous read: new value whenever the robot reports a change
    t_on, t_off = 0.06, 0.90
    samples = [(t_on + 0.03, pos(t_on + 0.03))]
    t = t_on + 0.03
    while t < t_off - 0.03:
        t += 0.045
        if t_start < t < t_end + 0.03:
            samples.append((t, pos(t)))
    lane(2, ("ReadActualPositionFB", "CONTINUOUS: a new value", "when the position changes"), ACCENT2,
         samples, (t_on + 0.03, t_off, "Valid"), [(t_on, "Execute"), (t_off, "DEACTIVATE")])

    # lane 3: cyclic read: every telegram
    t_en = 0.04
    cyc = [(t_en + 0.02 + i * 0.012, pos(t_en + 0.02 + i * 0.012)) for i in range(int((1.0 - t_en - 0.02) / 0.012) + 1)]
    lane(3, ("ReadActualPositionCyclicFB", "a value in every cycle", "(no command, telegram data)"), PURPLE,
         cyc, (t_en + 0.02, 1.0, "Enabled"), [(t_en, "Enable")])

    y_end = lanes_top + 4 * (lane_h + gap) - gap + 20
    s.append(_reveal(x0 + 1, x0 + pw + 4, lanes_top + (lane_h + gap) - 4, y_end - lanes_top - (lane_h + gap) + 4, dur))
    s.append(_cursor(x0, x0 + pw, lanes_top - 4, y_end, dur))
    s.append(f'<text x="{x0 + pw}" y="{y_end + 16}" text-anchor="end" font-size="11" fill="{MUTED}">time</text>')
    return card(W, y_end + 28, "".join(s), "Single, continuous and cyclic position read")


# ------------------------------------------------------------------ ProcessingMode during a motion


def _vel_lane(x0: float, y0: float, w: float, h: float, profile: list[float], color: str, label: str) -> str:
    n = len(profile) - 1
    pts = " ".join(f"{x0 + w * i / n:.1f},{y0 + h - h * 0.85 * v:.1f}" for i, v in enumerate(profile))
    return (
        f'<text x="{x0}" y="{y0 - 10}" font-size="13" font-weight="600" fill="{INK}">{escape(label)}</text>'
        f'<line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="{MUTED}"/>'
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="{MUTED}"/>'
        f'<text x="{x0 - 6}" y="{y0 + 10}" text-anchor="end" font-size="11" fill="{MUTED}">v</text>'
        f'<text x="{x0 + w}" y="{y0 + h + 14}" text-anchor="end" font-size="11" fill="{MUTED}">t</text>'
        f'<polyline points="{pts}" fill="{FILL}" stroke="{color}" stroke-width="2"/>'
    )


def _cmd_box(x: float, y: float, text: str, color: str) -> str:
    w = len(text) * 6.4 + 14
    return (
        f'<rect x="{x:.1f}" y="{y}" width="{w:.0f}" height="20" rx="4" fill="#ffffff" stroke="{color}" stroke-width="1.4"/>'
        f'<text x="{x + 7:.1f}" y="{y + 14}" font-size="11" fill="{INK}">{escape(text)}</text>'
    )


def rd_read_during_motion() -> str:
    """A read block started during motion 1: PARALLEL reads at once, BUFFERED after motion 1."""
    dur = 9.0
    x0, w, h = 60, 660, 80
    motions = _ramp_profile([(0.03, 0.10, 1.0), (0.10, 0.36, 1.0), (0.36, 0.43, 0.0), (0.43, 0.52, 0.0),
                             (0.52, 0.59, 0.8), (0.59, 0.84, 0.8), (0.84, 0.91, 0.0), (0.91, 1.0, 0.0)])
    t_exec = 0.20
    s: list[str] = [
        f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">A read block started while the robot moves: ProcessingMode decides when it reads</text>',
    ]
    for k, (mode, color, t_done, note) in enumerate((
        ("PARALLEL (SequenceFlag NO_SEQUENCE)", ACCENT, 0.235, "Done at once: the value is taken during motion 1"),
        ("BUFFERED (SequenceFlag PRIMARY_SEQUENCE)", ACCENT2, 0.445, "CommandBuffered, Done when motion 1 is finished"),
    )):
        y0 = 70 + k * 190
        s.append(_vel_lane(x0, y0, w, h, motions, MUTED, mode))
        s.append(f'<text x="{x0 + w * 0.12:.0f}" y="{y0 + h - 30}" font-size="11" fill="{MUTED}">motion 1</text>')
        s.append(f'<text x="{x0 + w * 0.65:.0f}" y="{y0 + h - 30}" font-size="11" fill="{MUTED}">motion 2</text>')
        # Execute and Done
        xe, xd = x0 + w * t_exec, x0 + w * t_done
        s.append(f'<line x1="{xe:.1f}" y1="{y0}" x2="{xe:.1f}" y2="{y0 + h + 30}" stroke="{WARN}" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{xe - 4:.1f}" y="{y0 + h + 28}" text-anchor="end" font-size="11" fill="{WARN}">Execute</text>')
        s.append(f'<line x1="{xd:.1f}" y1="{y0}" x2="{xd:.1f}" y2="{y0 + h + 30}" stroke="{color}" stroke-width="1.6"/>')
        s.append(f'<circle cx="{xd:.1f}" cy="{y0 + h}" r="5" fill="{color}"/>')
        s.append(f'<text x="{xd + 5:.1f}" y="{y0 + h + 28}" font-size="11" fill="{color}">Done</text>')
        if k == 1:
            # waiting time in the sequence
            s.append(f'<rect x="{xe:.1f}" y="{y0 + h + 4}" width="{xd - xe:.1f}" height="8" rx="2" fill="{color}" opacity="0.35"/>')
            s.append(f'<text x="{(xe + xd) / 2:.1f}" y="{y0 + h + 28}" text-anchor="middle" font-size="10" fill="{MUTED}">CommandBuffered</text>')
        s.append(f'<text x="{x0}" y="{y0 + h + 50}" font-size="12" fill="{INK}">{escape(note)}</text>')
        # the command box travels from Execute to its execution point
        y_box = y0 + 4
        box = _cmd_box(0, y_box, "read", color)
        s.append(
            f'<g opacity="0">{box}'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;{t_exec:.3f};{t_done + 0.05:.3f};{min(1.0, t_done + 0.08):.3f}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="{xe - 20:.1f},0;{xe - 20:.1f},0;{xd - 20:.1f},0;{xd - 20:.1f},0" '
            f'keyTimes="0;{t_exec:.3f};{t_done:.3f};1" dur="{dur}s" repeatCount="indefinite"/></g>'
        )
    s.append(_cursor(x0, x0 + w, 60, 70 + 190 + h + 32, dur))
    return card(W, 70 + 190 + h + 76, "".join(s), "Read block during a motion: PARALLEL and BUFFERED")


# ------------------------------------------------------------------ DH parameters


def _mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _dh(theta: float, d: float, a: float, alpha: float) -> list[list[float]]:
    """Classic DH transformation: Rot z(theta), Trans z(d), Trans x(a), Rot x(alpha)."""
    ct, st, ca, sa = math.cos(theta), math.sin(theta), math.cos(alpha), math.sin(alpha)
    return [
        [ct, -st * ca, st * sa, a * ct],
        [st, ct * ca, -ct * sa, a * st],
        [0.0, sa, ca, d],
        [0.0, 0.0, 0.0, 1.0],
    ]


def rd_dh_parameters() -> str:
    """Simple arm with the four DH parameters of link 1; joint 1 rotates, d, a and alpha stay fixed."""
    dur = 8.0
    n = 48
    d1, a1, alpha1 = 0.85, 0.35, math.pi / 2
    a2, a3 = 1.05, 0.85
    scale, ox, oy = 128.0, 200.0, 360.0
    c30, s30 = math.cos(math.pi / 6), math.sin(math.pi / 6)

    def pr(p: tuple[float, float, float]) -> tuple[float, float]:
        x, y, z = p
        return ox + scale * (x - y) * c30, oy + scale * ((x + y) * s30 - z)

    def ps(p: tuple[float, float, float]) -> str:
        u, v = pr(p)
        return f"{u:.1f},{v:.1f}"

    def add(p: tuple[float, float, float], q: tuple[float, float, float], k: float = 1.0) -> tuple[float, float, float]:
        return (p[0] + k * q[0], p[1] + k * q[1], p[2] + k * q[2])

    frames = []
    for i in range(n + 1):
        ph = 2 * math.pi * i / n
        q1 = math.radians(25 + 40 * math.sin(ph))
        q2 = math.radians(40 + 15 * math.sin(ph + 1.0))
        q3 = math.radians(-62 + 18 * math.sin(ph + 2.0))
        t1 = _dh(q1, d1, a1, alpha1)
        t2 = _mat_mul(t1, _dh(q2, 0.0, a2, 0.0))
        t3 = _mat_mul(t2, _dh(q3, 0.0, a3, 0.0))
        o1 = (t1[0][3], t1[1][3], t1[2][3])
        x1 = (t1[0][0], t1[1][0], t1[2][0])
        z1 = (t1[0][2], t1[1][2], t1[2][2])
        frames.append({
            "q1": q1,
            "top": (0.0, 0.0, d1),
            "o1": o1,
            "o2": (t2[0][3], t2[1][3], t2[2][3]),
            "o3": (t3[0][3], t3[1][3], t3[2][3]),
            "x1": x1,
            "z1": z1,
        })

    def anim_points(fn) -> str:  # type: ignore[no-untyped-def]
        vals = ";".join(fn(f) for f in frames)
        return f'<animate attributeName="points" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'

    def anim_pos(fn, dx: float = 0, dy: float = 0) -> str:  # type: ignore[no-untyped-def]
        vals = ";".join(f"{pr(fn(f))[0] + dx:.1f},{pr(fn(f))[1] + dy:.1f}" for f in frames)
        return f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'

    def label(fn, text: str, color: str, dx: float = 6, dy: float = -6, size: int = 13, italic: bool = True) -> str:  # type: ignore[no-untyped-def]
        style = ' font-style="italic"' if italic else ""
        return f'<g><text x="0" y="0" font-size="{size}" font-weight="600" fill="{color}"{style}>{escape(text)}</text>{anim_pos(fn, dx, dy)}</g>'

    f0 = frames[0]
    s: list[str] = [
        f'<text x="20" y="30" font-size="14" font-weight="600" fill="{INK}">DH parameters of link 1: joint 1 turns (θ1 changes), d1, a1 and α1 stay fixed</text>',
    ]
    # floor and base
    base = [(-0.25, -0.25, 0), (0.25, -0.25, 0), (0.25, 0.25, 0), (-0.25, 0.25, 0)]
    s.append(f'<polygon points="{" ".join(ps(p) for p in base)}" fill="{FILL}" stroke="{MUTED}"/>')
    # fixed axes of frame 0
    s.append(f'<line x1="{pr((0, 0, 0))[0]:.1f}" y1="{pr((0, 0, 0))[1]:.1f}" x2="{pr((0, 0, d1 + 0.55))[0]:.1f}" y2="{pr((0, 0, d1 + 0.55))[1]:.1f}" stroke="{ACCENT}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    zl = pr((0, 0, d1 + 0.62))
    s.append(f'<text x="{zl[0] + 4:.1f}" y="{zl[1]:.1f}" font-size="12" fill="{ACCENT}">z0 (axis of joint 1)</text>')
    x0a, x0b = pr((0, 0, d1)), pr((0.6, 0, d1))
    s.append(f'<line x1="{x0a[0]:.1f}" y1="{x0a[1]:.1f}" x2="{x0b[0]:.1f}" y2="{x0b[1]:.1f}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    s.append(f'<text x="{x0b[0] + 4:.1f}" y="{x0b[1] + 12:.1f}" font-size="11" fill="{MUTED}">x0</text>')
    # d1 along z0
    pa, pb = pr((0, 0, 0)), pr((0, 0, d1))
    s.append(f'<line x1="{pa[0] - 16:.1f}" y1="{pa[1]:.1f}" x2="{pb[0] - 16:.1f}" y2="{pb[1]:.1f}" stroke="{ACCENT2}" stroke-width="2"/>')
    s.append(f'<text x="{pa[0] - 22:.1f}" y="{(pa[1] + pb[1]) / 2:.1f}" text-anchor="end" font-size="13" font-weight="600" font-style="italic" fill="{ACCENT2}">d1</text>')

    # arm (animated)
    def arm(f) -> str:  # type: ignore[no-untyped-def]
        return " ".join(ps(p) for p in ((0, 0, 0), f["top"], f["o1"], f["o2"], f["o3"]))

    s.append(f'<polyline points="{arm(f0)}" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity="0.18">{anim_points(arm)}</polyline>')
    s.append(f'<polyline points="{arm(f0)}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round">{anim_points(arm)}</polyline>')
    # a1 along x1 (common normal) highlighted
    s.append(f'<polyline points="{ps(f0["top"])} {ps(f0["o1"])}" fill="none" stroke="{WARN}" stroke-width="4">{anim_points(lambda f: ps(f["top"]) + " " + ps(f["o1"]))}</polyline>')
    # x1 axis (extension of the common normal)
    s.append(f'<polyline points="{ps(f0["o1"])} {ps(add(f0["o1"], f0["x1"], 0.45))}" fill="none" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 3">'
             f'{anim_points(lambda f: ps(f["o1"]) + " " + ps(add(f["o1"], f["x1"], 0.45)))}</polyline>')
    # theta arc from x0 to x1 about z0 at height d1
    def theta_arc(f) -> str:  # type: ignore[no-untyped-def]
        r = 0.45
        return " ".join(ps((r * math.cos(f["q1"] * k / 16), r * math.sin(f["q1"] * k / 16), d1)) for k in range(17))

    s.append(f'<polyline points="{theta_arc(f0)}" fill="none" stroke="{PURPLE}" stroke-width="2.2">{anim_points(theta_arc)}</polyline>')
    # z1 axis (axis of joint 2) through o1
    s.append(f'<polyline points="{ps(add(f0["o1"], f0["z1"], -0.35))} {ps(add(f0["o1"], f0["z1"], 0.55))}" fill="none" stroke="{ACCENT}" stroke-width="1.4" stroke-dasharray="6 4">'
             f'{anim_points(lambda f: ps(add(f["o1"], f["z1"], -0.35)) + " " + ps(add(f["o1"], f["z1"], 0.55)))}</polyline>')
    # parallel copy of z0 at o1 and alpha arc from z0 to z1 about x1
    s.append(f'<polyline points="{ps(f0["o1"])} {ps(add(f0["o1"], (0, 0, 1), 0.4))}" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 3">'
             f'{anim_points(lambda f: ps(f["o1"]) + " " + ps(add(f["o1"], (0, 0, 1), 0.4)))}</polyline>')

    def alpha_arc(f) -> str:  # type: ignore[no-untyped-def]
        r = 0.28
        x1 = f["x1"]
        z0 = (0.0, 0.0, 1.0)
        c = (x1[1] * z0[2] - x1[2] * z0[1], x1[2] * z0[0] - x1[0] * z0[2], x1[0] * z0[1] - x1[1] * z0[0])
        pts = []
        for k in range(17):
            a = alpha1 * k / 16
            v = (math.cos(a) * z0[0] + math.sin(a) * c[0], math.cos(a) * z0[1] + math.sin(a) * c[1], math.cos(a) * z0[2] + math.sin(a) * c[2])
            pts.append(ps(add(f["o1"], v, r)))
        return " ".join(pts)

    s.append(f'<polyline points="{alpha_arc(f0)}" fill="none" stroke="{ACCENT}" stroke-width="2.2">{anim_points(alpha_arc)}</polyline>')
    # joints
    for key, r in (("top", 5), ("o1", 6), ("o2", 6), ("o3", 4)):
        cx, cy = pr(f0[key])
        vals = ";".join(f"{pr(f[key])[0]:.1f},{pr(f[key])[1]:.1f}" for f in frames)
        s.append(f'<g><circle cx="0" cy="0" r="{r}" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></g>')
    # labels that move with the arm
    s.append(label(lambda f: ((f["top"][0] + f["o1"][0]) / 2, (f["top"][1] + f["o1"][1]) / 2, d1), "a1", WARN, 2, -8))
    s.append(label(lambda f: (0.5 * math.cos(f["q1"] / 2), 0.5 * math.sin(f["q1"] / 2), d1), "θ1", PURPLE, 4, 14))
    s.append(label(lambda f: add(f["o1"], (0, 0, 1), 0.3), "α1", ACCENT, 8, -2))
    s.append(label(lambda f: add(f["o1"], f["z1"], 0.6), "z1", ACCENT, 4, 0, 12, False))
    s.append(label(lambda f: add(f["o1"], f["x1"], 0.5), "x1", MUTED, 4, 4, 11, False))
    s.append(label(lambda f: f["o3"], "flange", INK, 8, 4, 11, False))

    # legend (own words)
    lx, ly = 488, 80
    rows = [
        ("θ", PURPLE, "Theta [°]: rotation about the previous z axis.", "For a rotating joint this is the joint angle."),
        ("d", ACCENT2, "D [mm]: offset along the previous z axis.", ""),
        ("a", WARN, "A [mm]: length of the common normal", "between the two joint axes."),
        ("α", ACCENT, "Alpha [°]: twist between the two joint axes,", "measured about the common normal."),
    ]
    s.append(f'<text x="{lx}" y="{ly - 18}" font-size="12" font-weight="600" fill="{INK}">OutCmd.DHParameter, one entry per joint</text>')
    for i, (sym, color, l1, l2) in enumerate(rows):
        y = ly + i * 52
        s.append(f'<rect x="{lx}" y="{y}" width="24" height="24" rx="4" fill="{color}" opacity="0.15" stroke="{color}"/>')
        s.append(f'<text x="{lx + 12}" y="{y + 17}" text-anchor="middle" font-size="14" font-weight="600" font-style="italic" fill="{color}">{escape(sym)}</text>')
        s.append(f'<text x="{lx + 32}" y="{y + 11}" font-size="11" fill="{INK}">{escape(l1)}</text>')
        if l2:
            s.append(f'<text x="{lx + 32}" y="{y + 25}" font-size="11" fill="{MUTED}">{escape(l2)}</text>')
    y = ly + 4 * 52 + 6
    for i, line in enumerate((
        "z0, z1: axes of joint 1 and joint 2.",
        "Also per joint: PositiveJointDirection and",
        "JointZeroPosition (offset of the zero position).",
        "ModifiedConvention selects the classic or the",
        "modified convention; the values differ.",
    )):
        s.append(f'<text x="{lx}" y="{y + i * 15}" font-size="11" fill="{MUTED}">{escape(line)}</text>')
    return card(W, 440, "".join(s), "Denavit-Hartenberg parameters of a link")
