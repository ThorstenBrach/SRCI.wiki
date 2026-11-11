"""Figures of block pages of the group Additional, part b (used as {{figure NAME}}).

AbortMeasuringInput, AvoidSingularity, CallSubprogram and the cyclic subprogram data,
StopSubprogram, CollisionDetection, OpenBrake, PathAccuracyMode, SafeReferencing and
SoftSwitchTcp. Same style as figures.py: SVG with SMIL animations on a light card, computed
geometry.
"""

from __future__ import annotations

import math
from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = [
    "fbb_abort_measuring",
    "fbb_wrist_singularity",
    "fbb_subprogram_data",
    "fbb_stop_subprogram",
    "fbb_collision_press_in",
    "fbb_open_brake",
    "fbb_path_accuracy",
    "fbb_safe_referencing",
    "fbb_soft_switch",
]

PART = "#bf8700"
MONO = "Consolas, Menlo, monospace"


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


def _title(text: str, sub: str = "") -> str:
    s = f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">{escape(text)}</text>'
    if sub:
        s += f'<text x="20" y="47" font-size="12" fill="{MUTED}">{escape(sub)}</text>'
    return s


def _text(x: float, y: float, text: str, size: float = 12, fill: str = INK, anchor: str = "start", extra: str = "", mono: bool = False, bold: bool = False) -> str:
    fam = f' font-family="{MONO}"' if mono else ""
    wt = ' font-weight="600"' if bold else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{fam}{wt}>{escape(text)}{extra}</text>'


def _captions(x: float, y: float, steps: list[tuple[float, float, str]], dur: float, size: float = 13, fill: str = INK) -> str:
    """One caption per interval of the loop, shown only in its interval."""
    return "".join(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="600" fill="{fill}" opacity="0">{escape(text)}{_show(t0, t1, dur)}</text>'
        for t0, t1, text in steps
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


def _move(points: list[tuple[float, float]], dur: float) -> str:
    """animateTransform (translate) through the points, one per frame."""
    vals = ";".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'


def _arrow_defs(mid: str, color: str) -> str:
    return (
        f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>'
    )


def _segments(n: int, plan: list[tuple[float, float, tuple[float, float], tuple[float, float]]]) -> list[tuple[float, float]]:
    """Positions for n+1 frames: plan = (t0, t1, from, to); trapezoidal profile in each segment, hold between."""
    pts = []
    for k in range(n + 1):
        t = k / n
        pos = plan[0][2]
        for t0, t1, a, b in plan:
            if t >= t0:
                s = _profile((t - t0) / (t1 - t0), 0.3)
                pos = (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)
        pts.append(pos)
    return pts


# ------------------------------------------------------------------ MC_AbortMeasuringInputFB


def fbb_abort_measuring() -> str:
    """A search motion ends without a sensor edge; AbortMeasuringInput ends the waiting measurement."""
    w, h = 760, 390
    dur = 12.0
    n = 240
    t_go, t_end = 0.06, 0.42
    t_abort, t_ack = 0.52, 0.58
    x0, x1 = 90.0, 560.0
    body = [_title("No part found: the measurement waits until it is aborted",
                   "MC_MeasuringInputFB waits for an edge that never comes; it has no timeout of its own")]
    # rail, expected part, sensor
    body.append(f'<rect x="40" y="70" width="680" height="6" rx="2" fill="{LINE}"/>')
    body.append(f'<rect x="420" y="128" width="90" height="28" rx="3" fill="none" stroke="{PART}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    body.append(_text(465, 172, "part expected here – missing", 11, PART, "middle"))
    body.append(f'<rect x="{x1 + 50}" y="190" width="20" height="14" rx="2" fill="{MUTED}"/>')
    body.append(f'<line x1="{x1 + 60}" y1="190" x2="{x1 + 60}" y2="140" stroke="{LINE}" stroke-width="3" stroke-dasharray="4 3"/>')
    body.append(_text(x1 + 76, 202, "sensor: no edge", 11, MUTED))
    xs = [(x0 + (x1 - x0) * _profile((k / n - t_go) / (t_end - t_go), 0.3), 0.0) for k in range(n + 1)]
    body.append(
        f'<g>{_move(xs, dur)}'
        f'<rect x="-8" y="74" width="16" height="40" fill="{INK}"/>'
        f'<rect x="-26" y="110" width="52" height="8" rx="2" fill="{ACCENT}"/>'
        f'<line x1="26" y1="122" x2="60" y2="122" stroke="{WARN}" stroke-width="2" stroke-dasharray="3 3"/>'
        f"</g>"
    )
    body.append(f'<line x1="{x0}" y1="230" x2="{x1}" y2="230" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="6 4"/>')
    body.append(_text(x0, 222, "search motion (e.g. MoveLinearAbsolute) to its end point", 11, ACCENT))
    body.append(_captions(20, 262, [
        (0.0, t_go, "MeasuringInput is active: it waits for the sensor edge."),
        (t_go, t_end, "The search motion runs – the sensor does not switch."),
        (t_end, t_abort, "The motion is Done, the measuring block still waits (Busy)."),
        (t_abort, t_ack, "MC_AbortMeasuringInputFB with MeasuringID = OutCmd.MeasuringID of the probe."),
        (t_ack, 1.0, "The probe reports CommandAborted, no position: report \"part not found\"."),
    ], dur))
    lx, lw, y0 = 300.0, 430.0, 280
    body.append(_trace(lx, y0, lw, "search motion Done", [(t_end, 0.97)]))
    body.append(_trace(lx, y0 + 20, lw, "sensor input", [], WARN))
    body.append(_trace(lx, y0 + 40, lw, "MeasuringInput.Busy", [(0.01, t_ack)]))
    body.append(_trace(lx, y0 + 60, lw, "MeasuringInput.CommandAborted", [(t_ack, 0.97)], WARN))
    body.append(_trace(lx, y0 + 80, lw, "AbortMeasuringInput.Done", [(t_ack + 0.02, 0.97)]))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 96, dur))
    return card(w, h, "".join(body), "Abort a measurement")


