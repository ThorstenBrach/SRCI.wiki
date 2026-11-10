"""Figures of the function block pages of the groups General and Write ({{figure gen_...}}).

- gen_enable_robot: Enable, Busy, Enabled, HoldToRun, StepMode/ManualStep and the robot over time.
- gen_digital_outputs: OutputBitmask - only the masked bits of an output byte change.
- gen_set_sequence: SetSequence switches to the secondary sequence and back; what happens to the queues.
"""

from __future__ import annotations

from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["gen_enable_robot", "gen_digital_outputs", "gen_set_sequence"]


# ------------------------------------------------------------------ small helpers (copied style of figures.py)


def _show(t0: float, t1: float, dur: float) -> str:
    """Animation that shows an element only between t0 and t1 (fractions of the loop)."""
    if t0 <= 0.0 and t1 >= 1.0:
        return ""
    if t0 <= 0.0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    if t1 >= 1.0:
        return f'<animate attributeName="opacity" values="0;1" keyTimes="0;{t0:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def _on(t: float, spans: list[tuple[float, float]]) -> bool:
    return any(a <= t < b for a, b in spans)


def _trapezoid(tau: float, ramp: float = 0.25) -> float:
    """Velocity of a trapezoidal profile, normalized to 1 at the top (tau in 0..1)."""
    if tau <= 0.0 or tau >= 1.0:
        return 0.0
    if tau < ramp:
        return tau / ramp
    if tau > 1.0 - ramp:
        return (1.0 - tau) / ramp
    return 1.0


def _digital_lane(x0: float, gw: float, y: float, label: str, spans: list[tuple[float, float]], color: str, note: str = "") -> str:
    """A binary signal as a polyline: high inside the spans, low outside (time 0..1 over gw pixels)."""
    hi, lo = y, y + 20
    pts: list[str] = []
    edges = sorted({0.0, 1.0, *[a for a, _ in spans], *[b for _, b in spans]})
    level = lo
    for t in edges:
        x = x0 + gw * t
        new = hi if _on(t, spans) else lo
        if not pts:
            pts.append(f"{x:.1f},{new}")
        else:
            pts.append(f"{x:.1f},{level}")
            pts.append(f"{x:.1f},{new}")
        level = new
    fills = "".join(
        f'<rect x="{x0 + gw * a:.1f}" y="{hi}" width="{gw * (b - a):.1f}" height="20" fill="{color}" opacity="0.08"/>' for a, b in spans
    )
    s = (
        f'<text x="20" y="{y + 15}" font-size="12" fill="{INK}">{escape(label)}</text>'
        f"{fills}"
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.8"/>'
    )
    if note:
        s += f'<text x="{x0 - 10}" y="{y + 15}" text-anchor="end" font-size="10" fill="{MUTED}">{escape(note)}</text>'
    return s


def _cursor(x0: float, gw: float, y0: float, y1: float, dur: float) -> str:
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{WARN}" stroke-width="2" opacity="0.7">'
        f'<animate attributeName="x1" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="{x0};{x0 + gw}" dur="{dur}s" repeatCount="indefinite"/></line>'
    )


# ------------------------------------------------------------------ EnableRobot


