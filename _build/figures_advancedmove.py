"""Figures of the function block pages of the group "Advanced move" (used as {{figure NAME}}).

All paths are computed: straight lines, circular arcs, rounded corners (quadratic Bezier between
the points at the corner distance) and joint-like curves (Bezier). The moving TCP follows the path
with a velocity profile that respects an acceleration limit and slower segments.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["am_target_modes", "am_circle_modes", "am_approach_depart", "am_pick_place", "am_cam"]

Pt = tuple[float, float]
WHITE = "#ffffff"
PART = "#bf8700"


# ------------------------------------------------------------------ helpers


def _pts(path: list[Pt]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in path)


def _bezier(p0: Pt, c: Pt, p1: Pt, n: int = 24) -> list[Pt]:
    return [
        ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
        for t in (i / n for i in range(n + 1))
    ]


def _line(a: Pt, b: Pt, n: int = 20) -> list[Pt]:
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def _toward(a: Pt, b: Pt, d: float) -> Pt:
    """Point at distance d from b in the direction of a."""
    L = math.dist(a, b)
    return (b[0] + (a[0] - b[0]) * d / L, b[1] + (a[1] - b[1]) * d / L)


def _arc(c: Pt, r: float, a0: float, a1: float, n: int = 60) -> list[Pt]:
    """Arc around c from angle a0 to a1 [deg], mathematical direction (y of the screen points down)."""
    return [
        (c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] - r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
        for i in range(n + 1)
    ]


def _timed(path: list[Pt], factor: list[float], n: int, t0: float, t1: float, ramp: float = 0.12) -> tuple[list[Pt], list[float]]:
    """Frames (n + 1, equidistant in time) of a TCP that follows ``path``.

    ``factor[i]`` is the allowed speed (0..1) on the piece path[i] -> path[i + 1]. The speed is limited
    by a constant acceleration (forward and backward pass), so the TCP starts, slows down before slow
    pieces and stops smoothly. The motion runs from t0 to t1 (fractions of the loop); before it the
    TCP stands at the start, after it at the end. Returns the frames and the speed per frame (0..1)."""
    # fine resampling by arc length
    pts: list[Pt] = [path[0]]
    fac: list[float] = []
    for (a, b), f in zip(zip(path, path[1:]), factor):
        k = max(1, int(math.dist(a, b) / 1.5))
        for j in range(1, k + 1):
            pts.append((a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k))
            fac.append(f)
    ds = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(ds)
    a = 1.0 / (2 * ramp * total)  # full speed after ramp * total
    vmax = [0.0] + [min(fac[i], fac[i + 1] if i + 1 < len(fac) else fac[i]) for i in range(len(fac))]
    vmax[-1] = 0.0
    v = vmax[:]
    for i in range(1, len(v)):
        v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * a * ds[i - 1]))
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * a * ds[i]))
    times = [0.0]
    for i, d in enumerate(ds):
        vm = max((v[i] + v[i + 1]) / 2, 1e-3)
        times.append(times[-1] + d / vm)
    T = times[-1]
    frames: list[Pt] = []
    speed: list[float] = []
    j = 0
    for k in range(n + 1):
        t = k / n
        if t <= t0:
            frames.append(pts[0])
            speed.append(0.0)
            continue
        if t >= t1:
            frames.append(pts[-1])
            speed.append(0.0)
            continue
        tt = (t - t0) / (t1 - t0) * T
        while j < len(times) - 2 and times[j + 1] < tt:
            j += 1
        u = (tt - times[j]) / (times[j + 1] - times[j]) if times[j + 1] > times[j] else 0.0
        frames.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * u, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * u))
        speed.append(v[j] + (v[j + 1] - v[j]) * u)
    return frames, speed


def _dot(frames: list[Pt], dur: float, color: str, r: float = 8) -> str:
    xs = ";".join(f"{x:.1f}" for x, _ in frames)
    ys = ";".join(f"{y:.1f}" for _, y in frames)
    return (
        f'<circle r="{r}" cx="{frames[0][0]:.1f}" cy="{frames[0][1]:.1f}" fill="{color}" opacity="0.9">'
        f'<animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )


def _point(p: Pt, label: str = "", dx: float = 8, dy: float = -8, anchor: str = "start", color: str = INK, size: int = 11) -> str:
    s = f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4.5" fill="{WHITE}" stroke="{color}" stroke-width="2"/>'
    if label:
        s += f'<text x="{p[0] + dx:.1f}" y="{p[1] + dy:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(label)}</text>'
    return s


def _arrow(a: Pt, b: Pt, color: str, width: float = 1.8, dash: str = "") -> str:
    """Line a -> b with an arrow head at b."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    h1 = (b[0] - 9 * math.cos(ang - 0.4), b[1] - 9 * math.sin(ang - 0.4))
    h2 = (b[0] - 9 * math.cos(ang + 0.4), b[1] - 9 * math.sin(ang + 0.4))
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{color}" stroke-width="{width}"{d}/>'
        f'<path d="M{b[0]:.1f},{b[1]:.1f} L{h1[0]:.1f},{h1[1]:.1f} L{h2[0]:.1f},{h2[1]:.1f} Z" fill="{color}"/>'
    )