# ------------------------------------------------------------------ MC_AvoidSingularityFB


def fbb_wrist_singularity() -> str:
    """Wrist singularity: J4 and J6 on one line at J5 = 0; how fast J4 must turn near it."""
    w, h = 760, 380
    body = [_title("Wrist singularity: axes 4 and 6 on one line",
                   "computed for a spherical wrist; the tool orientation moves on a straight line past J5 = 0")]

    def wrist(cx: float, cy: float, q5_deg: float, label: str) -> str:
        q5 = math.radians(q5_deg)
        ex, ey = cx + 70 * math.cos(q5), cy + 70 * math.sin(q5)
        s = [
            f'<line x1="{cx - 130}" y1="{cy}" x2="{cx + 120}" y2="{cy}" stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="6 4"/>',
            f'<line x1="{cx - 130}" y1="{cy}" x2="{cx}" y2="{cy}" stroke="{INK}" stroke-width="12" stroke-linecap="round" opacity="0.85"/>',
            f'<line x1="{cx - 40 * math.cos(q5):.1f}" y1="{cy - 40 * math.sin(q5):.1f}" x2="{ex + 50 * math.cos(q5):.1f}" y2="{ey + 50 * math.sin(q5):.1f}" stroke="{ACCENT2}" stroke-width="1.5" stroke-dasharray="3 3"/>',
            f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="9" stroke-linecap="round" opacity="0.85"/>',
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="#ffffff" stroke="{INK}" stroke-width="2"/>',
            f'<rect x="{ex - 5:.1f}" y="{ey - 5:.1f}" width="10" height="10" fill="{ACCENT}" transform="rotate({q5_deg:.1f} {ex:.1f} {ey:.1f})"/>',
            _text(cx - 130, cy - 14, "J4 axis (forearm)", 11, ACCENT),
            _text(cx - 8, cy + 24, "J5", 11, INK, "end"),
            _text(cx - 160, cy - 40, label, 12, INK, bold=True),
        ]
        if q5_deg:
            s.append(_text(ex + 50 * math.cos(q5) + 4, ey + 50 * math.sin(q5) + 4, "J6 axis", 11, ACCENT2))
        else:
            s.append(_text(cx + 20, cy + 22, "J6 axis = J4 axis", 11, WARN))
        return "".join(s)

    body.append(wrist(200, 130, 35, "J5 = 35°: J4 and J6 turn about different axes"))
    body.append(wrist(200, 270, 0, "J5 = 0°: J4 and J6 turn about the same axis"))
    body.append(_text(40, 330, "A turn of the tool about this axis can be split between", 11, MUTED))
    body.append(_text(40, 346, "J4 and J6 in any way – the controller has no unique solution.", 11, MUTED))
    # plot of J4 over the path
    gx, gy, gw, gh = 420, 80, 310, 210
    body.append(f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>')
    body.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>')
    for deg in (0, 90, 180):
        y = gy + gh - gh * deg / 180
        body.append(f'<line x1="{gx - 4}" y1="{y:.1f}" x2="{gx + gw}" y2="{y:.1f}" stroke="{LINE}"/>')
        body.append(_text(gx - 8, y + 4, f"{deg}°", 10, MUTED, "end"))
    body.append(_text(gx, gy - 10, "J4 needed to keep the tool orientation", 11, INK))
    body.append(_text(gx + gw, gy + gh + 32, "position along the path →", 11, MUTED, "end"))
    body.append(f'<line x1="{gx + gw / 2}" y1="{gy}" x2="{gx + gw / 2}" y2="{gy + gh}" stroke="{WARN}" stroke-dasharray="3 3"/>')
    body.append(_text(gx + gw / 2, gy + gh + 16, "closest to J5 = 0", 11, WARN, "middle"))
    body.append(_text(gx + gw - 150, gy + 14, "smallest J5 on the path:", 11, INK))
    for k, (eps, color, label) in enumerate(((0.30, ACCENT2, "17°"), (0.10, ACCENT, "6°"), (0.02, WARN, "1°: J4 turns 180° at once"))):
        pts = []
        for i in range(201):
            s = -1.0 + 2.0 * i / 200
            q4 = math.degrees(math.atan2(eps, s))
            pts.append(f"{gx + gw * i / 200:.1f},{gy + gh - gh * q4 / 180:.1f}")
        body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2"/>')
        ly = gy + 32 + 17 * k
        body.append(f'<line x1="{gx + gw - 150}" y1="{ly - 4}" x2="{gx + gw - 128}" y2="{ly - 4}" stroke="{color}" stroke-width="2"/>')
        body.append(_text(gx + gw - 122, ly, label, 11, color))
    body.append(_text(420, 335, "The closer the path passes, the faster J4 (and J6) must turn.", 12, INK))
    body.append(_text(420, 352, "Mode chooses how the robot handles this (table below).", 12, INK))
    return card(w, h, "".join(body), "Wrist singularity")


# ------------------------------------------------------------------ CallSubprogram and the cyclic data


def fbb_subprogram_data() -> str:
    """CallSubprogram: call data, progress, cyclic 26-byte data in both directions, return data."""
    w, h = 760, 450
    dur = 14.0
    xp, xr = 120.0, 640.0
    mid = (xp + xr) / 2
    body = [_arrow_defs("fbbA", INK), _title("Data of a subprogram call between PLC and robot controller")]
    for x, name, sub, col in ((xp, "PLC (client)", "your program", ACCENT), (xr, "robot controller", "subprogram JobID 12", ACCENT2)):
        body.append(f'<rect x="{x - 95}" y="44" width="190" height="40" rx="6" fill="{FILL}" stroke="{col}" stroke-width="1.5"/>')
        body.append(_text(x, 61, name, 13, col, "middle", bold=True))
        body.append(_text(x, 77, sub, 11, MUTED, "middle"))
        body.append(f'<line x1="{x}" y1="84" x2="{x}" y2="{h - 20}" stroke="{LINE}" stroke-width="2"/>')
    events = [
        (0.04, 110, "→", "MC_CallSubprogramFB: JobID, Data[0..189] (up to 190 bytes)", ACCENT),
        (0.12, 140, "←", "CommandBuffered, ParameterAccepted", ACCENT2),
        (0.18, 170, "←", "InProgress = TRUE, OutCmd.Progress [%]", ACCENT2),
        (0.82, 375, "←", "Done, Valid: OutCmd.ReturnData[0..189] (up to 190 bytes)", ACCENT2),
    ]
    for t, y, d, label, col in events:
        a, b = (xp + 4, xr - 6) if d == "→" else (xr - 4, xp + 6)
        body.append(
            f'<g opacity="0">{_show(t, 0.98, dur)}'
            f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}" stroke="{col}" stroke-width="2" marker-end="url(#fbbA)"/>'
            f'{_text(mid, y - 6, label, 12, INK, "middle")}</g>'
        )
    # cyclic band
    t0, t1 = 0.24, 0.80
    by0, by1 = 190, 350
    body.append(
        f'<g opacity="0">{_show(t0, 0.98, dur)}'
        f'<rect x="{xp + 10}" y="{by0}" width="{xr - xp - 20}" height="{by1 - by0}" rx="6" fill="{FILL}" stroke="{LINE}"/>'
        f'{_text(mid, by0 + 18, "while the subprogram runs: in every telegram (optional cyclic part)", 11, MUTED, "middle")}'
        f'{_text(mid, by0 + 48, "MC_WriteCallSubprogramCyclicFB: ParCmd.Data[0..25] (26 bytes) →", 12, ACCENT, "middle")}'
        f'{_text(mid, by0 + 118, "← MC_ReadCallSubprogramCyclicFB: OutCmd.Data[0..25] (26 bytes)", 12, ACCENT2, "middle")}'
        f'{_text(mid, by0 + 148, "latest value only, no handshake; needs UseCallSubprogram in OptionalCyclic", 11, MUTED, "middle")}'
        f"</g>"
    )
    # moving packets, one per telegram
    period = 0.04
    k = 0
    tt = t0
    while tt + period <= t1:
        for y, a, b, col in ((by0 + 66, xp + 20, xr - 20, ACCENT), (by0 + 92, xr - 20, xp + 20, ACCENT2)):
            ts = tt
            te = tt + period * 1.8
            body.append(
                f'<rect x="-9" y="-5" width="18" height="10" rx="2" fill="{col}" opacity="0">'
                f'<animate attributeName="opacity" values="0;0.85;0.85;0" keyTimes="0;{ts:.4f};{min(te, 0.999):.4f};1" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="translate" values="{a},{y};{a},{y};{b},{y};{b},{y}" keyTimes="0;{ts:.4f};{min(te, 0.999):.4f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
            )
        tt += period * 2
        k += 1
    # progress bar of the subprogram
    px, py, pw = xr + 20, 200, 90
    body.append(_text(px, py - 4, "Progress", 11, MUTED))
    body.append(f'<rect x="{px}" y="{py}" width="{pw}" height="8" rx="2" fill="#ffffff" stroke="{LINE}"/>')
    body.append(
        f'<rect x="{px}" y="{py}" width="0" height="8" rx="2" fill="{ACCENT2}">'
        f'<animate attributeName="width" values="0;0;{pw};{pw};0" keyTimes="0;{0.18};{0.80};0.98;1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    body.append(_text(mid, 410, "To end it early: MC_StopSubprogramFB (e.g. TargetID = OutCmd.InstanceID)", 11, MUTED, "middle"))
    body.append(_text(mid, 426, "– then CommandAborted and no ReturnData.", 11, MUTED, "middle"))
    return card(w, h, "".join(body), "Subprogram data")


# ------------------------------------------------------------------ MC_StopSubprogramFB


def fbb_stop_subprogram() -> str:
    """Three running subprograms and which of them each StopMode stops."""
    w, h = 760, 330
    runs = [("JobID 12", "InstanceID 101"), ("JobID 12", "InstanceID 102"), ("JobID 7", "InstanceID 103")]
    cases = [
        ("STOP_JOB_ID", "TargetID = 12", {0, 1}),
        ("STOP_INSTANCE_ID", "TargetID = 102", {1}),
        ("STOP_ALL_SUBPROGRAMS", "TargetID not used", {0, 1, 2}),
    ]
    body = [_title("Which running subprograms does MC_StopSubprogramFB stop?",
                   "example: three runs started with MC_CallSubprogramFB; the stop is sent at the red line")]
    lx = 30
    cw = 230
    for c, (mode, target, stopped) in enumerate(cases):
        x = 20 + c * (cw + 10)
        body.append(f'<rect x="{x}" y="62" width="{cw}" height="250" rx="6" fill="{FILL}" stroke="{LINE}"/>')
        body.append(_text(x + 12, 84, mode, 12, INK, mono=True, bold=True))
        body.append(_text(x + 12, 102, target, 12, MUTED, mono=True))
        bx, bw = x + 12, cw - 24
        ts = bx + bw * 0.45
        body.append(_text(ts, 300, "stop", 11, WARN, "middle"))
        for r, (job, inst) in enumerate(runs):
            y = 124 + r * 56
            body.append(_text(bx, y + 4, f"{job}, {inst}", 11, INK))
            body.append(f'<line x1="{ts:.1f}" y1="{y + 8}" x2="{ts:.1f}" y2="{y + 46}" stroke="{WARN}" stroke-width="1.5" stroke-dasharray="4 3"/>')
            if r in stopped:
                body.append(f'<rect x="{bx}" y="{y + 12}" width="{ts - bx:.1f}" height="12" rx="3" fill="{ACCENT2}" opacity="0.8"/>')
                body.append(f'<path d="M{ts - 6:.1f},{y + 12} l12,12 M{ts + 6:.1f},{y + 12} l-12,12" stroke="{WARN}" stroke-width="2.5"/>')
                body.append(_text(ts + 12, y + 22, "CommandAborted", 11, WARN))
            else:
                body.append(f'<rect x="{bx}" y="{y + 12}" width="{bw}" height="12" rx="3" fill="{ACCENT2}" opacity="0.8"/>')
                body.append(_text(bx + bw, y + 40, "runs on → Done", 11, ACCENT2, "end"))
    return card(w, h, "".join(body), "Stop subprograms")


# ------------------------------------------------------------------ MC_CollisionDetectionFB


def fbb_collision_press_in() -> str:
    """Collision detection switched off in the sequence for a press-in motion and on again."""
    w, h = 760, 470
    dur = 12.0
    n = 240
    A, B, C, D = (110.0, 90.0), (380.0, 90.0), (380.0, 160.0), (600.0, 90.0)
    plan = [(0.05, 0.28, A, B), (0.34, 0.56, B, C), (0.62, 0.70, C, B), (0.70, 0.88, B, D)]
    pts = _segments(n, plan)
    off0, off1 = 0.31, 0.59
    body = [_arrow_defs("fbbC", MUTED), _title("Press-in with collision detection switched off in the sequence",
                                              "ProcessingMode BUFFERED, SequenceFlag PRIMARY_SEQUENCE: the switch happens between two motions")]
    # fixture
    body.append(f'<rect x="320" y="170" width="44" height="50" fill="{MUTED}" opacity="0.5"/>')
    body.append(f'<rect x="396" y="170" width="44" height="50" fill="{MUTED}" opacity="0.5"/>')
    body.append(f'<rect x="320" y="220" width="120" height="10" fill="{MUTED}" opacity="0.5"/>')
    body.append(_text(450, 210, "fixture: contact is intended", 11, MUTED))
    # path: monitored parts green, unmonitored press-in red dashed
    body.append(f'<polyline points="{A[0]},{A[1]} {B[0]},{B[1]}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>')
    body.append(f'<polyline points="{B[0] + 6},{B[1]} {C[0] + 6},{C[1]}" fill="none" stroke="{WARN}" stroke-width="2" stroke-dasharray="5 4"/>')
    body.append(f'<polyline points="{B[0]},{B[1]} {D[0]},{D[1]}" fill="none" stroke="{ACCENT2}" stroke-width="2"/>')
    body.append(_text(A[0], A[1] - 10, "approach: monitored", 11, ACCENT2))
    body.append(_text(B[0] + 14, 130, "press-in: not monitored", 11, WARN))
    body.append(_text(D[0], D[1] - 10, "depart: monitored", 11, ACCENT2, "end"))
    body.append(
        f'<g>{_move(pts, dur)}'
        f'<rect x="-6" y="-60" width="12" height="40" fill="{INK}" opacity="0.85"/>'
        f'<rect x="-20" y="-22" width="40" height="7" rx="2" fill="{ACCENT}"/>'
        f'<rect x="-10" y="-15" width="20" height="26" rx="2" fill="{PART}" stroke="{INK}"/>'
        f"</g>"
    )
    # sequence of commands in the buffer
    seq = [
        ("MoveLinearAbsolute", "approach", 0.05, off0),
        ("CollisionDetection", "ActivateMonitoring|= FALSE", off0, 0.34),
        ("MoveLinearAbsolute", "press-in", 0.34, off1),
        ("CollisionDetection", "ActivateMonitoring|= TRUE", off1, 0.62),
        ("MoveLinearAbsolute", "depart", 0.62, 0.88),
    ]
    sx, sy, sw, sh, gap = 20, 244, 136, 50, 9
    for i, (name, sub, t0, t1) in enumerate(seq):
        x = sx + i * (sw + gap)
        col = ACCENT if name.startswith("Move") else WARN
        body.append(f'<rect x="{x}" y="{sy}" width="{sw}" height="{sh}" rx="5" fill="#ffffff" stroke="{col}" stroke-width="1.5"/>')
        body.append(
            f'<rect x="{x}" y="{sy}" width="{sw}" height="{sh}" rx="5" fill="{col}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.18;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
        body.append(_text(x + sw / 2, sy + 16, name, 11, INK, "middle", bold=True))
        for j, line in enumerate(sub.split("|")):
            body.append(_text(x + sw / 2, sy + 31 + 13 * j, line, 11, MUTED, "middle"))
        if i:
            body.append(f'<line x1="{x - gap + 1}" y1="{sy + sh / 2}" x2="{x - 1}" y2="{sy + sh / 2}" stroke="{MUTED}" marker-end="url(#fbbC)"/>')
    # torque difference plot
    gx, gy, gw, gh = 230.0, 312.0, 500.0, 90.0
    thr = 0.55
    vals = []
    for k in range(301):
        t = k / 300
        v = 0.0
        moving = any(t0 <= t <= t1 for t0, t1, _, _ in plan)
        if moving:
            v = 0.12 + 0.05 * math.sin(t * 90) + 0.03 * math.sin(t * 233)
        if 0.47 <= t <= 0.56:
            v = 0.12 + 0.8 * max(0.0, math.sin(math.pi * (t - 0.47) / 0.09)) ** 0.6
        vals.append(v)
    p = " ".join(f"{gx + gw * k / 300:.1f},{gy + gh - gh * v:.1f}" for k, v in enumerate(vals))
    body.append(f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>')
    body.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>')
    body.append(f'<rect x="{gx + gw * off0:.1f}" y="{gy}" width="{gw * (off1 - off0):.1f}" height="{gh}" fill="{WARN}" opacity="0.07"/>')
    body.append(f'<line x1="{gx}" y1="{gy + gh - gh * thr:.1f}" x2="{gx + gw}" y2="{gy + gh - gh * thr:.1f}" stroke="{WARN}" stroke-dasharray="5 4"/>')
    body.append(_text(gx + 4, gy + gh - gh * thr - 5, "threshold (Sensitivity: higher = lower threshold)", 10, WARN))
    body.append(f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    body.append(_text(gx - 10, gy + 30, "torque: measured", 12, INK, "end"))
    body.append(_text(gx - 10, gy + 46, "minus model", 12, INK, "end"))
    body.append(_text(gx + gw * 0.52, gy - 6, "contact above the threshold – ignored, detection off", 10, WARN, "middle"))
    body.append(_trace(gx, gy + gh + 14, gw, "monitoring active", [(0.0, off0), (off1, 1.0)]))
    body.append(_cursor(gx, gw, gy - 4, gy + gh + 30, dur))
    body.append(_text(20, h - 14, "Schematic: how the robot compares the torques and scales the threshold is up to the robot controller.", 11, MUTED))
    return card(w, h, "".join(body), "Collision detection and press-in")


# ------------------------------------------------------------------ MC_OpenBrakeFB


def fbb_open_brake() -> str:
    """Brake of J3 released with the drives off: selection, reported state, forearm moved by hand."""
    w, h = 760, 360
    dur = 12.0
    t_en, t_rel, t_m0, t_m1, t_dis, t_cl = 0.10, 0.17, 0.30, 0.55, 0.78, 0.84
    bx, by = 150.0, 250.0
    elbow = (bx + 40, by - 150)
    body = [_title("Release the brake of J3 with the drives off",
                   "ParCmd.RobotAxesBrakeRelease.AxisJ3 = TRUE while Enable is TRUE")]
    body.append(f'<rect x="{bx - 40}" y="{by}" width="80" height="14" fill="{MUTED}"/>')
    body.append(f'<line x1="{bx}" y1="{by}" x2="{elbow[0]}" y2="{elbow[1]}" stroke="{INK}" stroke-width="14" stroke-linecap="round" opacity="0.85"/>')
    body.append(f'<circle cx="{bx}" cy="{by}" r="9" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    # ghost: forearm fallen by its own weight
    ang = 50
    gx2 = elbow[0] + 150 * math.cos(math.radians(ang))
    gy2 = elbow[1] + 150 * math.sin(math.radians(ang))
    body.append(f'<line x1="{elbow[0]}" y1="{elbow[1]}" x2="{gx2:.1f}" y2="{gy2:.1f}" stroke="{WARN}" stroke-width="10" stroke-linecap="round" stroke-dasharray="6 5" opacity="0.45"/>')
    body.append(_text(20, 292, "red dashed: without support the forearm falls by its own weight", 11, WARN))
    # support under the forearm
    body.append(f'<rect x="{elbow[0] + 128}" y="{elbow[1] + 8}" width="12" height="{by + 14 - elbow[1] - 8}" fill="{LINE}" stroke="{MUTED}"/>')
    body.append(_text(elbow[0] + 146, by + 10, "support", 11, MUTED))
    # forearm moved by hand: rotation about the elbow
    kt = f"0;{t_m0:.4f};{t_m1:.4f};1"
    body.append(
        f'<g><animateTransform attributeName="transform" type="rotate" values="0 {elbow[0]} {elbow[1]};0 {elbow[0]} {elbow[1]};-14 {elbow[0]} {elbow[1]};-14 {elbow[0]} {elbow[1]}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<line x1="{elbow[0]}" y1="{elbow[1]}" x2="{elbow[0] + 150}" y2="{elbow[1]}" stroke="{INK}" stroke-width="10" stroke-linecap="round" opacity="0.85"/>'
        f'<rect x="{elbow[0] + 150}" y="{elbow[1] - 9}" width="10" height="18" fill="{ACCENT}"/></g>'
    )
    # brake symbol at J3: closed (ink) / open (warn)
    body.append(
        f'<circle cx="{elbow[0]}" cy="{elbow[1]}" r="11" fill="{INK}" stroke="{INK}" stroke-width="2">'
        f'<animate attributeName="fill" values="{INK};#ffffff;{INK}" keyTimes="0;{t_rel:.4f};{t_cl:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke" values="{INK};{WARN};{INK}" keyTimes="0;{t_rel:.4f};{t_cl:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>'
    )
    body.append(_text(elbow[0] - 16, elbow[1] - 16, "J3", 12, INK, "end", bold=True))
    body.append(_captions(420, 80, [
        (0.0, t_en, "Drives off, all brakes closed."),
        (t_en, t_rel, "Enable: the release of J3 is sent."),
        (t_rel, t_m0, "The robot reports the J3 brake open."),
        (t_m0, t_m1, "The forearm is moved by hand."),
        (t_m1, t_dis, "It stays where it was moved (supported)."),
        (t_dis, t_cl, "Enable = FALSE: the brake is closed."),
        (t_cl, 1.0, "Released = FALSE: the robot may be enabled."),
    ], dur))
    lx, lw, y0 = 600.0, 140.0, 110
    body.append(_trace(lx, y0, lw, "Enable", [(t_en, t_dis)], ACCENT))
    body.append(_trace(lx, y0 + 24, lw, "ParCmd …Release.AxisJ3", [(t_en, 1.0)], ACCENT))
    body.append(_trace(lx, y0 + 48, lw, "Enabled", [(t_rel, t_cl)]))
    body.append(_trace(lx, y0 + 72, lw, "OutCmd …Released.AxisJ3", [(t_rel, t_cl)], WARN))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 90, dur))
    body.append(_text(400, 240, "Rely on OutCmd.RobotAxesBrakeReleased, not on your", 11, MUTED))
    body.append(_text(400, 256, "selection: the robot reports what is really open.", 11, MUTED))
    body.append(_text(400, 280, "The selection stays TRUE after Enable = FALSE; the brake", 11, MUTED))
    body.append(_text(400, 296, "is closed anyway, because the block is disabled.", 11, MUTED))
    body.append(_text(20, h - 14, "Schematic side view; how fast an axis falls depends on the robot and the load.", 11, MUTED))
    return card(w, h, "".join(body), "Open brake")


# ------------------------------------------------------------------ MC_PathAccuracyModeFB


def _follow(path: list[tuple[float, float]], speed, dt: float = 0.001, tau: float = 0.05) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Reference moves along the polyline with speed(s); the TCP follows through two first-order lags."""
    seg = []
    total = 0.0
    for a, b in zip(path, path[1:]):
        L = math.dist(a, b)
        seg.append((a, b, total, L))
        total += L

    def at(s: float) -> tuple[float, float]:
        for a, b, s0, L in seg:
            if s <= s0 + L:
                u = (s - s0) / L
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        return path[-1]

    s, t = 0.0, 0.0
    x1 = x2 = path[0]
    out, vel = [], []
    while s < total or math.dist(x2, path[-1]) > 1e-3:
        v = speed(s, total)
        s = min(total, s + v * dt)
        r = at(s)
        x1 = (x1[0] + (r[0] - x1[0]) * dt / tau, x1[1] + (r[1] - x1[1]) * dt / tau)
        x2 = (x2[0] + (x1[0] - x2[0]) * dt / tau, x2[1] + (x1[1] - x2[1]) * dt / tau)
        out.append(x2)
        vel.append((t, v if s < total else 0.0))
        t += dt
        if t > 20:
            break
    return out, vel


def fbb_path_accuracy() -> str:
    """A corner at high speed: normal planning cuts the corner, the accurate mode slows down and stays close."""
    w, h = 760, 400
    path = [(0.0, 0.0), (1.0, 0.0), (1.0, 0.7)]
    corner = path[1]
    vmax = 1.6

    def normal(s: float, total: float) -> float:
        ramp = min(1.0, s / 0.15 + 0.05, (total - s) / 0.15 + 0.05)
        return vmax * ramp

    def accurate(s: float, total: float) -> float:
        d = abs(s - 1.0)
        slow = 0.35 + 0.65 * min(1.0, d / 0.3)
        return normal(s, total) * slow

    tr_n, v_n = _follow(path, normal)
    tr_a, v_a = _follow(path, accurate)
    ox, oy, sc = 40.0, 320.0, 300.0

    def P(p: tuple[float, float]) -> str:
        return f"{ox + p[0] * sc:.1f},{oy - p[1] * sc:.1f}"

    body = [_title("High path accuracy mode: closer to the path, slower where needed",
                   "schematic: the same corner with normal planning and with MC_PathAccuracyModeFB enabled")]
    body.append(f'<polyline points="{" ".join(P(p) for p in path)}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    body.append(f'<polyline points="{" ".join(P(p) for p in tr_n[::10])}" fill="none" stroke="{WARN}" stroke-width="2.5"/>')
    body.append(f'<polyline points="{" ".join(P(p) for p in tr_a[::10])}" fill="none" stroke="{ACCENT2}" stroke-width="2.5"/>')
    dn = min(math.dist(p, corner) for p in tr_n)
    da = min(math.dist(p, corner) for p in tr_a)
    cx, cy = ox + corner[0] * sc, oy - corner[1] * sc
    body.append(_text(ox, oy + 22, "programmed path", 11, INK))
    body.append(_text(cx - 14, cy - 76, "normal: cuts the corner", 11, WARN, "end"))
    body.append(_text(cx - 14, cy - 60, f"(accurate: {100 * da / dn:.0f} % of this deviation)", 11, MUTED, "end"))
    body.append(_text(cx + 12, cy + 4, "accurate: stays close", 11, ACCENT2))
    # zoom of the corner
    zx, zy, zs = 610.0, 210.0, 1400.0

    def Z(p: tuple[float, float]) -> str:
        return f"{zx + (p[0] - corner[0]) * zs:.1f},{zy - (p[1] - corner[1]) * zs:.1f}"

    near = lambda tr: [p for p in tr if abs(p[0] - corner[0]) < 0.09 and abs(p[1] - corner[1]) < 0.09]
    body.append(f'<rect x="{zx - 140}" y="{zy - 140}" width="180" height="180" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(zx - 132, zy - 124, "corner, enlarged", 11, MUTED))
    clip = f'<clipPath id="fbbZ"><rect x="{zx - 140}" y="{zy - 140}" width="180" height="180"/></clipPath>'
    body.append(f"<defs>{clip}</defs>")
    body.append(
        f'<g clip-path="url(#fbbZ)">'
        f'<polyline points="{Z((corner[0] - 0.2, 0.0))} {Z(corner)} {Z((corner[0], 0.2))}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>'
        f'<polyline points="{" ".join(Z(p) for p in near(tr_n)[::3])}" fill="none" stroke="{WARN}" stroke-width="2.5"/>'
        f'<polyline points="{" ".join(Z(p) for p in near(tr_a)[::3])}" fill="none" stroke="{ACCENT2}" stroke-width="2.5"/></g>'
    )
    # speed over time
    gx, gy, gw, gh = 470.0, 270.0, 260.0, 80.0
    tmax = max(v_n[-1][0], v_a[-1][0])
    body.append(f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="{MUTED}"/>')
    body.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="{MUTED}"/>')
    for vv, col in ((v_n, WARN), (v_a, ACCENT2)):
        pts = " ".join(f"{gx + gw * t / tmax:.1f},{gy + gh - gh * v / vmax * 0.9:.1f}" for t, v in vv[::20])
        body.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
    body.append(_text(gx - 8, gy + 12, "v", 11, MUTED, "end"))
    body.append(_text(gx + gw, gy + gh + 16, "t", 11, MUTED, "end"))
    body.append(_text(gx + 4, gy - 6, "speed: the accurate mode slows down at the corner", 11, INK))
    body.append(_text(20, h - 14, "Model: the TCP follows the planned point with a lag. Which measures a robot takes is up to its controller.", 11, MUTED))
    return card(w, h, "".join(body), "Path accuracy mode")


# ------------------------------------------------------------------ ReadSafeReferencePosition / SafeReferencing


def fbb_safe_referencing() -> str:
    """Read the reference positions, then reference them one after the other until Status = 2."""
    w, h = 760, 400
    dur = 14.0
    n = 280
    S, R1, R2 = (120.0, 290.0), (200.0, 200.0), (290.0, 280.0)
    plan = [(0.26, 0.42, S, R1), (0.58, 0.74, R1, R2)]
    pts = _segments(n, plan)
    body = [_title("Safe referencing with two reference positions",
                   "MC_ReadSafeReferencePositionFB reads them, MC_SafeReferencingFB moves to each one")]
    # top view panel
    body.append(f'<rect x="20" y="62" width="340" height="300" rx="6" fill="{FILL}" stroke="{LINE}"/>')
    body.append(_text(30, 80, "TCP, seen from above", 11, MUTED))
    body.append('<defs><clipPath id="fbbS"><rect x="20" y="62" width="340" height="300" rx="6"/></clipPath></defs>')
    for (cx, cy), r, t0, t1 in ((R1, 125, 0.22, 0.45), (R2, 125, 0.55, 0.80)):
        body.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ACCENT}" fill-opacity="0.06" stroke="{ACCENT}" stroke-dasharray="5 4" clip-path="url(#fbbS)" opacity="0">{_show(t0, t1, dur)}</circle>'
        )
    body.append(_text(30, 352, "dashed: MaximumDistance around the target – farther away is refused", 10, ACCENT))
    for p, lab in ((R1, "R1"), (R2, "R2")):
        body.append(f'<path d="M{p[0]},{p[1] - 9} l8,9 l-8,9 l-8,-9 z" fill="#ffffff" stroke="{ACCENT2}" stroke-width="2"/>')
        body.append(_text(p[0] + 12, p[1] - 8, lab, 12, ACCENT2, bold=True))
    body.append(_text(S[0] - 10, S[1] + 26, "start", 11, INK))
    body.append(
        f'<circle r="9" fill="{INK}" opacity="0.85">{_move(pts, dur)}</circle>'
    )
    # steps
    steps = [
        (0.00, 0.12, "MC_ReadSafeReferencePositionFB", "Index = 1 → Position = R1, NumberOfPositions = 2", "–"),
        (0.12, 0.22, "MC_ReadSafeReferencePositionFB", "Index = 2 → Position = R2", "–"),
        (0.22, 0.45, "MC_SafeReferencingFB", "JointPosition = R1: robot moves, check at R1", "1"),
        (0.45, 0.55, "MC_SafeReferencingFB", "Done: another position needed", "3"),
        (0.55, 0.80, "MC_SafeReferencingFB", "JointPosition = R2: robot moves, check at R2", "1"),
        (0.80, 1.00, "MC_SafeReferencingFB", "Done: referencing completed", "2"),
    ]
    sx, sy = 380, 70
    for i, (t0, t1, fb, what, st) in enumerate(steps):
        y = sy + i * 40
        body.append(
            f'<rect x="{sx}" y="{y}" width="360" height="34" rx="5" fill="{ACCENT}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.12;0" keyTimes="0;{max(t0, 0.0001):.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
        body.append(_text(sx + 8, y + 14, fb, 11, INK, bold=True))
        body.append(_text(sx + 8, y + 28, what, 11, INK))
    body.append(_text(sx, 330, "OutCmd.Status of MC_SafeReferencingFB:", 12, INK))
    stat = [(0.0, 0.22, "0  not started"), (0.22, 0.45, "1  in progress"), (0.45, 0.55, "3  next position"),
            (0.55, 0.80, "1  in progress"), (0.80, 1.0, "2  completed")]
    body.append(_captions(sx, 354, stat, dur, 14, ACCENT2))
    body.append(_text(sx, 378, "Status 4: the user must confirm at the robot, then go on.", 11, MUTED))
    return card(w, h, "".join(body), "Safe referencing")


# ------------------------------------------------------------------ MC_SoftSwitchTcpFB


def fbb_soft_switch() -> str:
    """Top view: a gripper with an offset closes on a part; compliant in X it slides into alignment."""
    w, h = 760, 400
    dur = 12.0
    n = 240
    pc, half = 300.0, 30.0  # part centre x and half width
    py = 200.0
    off = 22.0
    t_act, t_c0, t_c1, t_next = 0.10, 0.22, 0.52, 0.66
    d_open, d_close = 72.0, half
    jaw_l, jaw_r, gxs = [], [], []
    soft = []
    for k in range(n + 1):
        t = k / n
        u = min(1.0, max(0.0, (t - t_c0) / (t_c1 - t_c0)))
        d = d_open + (d_close - d_open) * u
        g = pc + off
        if g - d > pc - half:  # left jaw has reached the part: it pushes the gripper
            g = pc - half + d
        if t >= t_next:
            g = pc
            d = d_close
        gxs.append(g)
        jaw_l.append(g - d)
        jaw_r.append(g + d)
    t_s0 = next(k for k in range(n + 1) if gxs[k] < pc + off - 0.5) / n
    t_s1 = next(k for k in range(n + 1) if gxs[k] <= pc + 0.5) / n
    body = [_title("Soft switch TCP: the gripper aligns itself to the part",
                   "top view; CompliantAxes = 2#0000_0011 (X and Y of the tool), Z and rotations stay stiff")]
    body.append(f'<rect x="{pc - half}" y="{py - 30}" width="{2 * half}" height="60" rx="3" fill="{PART}" stroke="{INK}"/>')
    body.append(_text(pc, py + 88, "part (fixed in a nest)", 11, PART, "middle"))
    # limit box of LIMIT_DEFINED around the start
    body.append(f'<rect x="{pc + off - 40}" y="{py - 70}" width="80" height="140" fill="none" stroke="{ACCENT}" stroke-dasharray="4 4" opacity="0.6"/>')
    body.append(_text(pc + off - 46, py - 58, "LimitMode LIMIT_DEFINED:", 10, ACCENT, "end"))
    body.append(_text(pc + off - 46, py - 45, "VectorData from the start", 10, ACCENT, "end"))
    body.append(f'<line x1="{pc}" y1="{py - 90}" x2="{pc}" y2="{py + 80}" stroke="{MUTED}" stroke-dasharray="2 3"/>')
    body.append(_text(pc - 4, py - 94, "part centre", 10, MUTED, "end"))
    # gripper body + frame, jaws
    body.append(
        f'<g>{_move([(g, 0.0) for g in gxs], dur)}'
        f'<rect x="-14" y="{py - 14}" width="28" height="28" rx="3" fill="{INK}" opacity="0.25"/>'
        f'<line x1="0" y1="{py}" x2="40" y2="{py}" stroke="{WARN}" stroke-width="2"/>'
        f'<line x1="0" y1="{py}" x2="0" y2="{py - 40}" stroke="{ACCENT2}" stroke-width="2"/>'
        f'<text x="44" y="{py + 4}" font-size="11" fill="{WARN}">X</text>'
        f'<text x="4" y="{py - 42}" font-size="11" fill="{ACCENT2}">Y</text>'
        f"</g>"
    )
    for xs, side in ((jaw_l, -1), (jaw_r, 1)):
        x0 = -10 if side < 0 else 0
        body.append(f'<g>{_move([(x, 0.0) for x in xs], dur)}<rect x="{x0}" y="{py - 40}" width="10" height="80" rx="2" fill="{ACCENT}"/></g>')
    body.append(_captions(20, 320, [
        (0.0, t_act, "The robot stands above the part – 22 px off in X."),
        (t_act, t_c0, "SoftSwitchTcp is Active: the robot is compliant in X and Y."),
        (t_c0, t_s0, "The gripper closes."),
        (t_s0, t_s1, "The left jaw touches first and pushes the robot: SoftMovement."),
        (t_s1, t_next, "Aligned and gripped – without forcing part or gripper."),
        (t_next, 1.0, "MC_ActivateNextCommandFB ends the compliance; the next motion follows."),
    ], dur))
    lx, lw, y0 = 600.0, 140.0, 90
    body.append(_text(lx - 140, y0 - 14, "signals", 11, MUTED))
    body.append(_trace(lx, y0, lw, "SoftSwitchTcp Active", [(t_act, t_next)]))
    body.append(_trace(lx, y0 + 26, lw, "OutCmd.SoftMovement", [(t_s0, t_s1)], WARN))
    body.append(_trace(lx, y0 + 52, lw, "gripper closing", [(t_c0, t_c1)], ACCENT))
    body.append(_cursor(lx, lw, y0 - 4, y0 + 70, dur))
    body.append(_text(20, 350, "Resistance: ResistanceForceTCP 0 … 200 % of the vendor default (lower = easier to push).", 11, MUTED))
    body.append(_text(20, 368, "Schematic; how compliance is realized and which modes are supported depends on the robot.", 11, MUTED))
    return card(w, h, "".join(body), "Soft switch TCP")