def gen_enable_robot() -> str:
    """T1 External with StepMode = EXACT_STOP: drives on, HoldToRun, a stop at every target, ManualStep."""
    w, h = 760, 410
    dur = 16.0
    n = 400
    x0, gw = 150, 585
    enable = [(0.04, 0.92)]
    busy = [(0.04, 0.12), (0.92, 0.95)]
    enabled = [(0.12, 0.95)]
    hold = [(0.18, 0.50), (0.56, 0.88)]
    step = [(0.38, 0.40), (0.68, 0.70)]
    # motions: (start, end, label) - M2 is split by the release of HoldToRun
    moves = [(0.20, 0.34, "M1"), (0.40, 0.51, "M2"), (0.56, 0.65, ""), (0.70, 0.85, "M3")]

    def vel(t: float) -> float:
        for a, b, _ in moves:
            if a <= t <= b:
                return _trapezoid((t - a) / (b - a), 0.2)
        return 0.0

    body = [f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">EnableRobot in T1 External with StepMode = EXACT_STOP</text>']
    lanes = [
        ("Enable", enable, ACCENT, "in"),
        ("Busy", busy, ACCENT2, "out"),
        ("Enabled", enabled, ACCENT2, "out"),
        ("HoldToRun", hold, ACCENT, "in"),
        ("ManualStep", step, ACCENT, "in"),
    ]
    y = 50
    for label, spans, color, note in lanes:
        body.append(_digital_lane(x0, gw, y, label, spans, color, note))
        y += 34
    # velocity of the robot
    vy, vh = y + 14, 56
    pts = " ".join(f"{x0 + gw * k / n:.1f},{vy + vh - vh * vel(k / n):.1f}" for k in range(n + 1))
    body += [
        f'<text x="20" y="{vy + 30}" font-size="12" fill="{INK}">robot velocity</text>',
        f'<line x1="{x0}" y1="{vy + vh}" x2="{x0 + gw}" y2="{vy + vh}" stroke="{MUTED}"/>',
        f'<polyline points="{pts}" fill="{FILL}" stroke="{ACCENT2}" stroke-width="2"/>',
    ]
    for a, b, label in moves:
        if label:
            body.append(f'<text x="{x0 + gw * (a + b) / 2:.1f}" y="{vy - 2}" text-anchor="middle" font-size="11" font-weight="600" fill="{INK}">{label}</text>')
    body.append(f'<text x="{x0 + gw * 0.535:.1f}" y="{vy + vh + 14}" text-anchor="middle" font-size="10" fill="{WARN}">paused</text>')
    for t, text in ((0.36, "at target"), (0.665, "at target")):
        body.append(f'<text x="{x0 + gw * t:.1f}" y="{vy + vh + 14}" text-anchor="middle" font-size="10" fill="{MUTED}">{text}</text>')
    yb = vy + vh + 18
    body.append(_cursor(x0, gw, 44, yb, dur))
    # caption per phase
    phases = [
        (0.00, 0.04, "drives off, three motions M1 … M3 are waiting in the buffer"),
        (0.04, 0.12, "Enable TRUE: the robot switches the drives on (Busy)"),
        (0.12, 0.18, "Enabled: the drives are on – nothing moves yet in T1 External"),
        (0.18, 0.34, "HoldToRun TRUE: M1 runs"),
        (0.34, 0.38, "EXACT_STOP: the robot stops at the target of M1 and waits"),
        (0.38, 0.50, "rising edge of ManualStep: M2 starts"),
        (0.50, 0.56, "HoldToRun released: M2 pauses on its path (not aborted)"),
        (0.56, 0.68, "HoldToRun TRUE again: M2 goes on to its target and waits"),
        (0.68, 0.86, "rising edge of ManualStep: M3 runs"),
        (0.86, 0.92, "all motions done"),
        (0.92, 1.00, "Enable FALSE: the drives are switched off, Enabled falls"),
    ]
    cy = yb + 34
    for t0, t1, text in phases:
        body.append(f'<text x="20" y="{cy}" font-size="14" font-weight="600" fill="{INK}" opacity="0">{escape(text)}{_show(t0, t1, dur)}</text>')
    body.append(f'<text x="20" y="{cy + 28}" font-size="11" fill="{MUTED}">In T1/T2 External the enabling switch must be pressed as well. In Automatic External with StepMode DEACTIVATE</text>')
    body.append(f'<text x="20" y="{cy + 44}" font-size="11" fill="{MUTED}">the motions start as soon as they arrive and run one after the other. Details differ between robots.</text>')
    return card(w, h, "".join(body), "EnableRobot over time")


# ------------------------------------------------------------------ WriteDigitalOutputs


def _bits(v: int) -> list[int]:
    """Bits 7 … 0 of a byte (index 0 = bit 7)."""
    return [(v >> (7 - i)) & 1 for i in range(8)]


def gen_digital_outputs() -> str:
    """Two commands on output byte 1: only the bits set in OutputBitmask take the value of Values."""
    w, h = 760, 400
    dur = 14.0
    cmds = [
        # before, mask, values
        (0b1010_0001, 0b0000_0110, 0b1111_0010),
        (0b1010_0011, 0b1000_0001, 0b0000_0000),
    ]
    # phases of one command (fractions of its half of the loop): before, mask, after
    p_mask, p_after = 0.30, 0.60
    x0, cw, ch = 250, 52, 34
    rows_y = {"out": 70, "mask": 140, "val": 190, "after": 260}
    body = [f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">WriteDigitalOutputs: only the bits in OutputBitmask change</text>']
    # bit numbers
    for i in range(8):
        body.append(f'<text x="{x0 + i * cw + cw / 2:.0f}" y="{rows_y["out"] - 10}" text-anchor="middle" font-size="11" fill="{MUTED}">bit {7 - i}</text>')
    labels = [
        ("out", "output byte 1 now", INK),
        ("mask", "OutputBitmask[0]", ACCENT),
        ("val", "Values[0]", ACCENT),
        ("after", "output byte 1 after Done", ACCENT2),
    ]
    for key, text, color in labels:
        body.append(f'<text x="20" y="{rows_y[key] + 22}" font-size="13" font-weight="600" fill="{color}">{escape(text)}</text>')
        for i in range(8):
            body.append(f'<rect x="{x0 + i * cw + 2}" y="{rows_y[key]}" width="{cw - 4}" height="{ch}" rx="4" fill="#ffffff" stroke="{LINE}" stroke-width="1.5"/>')
    for c, (before, mask, values) in enumerate(cmds):
        t_start, t_end = c * 0.5, (c + 1) * 0.5
        t_mask = t_start + 0.5 * p_mask
        t_after = t_start + 0.5 * p_after
        after = (before & ~mask & 0xFF) | (values & mask)
        bb, mb, vb, ab = _bits(before), _bits(mask), _bits(values), _bits(after)
        for i in range(8):
            cx = x0 + i * cw + cw / 2
            # columns of the mask: highlight band from the mask phase on
            if mb[i]:
                body.append(
                    f'<rect x="{x0 + i * cw}" y="{rows_y["out"] - 4}" width="{cw}" height="{rows_y["after"] + ch + 4 - rows_y["out"] + 4}" rx="6" '
                    f'fill="{ACCENT}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0.10;0" keyTimes="0;{t_mask:.4f};{t_end:.4f}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
                )
            show = _show(t_start, t_end, dur)
            # current state of the output
            fill = ACCENT2 if bb[i] else "#ffffff"
            body.append(
                f'<rect x="{x0 + i * cw + 2}" y="{rows_y["out"]}" width="{cw - 4}" height="{ch}" rx="4" fill="{fill}" opacity="0" stroke="{INK}">{show}</rect>'
            )
            body.append(
                f'<text x="{cx:.0f}" y="{rows_y["out"] + 22}" text-anchor="middle" font-size="14" font-weight="600" font-family="Consolas, Menlo, monospace" '
                f'fill="{"#ffffff" if bb[i] else INK}" opacity="0">{bb[i]}{show}</text>'
            )
            # mask and values
            body.append(
                f'<text x="{cx:.0f}" y="{rows_y["mask"] + 22}" text-anchor="middle" font-size="14" font-weight="600" font-family="Consolas, Menlo, monospace" '
                f'fill="{ACCENT if mb[i] else MUTED}" opacity="0">{mb[i]}{show}</text>'
            )
            body.append(
                f'<text x="{cx:.0f}" y="{rows_y["val"] + 22}" text-anchor="middle" font-size="14" font-weight="600" font-family="Consolas, Menlo, monospace" '
                f'fill="{ACCENT if mb[i] else LINE}" opacity="0">{vb[i]}{show}</text>'
            )
            # result, from the after phase on; changed bits marked
            show_after = _show(t_after, t_end, dur)
            changed = ab[i] != bb[i]
            body.append(
                f'<rect x="{x0 + i * cw + 2}" y="{rows_y["after"]}" width="{cw - 4}" height="{ch}" rx="4" fill="{ACCENT2 if ab[i] else "#ffffff"}" '
                f'stroke="{WARN if changed else INK}" stroke-width="{3 if changed else 1}" opacity="0">{show_after}</rect>'
            )
            body.append(
                f'<text x="{cx:.0f}" y="{rows_y["after"] + 22}" text-anchor="middle" font-size="14" font-weight="600" font-family="Consolas, Menlo, monospace" '
                f'fill="{"#ffffff" if ab[i] else INK}" opacity="0">{ab[i]}{show_after}</text>'
            )
        # arrow from values to result in the masked columns
        # caption and the ST lines of this command
        code = f"Index[0] := 1;  OutputBitmask[0] := 2#{mask >> 4:04b}_{mask & 15:04b};  Values[0] := 2#{values >> 4:04b}_{values & 15:04b};"
        body.append(f'<text x="20" y="{rows_y["after"] + ch + 34}" font-size="12" font-family="Consolas, Menlo, monospace" fill="{INK}" opacity="0">{escape(code)}{_show(t_start, t_end, dur)}</text>')
        steps = [
            (t_start, t_mask, f"command {c + 1}: the robot holds byte 1 as shown"),
            (t_mask, t_after, "the mask selects the bits that may change; the other bits of Values are ignored"),
            (t_after, t_end, "Done: the masked bits have the new value (red frame: changed), the others are unchanged"),
        ]
        for a, b, text in steps:
            body.append(f'<text x="20" y="{rows_y["after"] + ch + 60}" font-size="13" font-weight="600" fill="{INK}" opacity="0">{escape(text)}{_show(a, b, dur)}</text>')
    body.append(
        f'<text x="20" y="{h - 16}" font-size="11" fill="{MUTED}">Every entry with Index &gt; 0 needs a mask that is not 0; entries with Index 0 are not used.</text>'
    )
    return card(w, h, "".join(body), "OutputBitmask")


# ------------------------------------------------------------------ SetSequence


def gen_set_sequence() -> str:
    """The two queues of the robot while SetSequence switches to the secondary sequence and back."""
    w, h = 760, 400
    # (caption, active sequence, primary states, secondary states, SetSequence state)
    # states: "" (not there), "act" (active), "buf" (buffered), "int" (interrupted), "done", "del" (deleted)
    steps = [
        ("primary sequence runs: M1 active, M2 and M3 buffered", "primary", ("act", "buf", "buf"), ("", "", ""), ""),
        ("SetSequence TargetSequence = SECONDARY_SEQUENCE: the robot brakes on its path (Active)", "primary", ("int", "buf", "buf"), ("", "", ""), "Active"),
        ("Done: the secondary sequence is active, the primary queue is kept", "secondary", ("int", "buf", "buf"), ("", "", ""), "Done"),
        ("motions with SequenceFlag = SECONDARY_SEQUENCE: S1 moves away, S2 back", "secondary", ("int", "buf", "buf"), ("act", "buf", ""), ""),
        ("S1 done, S2 brings the robot back to the interruption point", "secondary", ("int", "buf", "buf"), ("done", "act", ""), ""),
        ("S3 is still waiting when the work in the secondary sequence is over", "secondary", ("int", "buf", "buf"), ("done", "done", "buf"), ""),
        ("SetSequence TargetSequence = PRIMARY_SEQUENCE: S3 is deleted", "primary", ("int", "buf", "buf"), ("done", "done", "del"), "Done"),
        ("the primary sequence stays interrupted until GroupContinue", "primary", ("int", "buf", "buf"), ("", "", ""), ""),
        ("GroupContinue: M1 completes, then M2 and M3 follow", "primary", ("act", "buf", "buf"), ("", "", ""), ""),
    ]
    dur = 2.0 * len(steps)
    style = {
        "act": (ACCENT2, "#ffffff", "active"),
        "buf": (FILL, INK, "buffered"),
        "int": ("#fff8c5", INK, "interrupted"),
        "done": ("#ffffff", MUTED, "done"),
        "del": ("#ffebe9", WARN, "deleted"),
    }
    body = [f'<text x="20" y="28" font-size="14" font-weight="600" fill="{INK}">SetSequence: to the secondary sequence and back</text>']
    rows = [("primary sequence", ("M1", "M2", "M3"), 70, ACCENT), ("secondary sequence", ("S1", "S2", "S3"), 170, ACCENT2)]
    bx0, bw, bh, gap = 200, 120, 46, 16
    for r, (title, names, y, color) in enumerate(rows):
        key = "primary" if r == 0 else "secondary"
        # frame of the queue; bold while this sequence is active
        body.append(f'<rect x="20" y="{y - 12}" width="560" height="{bh + 24}" rx="8" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        vals = ";".join("1" if s[1] == key else "0" for s in steps)
        times = ";".join(f"{k / len(steps):.4f}" for k in range(len(steps)))
        body.append(
            f'<rect x="20" y="{y - 12}" width="560" height="{bh + 24}" rx="8" fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-width="3" opacity="0">'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{times}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )
        body.append(f'<text x="34" y="{y + 20}" font-size="13" font-weight="600" fill="{color}">{escape(title)}</text>')
        body.append(
            f'<text x="34" y="{y + 38}" font-size="11" fill="{color}" opacity="0">active'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{times}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></text>'
        )
        for c, name in enumerate(names):
            x = bx0 + c * (bw + gap)
            for k, s in enumerate(steps):
                state = s[2][c] if r == 0 else s[3][c]
                if not state:
                    continue
                t0, t1 = k / len(steps), (k + 1) / len(steps)
                fill, ink, text = style[state]
                show = _show(t0, t1, dur)
                stroke = WARN if state == "del" else (ACCENT2 if state == "act" else INK)
                dash = ' stroke-dasharray="4 3"' if state in ("done", "del") else ""
                body.append(
                    f'<g opacity="0">{show}'
                    f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>'
                    f'<text x="{x + bw / 2}" y="{y + 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{name}</text>'
                    f'<text x="{x + bw / 2}" y="{y + 37}" text-anchor="middle" font-size="11" fill="{ink}">{text}</text></g>'
                )
    # SetSequence block on the right
    sx, sy = 600, 110
    body.append(f'<rect x="{sx}" y="{sy}" width="140" height="70" rx="6" fill="{FILL}" stroke="{INK}" stroke-width="1.4"/>')
    body.append(f'<text x="{sx + 70}" y="{sy + 22}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK}">MC_SetSequenceFB</text>')
    for k, s in enumerate(steps):
        if s[4]:
            t0, t1 = k / len(steps), (k + 1) / len(steps)
            color = ACCENT2 if s[4] == "Done" else ACCENT
            body.append(f'<text x="{sx + 70}" y="{sy + 50}" text-anchor="middle" font-size="14" font-weight="600" fill="{color}" opacity="0">{s[4]}{_show(t0, t1, dur)}</text>')
    # captions and progress bar
    for k, (text, *_rest) in enumerate(steps):
        t0, t1 = k / len(steps), (k + 1) / len(steps)
        body.append(f'<text x="20" y="300" font-size="13" font-weight="600" fill="{INK}" opacity="0">{k + 1}. {escape(text)}{_show(t0, t1, dur)}</text>')
    body.append(f'<rect x="20" y="318" width="720" height="6" rx="3" fill="{LINE}"/>')
    body.append(
        f'<rect x="20" y="318" width="0" height="6" rx="3" fill="{ACCENT}"><animate attributeName="width" values="0;720" dur="{dur}s" repeatCount="indefinite"/></rect>'
    )
    body.append(f'<text x="20" y="352" font-size="11" fill="{MUTED}">Bring the robot back to the interruption point before you switch back: GroupContinue is refused while the robot</text>')
    body.append(f'<text x="20" y="368" font-size="11" fill="{MUTED}">is away from the path of the primary sequence.</text>')
    return card(w, h, "".join(body), "SetSequence")