def _axes(o: Pt, ang: float, length: float, color: str, labels: tuple[str, str] = ("X", "Y")) -> str:
    """Small coordinate system at o, rotated by ang [deg] (mathematical direction)."""
    r = math.radians(ang)
    x = (o[0] + length * math.cos(r), o[1] - length * math.sin(r))
    y = (o[0] - length * math.sin(r), o[1] - length * math.cos(r))
    return (
        _arrow(o, x, color, 1.4)
        + _arrow(o, y, color, 1.4)
        + f'<text x="{x[0] + 4:.1f}" y="{x[1] + 4:.1f}" font-size="10" fill="{color}">{labels[0]}</text>'
        + f'<text x="{y[0] - 4:.1f}" y="{y[1] - 4:.1f}" text-anchor="end" font-size="10" fill="{color}">{labels[1]}</text>'
    )


def _show(t0: float, t1: float, dur: float) -> str:
    """Show an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _lamp(c: Pt, t_on: float, t_off: float, dur: float, color: str = ACCENT2) -> str:
    return (
        f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="8" fill="{WHITE}" stroke="{INK}">'
        f'<animate attributeName="fill" values="{WHITE};{color};{WHITE}" keyTimes="0;{t_on:.4f};{t_off:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )


def _title(text: str) -> str:
    return f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">{escape(text)}</text>'


def _legend(x: float, y: float, items: list[tuple[str, str, bool]]) -> str:
    s = []
    for color, text, dashed in items:
        d = ' stroke-dasharray="6 4"' if dashed else ""
        s.append(f'<line x1="{x}" y1="{y - 4}" x2="{x + 22}" y2="{y - 4}" stroke="{color}" stroke-width="2.5"{d}/>')
        s.append(f'<text x="{x + 28}" y="{y}" font-size="11" fill="{INK}">{escape(text)}</text>')
        x += 40 + len(text) * 6.2
    return "".join(s)


# ------------------------------------------------------------------ absolute, relative, offset


def am_target_modes() -> str:
    """Three ways to give the target: absolute position, distance from the start, reference + offset."""
    w, h = 760, 400
    dur = 10.0
    n = 200
    body = [_title("Where is the target? Absolute, relative and offset – top view of the frame")]
    panels = [(20.0, "Absolute", "Position = (X, Y) in frame FrameNo"), (267.0, "Relative", "Distance from the start (or the last target)"), (514.0, "Offset", "ReferencePosition + Offset")]
    pw, ph, top = 226.0, 250.0, 50.0
    for px, name, note in panels:
        body.append(f'<rect x="{px}" y="{top}" width="{pw}" height="{ph}" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(f'<text x="{px + 10}" y="{top + 20}" font-size="13" font-weight="600" fill="{INK}">{name}</text>')
        body.append(f'<text x="{px + 10}" y="{top + ph + 18}" font-size="11" fill="{MUTED}">{escape(note)}</text>')
        o = (px + 22, top + ph - 20)
        body.append(_axes(o, 0, 40, MUTED))
        body.append(f'<text x="{o[0] - 4}" y="{o[1] + 14}" font-size="10" fill="{MUTED}">frame</text>')

    def both(start: Pt, target: Pt, bulge: float) -> tuple[list[Pt], list[Pt]]:
        mid = ((start[0] + target[0]) / 2, (start[1] + target[1]) / 2)
        dx, dy = target[0] - start[0], target[1] - start[1]
        L = math.hypot(dx, dy)
        ctrl = (mid[0] - dy / L * bulge, mid[1] + dx / L * bulge)
        return _line(start, target, 30), _bezier(start, ctrl, target, 30)

    # absolute
    px = panels[0][0]
    o = (px + 22, top + ph - 20)
    s1, t1 = (px + 60, top + 70), (px + 170, top + 150)
    lin, ptp = both(s1, t1, 30)
    body += [
        f'<line x1="{o[0]}" y1="{t1[1]}" x2="{t1[0]}" y2="{t1[1]}" stroke="{MUTED}" stroke-dasharray="3 3"/>',
        f'<line x1="{t1[0]}" y1="{o[1]}" x2="{t1[0]}" y2="{t1[1]}" stroke="{MUTED}" stroke-dasharray="3 3"/>',
        f'<text x="{t1[0] - 4}" y="{o[1] - 4}" text-anchor="end" font-size="10" fill="{MUTED}">X</text>',
        f'<text x="{o[0] + 4}" y="{t1[1] - 4}" font-size="10" fill="{MUTED}">Y</text>',
        f'<polyline points="{_pts(lin)}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>',
        f'<polyline points="{_pts(ptp)}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
        _point(s1, "start", -8, -8, "end"),
        _point(t1, "target", 8, -8),
    ]
    fa, _ = _timed(lin, [1.0] * (len(lin) - 1), n, 0.08, 0.6)
    fb, _ = _timed(ptp, [1.0] * (len(ptp) - 1), n, 0.08, 0.55)
    body += [_dot(fb, dur, ACCENT2, 6), _dot(fa, dur, ACCENT)]
    body.append(f'<text x="{px + 10}" y="{top + 38}" font-size="10" fill="{MUTED}">the start does not matter</text>')

    # relative: two commands with the same distance add up
    px = panels[1][0]
    s2 = (px + 40, top + 190)
    dv = (70.0, -55.0)
    t2a = (s2[0] + dv[0], s2[1] + dv[1])
    t2b = (t2a[0] + dv[0], t2a[1] + dv[1])
    lin1, ptp1 = both(s2, t2a, 18)
    lin2, ptp2 = both(t2a, t2b, 18)
    body += [
        f'<polyline points="{_pts(lin1 + lin2[1:])}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>',
        f'<polyline points="{_pts(ptp1 + ptp2[1:])}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
        _arrow((s2[0], s2[1] + 22), (t2a[0], t2a[1] + 22), WARN, 1.4),
        f'<text x="{s2[0] + 40}" y="{s2[1] + 30}" font-size="10" fill="{WARN}">Distance</text>',
        _arrow((t2a[0], t2a[1] + 22), (t2b[0], t2b[1] + 22), WARN, 1.4),
        f'<text x="{t2a[0] + 40}" y="{t2a[1] + 30}" font-size="10" fill="{WARN}">Distance</text>',
        _point(s2, "start", -8, -8, "end"),
        _point(t2a, "1st target", -8, -10, "end"),
        _point(t2b, "2nd target", 8, -8),
    ]
    fa, _ = _timed(lin1 + lin2[1:], [1.0] * (len(lin1) + len(lin2) - 2), n, 0.08, 0.7)
    fb, _ = _timed(ptp1 + ptp2[1:], [1.0] * (len(ptp1) + len(ptp2) - 2), n, 0.08, 0.66)
    body += [_dot(fb, dur, ACCENT2, 6), _dot(fa, dur, ACCENT)]
    body.append(f'<text x="{px + 10}" y="{top + 38}" font-size="10" fill="{MUTED}">two commands: the distances add up</text>')

    # offset: reference with tool axes, offset along the tool axes
    px = panels[2][0]
    ref = (px + 150, top + 175)
    ang = 35.0
    off = (0.0, 85.0)  # along tool Y in this top view
    r = math.radians(ang)
    tgt = (ref[0] + off[0] * math.cos(r) - off[1] * math.sin(r), ref[1] - off[0] * math.sin(r) - off[1] * math.cos(r))
    s3 = (px + 50, top + 80)
    lin, ptp = both(s3, tgt, -18)
    body += [
        f'<rect x="{ref[0] - 16:.1f}" y="{ref[1] - 10:.1f}" width="32" height="20" rx="3" fill="{PART}" opacity="0.6" transform="rotate({-ang} {ref[0]:.1f} {ref[1]:.1f})"/>',
        _axes(ref, ang, 34, "#8250df", ("tool X", "tool Y")),
        _arrow(ref, tgt, WARN, 1.6, "4 3"),
        f'<text x="{(ref[0] + tgt[0]) / 2 - 8:.1f}" y="{(ref[1] + tgt[1]) / 2 + 4:.1f}" text-anchor="end" font-size="10" fill="{WARN}">Offset</text>',
        f'<polyline points="{_pts(lin)}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>',
        f'<polyline points="{_pts(ptp)}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
        _point(ref, "ReferencePosition", 0, 30, "middle", MUTED),
        _point(s3, "start", -8, -8, "end"),
        _point(tgt, "target", 8, -6),
    ]
    fa, _ = _timed(lin, [1.0] * (len(lin) - 1), n, 0.08, 0.6)
    fb, _ = _timed(ptp, [1.0] * (len(ptp) - 1), n, 0.08, 0.55)
    body += [_dot(fb, dur, ACCENT2, 6), _dot(fa, dur, ACCENT)]
    body.append(f'<text x="{px + 10}" y="{top + 38}" font-size="10" fill="{MUTED}">ReferenceType TOOL: along the tool axes</text>')

    body.append(_legend(20, h - 46, [(ACCENT, "Linear blocks: straight line", False), (ACCENT2, "Direct blocks: joint-interpolated curve", True)]))
    body.append(f'<text x="20" y="{h - 18}" font-size="11" fill="{MUTED}">The target is the same for the Linear and the Direct variant; only the path to it differs.</text>')
    return card(w, h, "".join(body), "Absolute, relative and offset target")


# ------------------------------------------------------------------ circle modes


def am_circle_modes() -> str:
    """The four meanings of AuxPoint (CircMode), with start, end and the resulting arc."""
    w, h = 760, 380
    dur = 8.0
    n = 160
    body = [_title("CircMode: what AuxPoint means – the robot moves from the start on the arc")]
    pw, top, ph = 176.0, 48.0, 250.0
    xs = [20.0 + i * (pw + 8) for i in range(4)]
    names = ["BORDER", "CENTER", "CENTER_WITH_ANGLE", "RADIUS"]
    notes = [
        ["AuxPoint lies on the arc", "between start and EndPoint"],
        ["AuxPoint = centre,", "the arc ends at EndPoint"],
        ["AuxPoint = centre, Angle [°]", "in CircPlane; EndPoint ignored"],
        ["length of AuxPoint = radius,", "AuxPoint stands on the plane"],
    ]
    for x, name, note in zip(xs, names, notes):
        body.append(f'<rect x="{x}" y="{top}" width="{pw}" height="{ph}" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(f'<text x="{x + 10}" y="{top + 20}" font-size="12" font-weight="600" fill="{INK}">{name}</text>')
        for k, line in enumerate(note):
            body.append(f'<text x="{x + 10}" y="{top + ph + 18 + 14 * k}" font-size="11" fill="{MUTED}">{escape(line)}</text>')
    r = 62.0
    for i, x in enumerate(xs):
        c = (x + pw / 2, top + 150)
        a0, a1 = 200.0, -20.0  # clockwise over the top
        if i == 2:
            a1 = 200.0 - 135.0
        arc = _arc(c, r, a0, a1)
        start, end = arc[0], arc[-1]
        body.append(f'<polyline points="{_pts(arc)}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>')
        if i == 0:
            aux = _arc(c, r, 125, 125, 1)[0]
            body.append(_point(aux, "AuxPoint", 0, -12, "middle", WARN))
            body.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="2" fill="{MUTED}"/>')
            body.append(f'<text x="{c[0]:.1f}" y="{c[1] + 14:.1f}" text-anchor="middle" font-size="10" fill="{MUTED}">centre follows</text>')
        elif i == 1:
            other = _arc(c, r, a0, 340.0)
            body.append(f'<polyline points="{_pts(other)}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4 4"/>')
            body.append(f'<text x="{c[0]:.1f}" y="{c[1] + r + 16:.1f}" text-anchor="middle" font-size="10" fill="{MUTED}">other PathChoice</text>')
            for p in (start, end):
                body.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="{WARN}" stroke-dasharray="3 3"/>')
            body.append(_point(c, "AuxPoint", 0, -10, "middle", WARN))
        elif i == 2:
            for p in (start, end):
                body.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="{WARN}" stroke-dasharray="3 3"/>')
            mark = _arc(c, 22, a0, a1, 20)
            body.append(f'<polyline points="{_pts(mark)}" fill="none" stroke="{WARN}" stroke-width="1.5"/>')
            body.append(f'<text x="{c[0] - 4:.1f}" y="{c[1] - 26:.1f}" text-anchor="middle" font-size="10" fill="{WARN}">Angle</text>')
            body.append(_point(c, "AuxPoint", 0, 16, "middle", WARN))
        else:
            body.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1] - r:.1f}" stroke="{WARN}" stroke-dasharray="3 3"/>')
            body.append(f'<text x="{c[0] + 5:.1f}" y="{c[1] - r / 2:.1f}" font-size="10" fill="{WARN}">r = |AuxPoint|</text>')
            body.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="7" fill="{WHITE}" stroke="{WARN}" stroke-width="1.5"/>')
            body.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="2" fill="{WARN}"/>')
            body.append(f'<text x="{c[0]:.1f}" y="{c[1] + 20:.1f}" text-anchor="middle" font-size="10" fill="{WARN}">AuxPoint ⊥ plane</text>')
        body.append(_point(start, "start", 0, 18, "middle"))
        body.append(_point(end, "end" if i == 2 else "EndPoint", 0, 18, "middle"))
        frames, _ = _timed(arc, [1.0] * (len(arc) - 1), n, 0.1, 0.75)
        body.append(_dot(frames, dur, ACCENT, 7))
    body.append(
        f'<text x="20" y="{h - 14}" font-size="11" fill="{MUTED}">PathChoice (CLOCKWISE / COUNTERCLOCKWISE) chooses the direction where the points leave it open. A robot supports at least one CircMode.</text>'
    )
    return card(w, h, "".join(body), "Circle modes")


# ------------------------------------------------------------------ approach and depart


def _corner_path(points: list[Pt], radii: list[float], curved: dict[int, float] | None = None) -> tuple[list[Pt], list[float]]:
    """Polyline through points with rounded inner corners (radius per inner point) and speed per piece.

    ``curved`` maps a segment index to a sideways bulge: that segment is drawn as a curve (joint
    interpolated). Returns the path and the segment index of every piece (for the speed)."""
    curved = curved or {}
    seg_pts: list[list[Pt]] = []
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        if i in curved:
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            ctrl = (mid[0] - dy / L * curved[i], mid[1] + dx / L * curved[i])
            seg_pts.append(_bezier(a, ctrl, b, 40))
        else:
            seg_pts.append(_line(a, b, 20))
    out: list[Pt] = []
    seg_of: list[int] = []
    for i, sp in enumerate(seg_pts):
        pts = sp
        if i > 0 and radii[i - 1] > 0:  # cut the beginning of this segment
            pts = [p for p in pts if math.dist(p, points[i]) >= radii[i - 1]]
        if i < len(seg_pts) - 1 and radii[i] > 0:  # cut the end before the next corner
            pts = [p for p in pts if math.dist(p, points[i + 1]) >= radii[i]]
        if out and i > 0 and radii[i - 1] > 0:
            blend = _bezier(out[-1], points[i], pts[0], 16)[1:-1]
            for p in blend:
                out.append(p)
                seg_of.append(i - 1)
        for p in pts if not out else (pts if out[-1] != pts[0] else pts[1:]):
            out.append(p)
            seg_of.append(i)
    return out, seg_of[1:]


def am_approach_depart() -> str:
    """Approach: auxiliary point before the target, then straight in; depart: straight out, then to the target."""
    w, h = 760, 420
    dur = 11.0
    n = 260
    body = [_title("Approach and depart in one command – side view")]
    floor = 300.0
    slow = 0.3
    for px, kind in ((20.0, "approach"), (395.0, "depart")):
        pw = 345.0
        body.append(f'<rect x="{px}" y="44" width="{pw}" height="{floor - 30}" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(f'<rect x="{px}" y="{floor - 6}" width="{pw}" height="6" fill="{MUTED}"/>')
        if kind == "approach":
            start, target = (px + 50, 90.0), (px + 225, floor - 40)
            aux = (target[0], target[1] - 120)
            pts = [start, aux, target]
            fast_seg, slow_seg = 0, 1
            label = "MC_MoveApproach…: to TargetPosition + Offset, then straight in"
            fixture = target
        else:
            start, target = (px + 85, floor - 40), (px + 295, 90.0)
            aux = (start[0], start[1] - 120)
            pts = [start, aux, target]
            fast_seg, slow_seg = 1, 0
            label = "MC_MoveDepart…: straight out by Offset, then to TargetPosition"
            fixture = start
        body.append(f'<text x="{px + 10}" y="64" font-size="13" font-weight="600" fill="{INK}">{"Approach" if kind == "approach" else "Depart"}</text>')
        body.append(f'<text x="{px + 10}" y="{floor + 20}" font-size="11" fill="{MUTED}">{escape(label)}</text>')
        body.append(f'<rect x="{fixture[0] - 34}" y="{fixture[1] + 12}" width="68" height="{floor - fixture[1] - 18}" fill="{WHITE}" stroke="{MUTED}"/>')
        body.append(f'<rect x="{fixture[0] - 14}" y="{fixture[1] + 2}" width="28" height="12" rx="2" fill="{PART}"/>')
        radius = 30.0
        body.append(f'<circle cx="{aux[0]:.1f}" cy="{aux[1]:.1f}" r="{radius}" fill="none" stroke="{MUTED}" stroke-dasharray="3 4"/>')
        body.append(f'<text x="{aux[0]:.1f}" y="{aux[1] - radius - 6:.1f}" text-anchor="middle" font-size="10" fill="{MUTED}">AuxCornerDistance</text>')
        off_from = target if kind == "approach" else start
        body.append(_arrow((off_from[0] - 44, off_from[1]), (aux[0] - 44, aux[1]), WARN, 1.4))
        body.append(f'<text x="{off_from[0] - 50:.1f}" y="{(off_from[1] + aux[1]) / 2:.1f}" text-anchor="end" font-size="10" fill="{WARN}">Offset</text>')
        lin, seg_l = _corner_path(pts, [radius])
        ptp, seg_p = _corner_path(pts, [radius], {fast_seg: 38.0 if kind == "approach" else -38.0})
        body.append(f'<polyline points="{_pts(lin)}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>')
        body.append(f'<polyline points="{_pts(ptp)}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>')
        mid_slow = ((pts[slow_seg][0] + pts[slow_seg + 1][0]) / 2, (pts[slow_seg][1] + pts[slow_seg + 1][1]) / 2)
        body.append(f'<text x="{mid_slow[0] + 10:.1f}" y="{mid_slow[1] + 4:.1f}" font-size="10" fill="{INK}">slow:</text>')
        body.append(f'<text x="{mid_slow[0] + 10:.1f}" y="{mid_slow[1] + 17:.1f}" font-size="10" fill="{INK}">VelocityCoefficient</text>')
        body.append(_point(start, "start", -8, -8, "end"))
        body.append(_point(aux, "aux. point", -8, -10, "end"))
        if kind == "approach":
            body.append(_point(target, "TargetPosition", 8, -8))
        else:
            body.append(_point(target, "TargetPosition", 0, 20, "middle"))
        fa, _ = _timed(lin, [1.0 if s == fast_seg else slow for s in seg_l], n, 0.06, 0.8)
        fb, _ = _timed(ptp, [1.0 if s == fast_seg else slow for s in seg_p], n, 0.06, 0.74)
        body += [_dot(fb, dur, ACCENT2, 6), _dot(fa, dur, ACCENT)]
    body.append(_legend(20, floor + 52, [(ACCENT, "…LinearFB: both segments straight", False), (ACCENT2, "…DirectFB: the free segment joint-interpolated", True)]))
    body.append(f'<text x="20" y="{floor + 78}" font-size="11" fill="{MUTED}">The corner at the auxiliary point is rounded within AuxCornerDistance (0 = exact stop there).</text>')
    body.append(f'<text x="20" y="{floor + 96}" font-size="11" fill="{MUTED}">The straight segment near the part runs at VelocityCoefficient × VelocityRate (here 0.3).</text>')
    return card(w, h, "".join(body), "Approach and depart")


# ------------------------------------------------------------------ pick and place


def am_pick_place() -> str:
    """One pick and place command: up, across, down, with rounded corners and slower straight segments."""
    w, h = 760, 450
    dur = 11.0
    n = 260
    slow = 0.35
    body = [_title("Pick and place in one command – side view")]
    floor = 300.0
    start, target = (130.0, floor - 40), (620.0, floor - 40)
    aux1, aux2 = (start[0], start[1] - 150), (target[0], target[1] - 150)
    r1, r2 = 45.0, 30.0
    body.append(f'<rect x="20" y="{floor}" width="720" height="6" fill="{MUTED}"/>')
    for p, name in ((start, "pick station"), (target, "place station")):
        body.append(f'<rect x="{p[0] - 50}" y="{p[1] + 12}" width="100" height="{floor - p[1] - 12}" fill="{FILL}" stroke="{MUTED}"/>')
        body.append(f'<text x="{p[0]}" y="{floor + 20}" text-anchor="middle" font-size="11" fill="{MUTED}">{name}</text>')
    pts = [start, aux1, aux2, target]
    lin, seg_l = _corner_path(pts, [r1, r2])
    ptp, seg_p = _corner_path(pts, [r1, r2], {1: -55.0})
    body += [
        f'<circle cx="{aux1[0]}" cy="{aux1[1]}" r="{r1}" fill="none" stroke="{MUTED}" stroke-dasharray="3 4"/>',
        f'<circle cx="{aux2[0]}" cy="{aux2[1]}" r="{r2}" fill="none" stroke="{MUTED}" stroke-dasharray="3 4"/>',
        f'<text x="{aux1[0]}" y="{aux1[1] - r1 - 6}" text-anchor="middle" font-size="10" fill="{MUTED}">AuxCornerDistance_1</text>',
        f'<text x="{aux2[0]}" y="{aux2[1] - r2 - 6}" text-anchor="middle" font-size="10" fill="{MUTED}">AuxCornerDistance_2</text>',
        _arrow((start[0] - 62, start[1]), (aux1[0] - 62, aux1[1]), WARN, 1.4),
        f'<text x="{start[0] - 68}" y="{(start[1] + aux1[1]) / 2 + 30}" text-anchor="end" font-size="10" fill="{WARN}">DepartOffset</text>',
        _arrow((target[0] + 62, target[1]), (aux2[0] + 62, aux2[1]), WARN, 1.4),
        f'<text x="{target[0] + 68}" y="{(target[1] + aux2[1]) / 2 + 30}" font-size="10" fill="{WARN}">ApproachOffset</text>',
        f'<polyline points="{_pts(lin)}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>',
        f'<polyline points="{_pts(ptp)}" fill="none" stroke="{ACCENT2}" stroke-width="2" stroke-dasharray="6 4"/>',
        _point(start, "start (actual position)", 10, 4),
        _point(aux1, "aux. point 1", -10, -8, "end"),
        _point(aux2, "aux. point 2", 10, -8),
        _point(target, "TargetPosition", -10, 4, "end"),
    ]
    fa, va = _timed(lin, [slow if s != 1 else 1.0 for s in seg_l], n, 0.05, 0.85)
    fb, vb = _timed(ptp, [slow if s != 1 else 1.0 for s in seg_p], n, 0.05, 0.8)
    # carried part on the linear variant
    pv = ";".join(f"{x - start[0]:.1f},{y - start[1]:.1f}" for x, y in fa)
    body.append(
        f'<g><rect x="{start[0] - 14}" y="{start[1] + 2}" width="28" height="12" rx="2" fill="{PART}"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{pv}" dur="{dur}s" repeatCount="indefinite"/></g>'
    )
    body += [_dot(fb, dur, ACCENT2, 6), _dot(fa, dur, ACCENT)]
    # speed over time
    gx, gy, gw, gh = 70.0, floor + 52, 620.0, 56.0
    for v, color in ((va, ACCENT), (vb, ACCENT2)):
        line = " ".join(f"{gx + gw * i / n:.1f},{gy + gh - gh * 0.9 * vi:.1f}" for i, vi in enumerate(v))
        body.append(f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2"/>')
    body += [
        f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>',
        f'<text x="{gx - 8}" y="{gy + 10}" text-anchor="end" font-size="11" fill="{MUTED}">v</text>',
        f'<text x="{gx + gw}" y="{gy + gh + 14}" text-anchor="end" font-size="11" fill="{MUTED}">t</text>',
        f'<text x="{gx + 8}" y="{gy - 4}" font-size="10" fill="{MUTED}">speed: up and down slower (VelocityCoefficient), no stop at the rounded corners</text>',
        f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{WARN}" stroke-width="2">'
        f'<animate attributeName="x1" from="{gx}" to="{gx + gw}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{gx}" to="{gx + gw}" dur="{dur}s" repeatCount="indefinite"/></line>',
    ]
    body.append(_legend(20, h - 12, [(ACCENT, "MC_MovePickPlaceLinearFB: transfer straight", False), (ACCENT2, "MC_MovePickPlaceDirectFB: transfer joint-interpolated", True)]))
    return card(w, h, "".join(body), "Pick and place in one command")


# ------------------------------------------------------------------ cam


def am_cam() -> str:
    """Cam blocks: the robot switches an output at a distance from the start or from the end of the motion."""
    w, h = 760, 420
    dur = 9.0
    n = 270
    t0, t1 = 0.08, 0.8
    body = [_title("Cam blocks: the robot controller switches an output at a point of the path")]

    # linear: 600 mm, TriggerDistance 150 mm from the start, TriggerDelay 300 ms
    y = 100.0
    x0, x1 = 60.0, 600.0
    lin = _line((x0, y), (x1, y), 60)
    fl, _ = _timed(lin, [1.0] * 60, n, t0, t1)
    x_trig = x0 + (x1 - x0) * 150 / 600
    k_trig = next(k for k, p in enumerate(fl) if p[0] >= x_trig)
    k_on = min(n, k_trig + int(0.05 * n))  # TriggerDelay: a short time after the point
    x_on = fl[k_on][0]
    body += [
        f'<text x="20" y="62" font-size="12" font-weight="600" fill="{INK}">MC_MoveLinearCamFB – RelativePosition = FALSE: TriggerDistance [mm] from the start</text>',
        f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ACCENT}" stroke-width="3"/>',
        _point((x0, y), "start", 0, 24, "middle"),
        _point((x1, y), "Position", 0, 24, "middle"),
        f'<line x1="{x_trig:.1f}" y1="{y - 16}" x2="{x_trig:.1f}" y2="{y + 16}" stroke="{ACCENT2}" stroke-width="2"/>',
        _arrow((x0, y - 22), (x_trig, y - 22), WARN, 1.3),
        f'<text x="{(x0 + x_trig) / 2:.1f}" y="{y - 28}" text-anchor="middle" font-size="10" fill="{WARN}">TriggerDistance 150 mm</text>',
        f'<line x1="{x_on:.1f}" y1="{y - 10}" x2="{x_on:.1f}" y2="{y + 28}" stroke="{ACCENT2}" stroke-width="1.5" stroke-dasharray="3 3"/>',
        f'<text x="{x_on + 4:.1f}" y="{y + 40}" font-size="10" fill="{ACCENT2}">+ TriggerDelay [ms]: output switches</text>',
        _dot(fl, dur, INK, 9),
        f'<text x="650" y="{y - 12}" font-size="11" fill="{MUTED}">output</text>',
        _lamp((668.0, y + 6), k_on / n, 0.97, dur),
    ]

    # circular: half circle, RelativePosition TRUE, 25 % before the end
    c, r = (330.0, 335.0), 120.0
    arc = _arc(c, r, 180.0, 0.0, 90)
    fc, _ = _timed(arc, [1.0] * 90, n, t0, t1)
    trig = _arc(c, r, 180.0 * 0.25, 180.0 * 0.25, 1)[0]
    k_c = next(k for k, p in enumerate(fc) if k > n * t0 and p[0] >= trig[0] - 0.01)
    rest = _arc(c, r, 45.0, 0.0, 20)
    body += [
        f'<text x="20" y="180" font-size="12" font-weight="600" fill="{INK}">MC_MoveCircularCamFB – RelativePosition = TRUE: TriggerDistance [%] before the end</text>',
        f'<polyline points="{_pts(arc)}" fill="none" stroke="{ACCENT}" stroke-width="3"/>',
        f'<polyline points="{_pts([(p[0] + 12 * math.cos(math.radians(45 - 45 * i / 20)), p[1] - 12 * math.sin(math.radians(45 - 45 * i / 20))) for i, p in enumerate(rest)])}" fill="none" stroke="{WARN}" stroke-width="1.3"/>',
        f'<text x="{trig[0] + 30:.1f}" y="{trig[1] - 8:.1f}" font-size="10" fill="{WARN}">TriggerDistance 25 %</text>',
        f'<line x1="{c[0] + (r - 14) * math.cos(math.radians(45)):.1f}" y1="{c[1] - (r - 14) * math.sin(math.radians(45)):.1f}" '
        f'x2="{c[0] + (r + 14) * math.cos(math.radians(45)):.1f}" y2="{c[1] - (r + 14) * math.sin(math.radians(45)):.1f}" stroke="{ACCENT2}" stroke-width="2"/>',
        _point(arc[0], "start", 0, 20, "middle"),
        _point(arc[-1], "EndPoint", 0, 20, "middle"),
        _dot(fc, dur, INK, 9),
        f'<text x="650" y="{c[1] - 92}" font-size="11" fill="{MUTED}">output</text>',
        _lamp((668.0, c[1] - 74), k_c / n, 0.97, dur),
    ]
    body.append(f'<text x="20" y="{h - 30}" font-size="11" fill="{MUTED}">Index selects the output byte, OutputBitmask the bits that may change, Value their new state.</text>')
    body.append(f'<text x="20" y="{h - 12}" font-size="11" fill="{MUTED}">TriggerDistance: [mm] for MC_MoveLinearCamFB, [%] of the motion for MC_MoveCircularCamFB and MC_MoveDirectCamFB.</text>')
    return card(w, h, "".join(body), "Cam blocks")
