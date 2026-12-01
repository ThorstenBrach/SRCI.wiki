"""Figures of the guide pages ({{figure gd_...}}).

- gd_error_classes: the four classes of errors an application meets, how each one shows up, typical
  codes and the reaction; a highlight walks through the classes.
- gd_recovery_chain: the recovery after an error as a chain of steps, with the branch for a lost
  connection; a token runs through the chain (first a robot error, then a lost connection).
- gd_upgrade_steps: the steps of an update of the library or the client, from reading the changes
  to the test at the robot.
"""

from __future__ import annotations

from html import escape

from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["gd_error_classes", "gd_recovery_chain", "gd_upgrade_steps"]

PURPLE = "#8250df"
GOLD = "#bf8700"
W = 760


def _t(x: float, y: float, text: str, size: float = 11, color: str = INK, anchor: str = "start",
       bold: bool = False, mono: bool = False) -> str:  # fmt: skip
    weight = ' font-weight="600"' if bold else ""
    family = ' font-family="Consolas, Menlo, monospace"' if mono else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"'
            f'{weight}{family}>{escape(text)}</text>')  # fmt: skip


def _box(x: float, y: float, w: float, h: float, stroke: str, fill: str = "#ffffff", r: float = 6,
         extra: str = "") -> str:  # fmt: skip
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.4"{extra}/>')  # fmt: skip


def _arrow(x1: float, y1: float, x2: float, y2: float, color: str = MUTED) -> str:
    import math

    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 7 * math.cos(a - 0.4), y2 - 7 * math.sin(a - 0.4)
    hx2, hy2 = x2 - 7 * math.cos(a + 0.4), y2 - 7 * math.sin(a + 0.4)
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.4"/>'
            f'<polygon points="{x2:.1f},{y2:.1f} {hx1:.1f},{hy1:.1f} {hx2:.1f},{hy2:.1f}" fill="{color}"/>')  # fmt: skip


def _blink(t0: float, t1: float, dur: float) -> str:
    """Opacity animation: visible between t0 and t1 (fractions of the loop)."""
    return (f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t0:.3f};{t1:.3f}" '
            f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>')  # fmt: skip


# ------------------------------------------------------------------ error classes


def gd_error_classes() -> str:
    classes = [
        ("1  Program or parameter", ACCENT,
         ["the block ends with Error at once;", "nothing was sent to the robot"],
         ["Client: 16#84xx, 16#86xx,", "ERR_INVALID_PAR_CMD, 5"],
         ["fix the program or the value;", "no robot reset needed"]),
        ("2  Refused by the robot", GOLD,
         ["Error after the robot's answer;", "often UserData.ErrorPending"],
         ["Server: 16#8Dxx (value),", "16#8Exx (option), unreachable"],
         ["remove the cause, GroupReset,", "EnableRobot if needed, retry"]),
        ("3  Motion stopped", PURPLE,
         ["CommandInterrupted / -Aborted;", "the robot stands"],
         ["safety, enabling switch,", "drives off, GroupStop"],
         ["GroupReset, EnableRobot, then", "GroupContinue or restart"]),
        ("4  Connection, interface", WARN,
         ["RobotTask Error, not Initialized;", "waiting blocks end with 16#8617"],
         ["16#80A1 ... 16#80AD, 16#8AAD,", "16#9001 (re-initialize)"],
         ["RobotTask Enable off and on,", "then restart from home"]),
    ]
    dur = 8.0
    x_cols = [20, 190, 395, 570]
    heads = ["Class", "How you see it", "Typical codes", "Reaction"]
    s = [_t(20, 28, "Four classes of errors - and the reaction that fits each one", 14, INK, bold=True)]
    for x, h in zip(x_cols, heads):
        s.append(_t(x + 6, 56, h, 11, MUTED, bold=True))
    y0, rh = 66, 58
    n = len(classes)
    for i, (name, color, seen, codes, react) in enumerate(classes):
        y = y0 + i * rh
        t0, t1 = i / n, (i + 1) / n
        s.append(_box(14, y, W - 28, rh - 8, LINE, FILL if i % 2 else "#ffffff"))
        s.append(f'<rect x="14" y="{y}" width="{W - 28}" height="{rh - 8}" rx="6" fill="none" stroke="{color}" '
                 f'stroke-width="2.5" opacity="0">{_blink(t0, t1, dur)}</rect>')  # fmt: skip
        s.append(f'<rect x="14" y="{y}" width="6" height="{rh - 8}" rx="3" fill="{color}"/>')
        s.append(_t(x_cols[0] + 12, y + 29, name, 12, color, bold=True))
        for x, lines in zip(x_cols[1:], (seen, codes, react)):
            for k, ln in enumerate(lines):
                s.append(_t(x + 6, y + 21 + 15 * k, ln, 10.5, INK))
    fy = y0 + n * rh + 8
    s.append(_t(20, fy, "Warnings (16#7xxx) and infos (16#6xxx) do not end a command: log them, show them, go on.", 11, MUTED))
    s.append(_t(20, fy + 16, "The class decides the reaction - not the single code. Look up the code only to tell the operator what to do.", 11, MUTED))
    return card(W, fy + 30, "".join(s), "Error classes")


# ------------------------------------------------------------------ recovery chain


def gd_recovery_chain() -> str:
    dur = 12.0
    s = [_t(20, 28, "Recovery after an error: one chain for the whole cell", 14, INK, bold=True)]
    bw, bh = 128, 46
    y1 = 70
    steps = [
        ("Running", "step chain", ACCENT2),
        ("Error seen", "any block / RobotTask", WARN),
        ("Stop", "GroupStop", WARN),
        ("Reset blocks", "Execute := FALSE", MUTED),
        ("Wait for", "operator / cause", GOLD),
    ]
    xs = [20 + i * (bw + 22) for i in range(len(steps))]
    for (title, sub, color), x in zip(steps, xs):
        s.append(_box(x, y1, bw, bh, color))
        s.append(_t(x + bw / 2, y1 + 19, title, 12, color, "middle", bold=True))
        s.append(_t(x + bw / 2, y1 + 35, sub, 10.5, MUTED, "middle", mono=True))
    for i in range(len(steps) - 1):
        s.append(_arrow(xs[i] + bw + 2, y1 + bh / 2, xs[i + 1] - 2, y1 + bh / 2))
    # second row: the way back (right to left)
    y2 = 186
    back = [
        ("Connected?", "RobotTask.Initialized", PURPLE),
        ("GroupReset", "acknowledge", ACCENT),
        ("EnableRobot", "drives on", ACCENT),
        ("Home", "MoveAxesAbsolute", ACCENT),
    ]
    xb = [xs[4] - i * (bw + 22) for i in range(len(back))]
    for (title, sub, color), x in zip(back, xb):
        s.append(_box(x, y2, bw, bh, color))
        s.append(_t(x + bw / 2, y2 + 19, title, 12, color, "middle", bold=True))
        s.append(_t(x + bw / 2, y2 + 35, sub, 10.5, MUTED, "middle", mono=True))
    s.append(_arrow(xs[4] + bw / 2, y1 + bh + 2, xb[0] + bw / 2, y2 - 2))
    for i in range(len(back) - 1):
        s.append(_arrow(xb[i] - 2, y2 + bh / 2, xb[i + 1] + bw + 2, y2 + bh / 2))
    s.append(_arrow(xb[3] + bw / 2, y2 - 2, xs[0] + bw / 2 + 30, y1 + bh + 2, ACCENT2))
    s.append(_t(xb[3] + bw / 2 + 36, y2 - 18, "start the cycle again", 10.5, ACCENT2))
    # connection branch below
    y3 = 284
    xc = xb[0]
    s.append(_box(xc - 300, y3, 270, bh, WARN, "#ffebe9"))
    s.append(_t(xc - 165, y3 + 19, "not Initialized: RobotTask Enable", 12, WARN, "middle", bold=True))
    s.append(_t(xc - 165, y3 + 35, "FALSE for a few cycles, then TRUE", 10.5, MUTED, "middle", mono=True))
    s.append(f'<path d="M {xc + bw / 2} {y2 + bh + 2} L {xc + bw / 2} {y3 + bh / 2} L {xc - 28} {y3 + bh / 2}" fill="none" stroke="{WARN}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    s.append(_arrow(xc - 165, y3 - 2, xc - 165, y2 + bh + 4, WARN))
    s.append(_t(xc + bw / 2 + 8, y3 + 6, "no", 10.5, WARN))
    s.append(_t(xc - 156, y2 + bh + 20, "until Initialized", 10.5, WARN))
    # moving token: robot error (top row -> back row), then lost connection (with the branch)
    cx = lambda x: x + bw / 2  # noqa: E731
    path_a = [(cx(xs[0]), y1 + bh / 2)] + [(cx(x), y1 + bh / 2) for x in xs[1:]] + [(cx(x), y2 + bh / 2) for x in xb] + [(cx(xs[0]), y1 + bh / 2)]
    path_b = ([(cx(x), y1 + bh / 2) for x in xs] + [(cx(xb[0]), y2 + bh / 2), (cx(xb[0]), y3 + bh / 2),
              (xc - 165, y3 + bh / 2), (xc - 165, y2 + bh / 2), (cx(xb[0]), y2 + bh / 2)]
              + [(cx(x), y2 + bh / 2) for x in xb[1:]] + [(cx(xs[0]), y1 + bh / 2)])  # fmt: skip
    pts = path_a + path_b
    d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    s.append(f'<circle r="7" fill="{WARN}" stroke="#ffffff" stroke-width="2"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}"/></circle>')
    s.append(_t(20, y3 + 18, "1st run: the robot refused", 11, INK, bold=True))
    s.append(_t(20, y3 + 34, "a motion (class 2).", 11, INK))
    s.append(_t(20, y3 + 56, "2nd run: the connection was", 11, WARN, bold=True))
    s.append(_t(20, y3 + 72, "lost (class 4): extra loop.", 11, WARN))
    note_y = y3 + bh + 40
    s.append(_t(20, note_y, "Class 1 (program error) needs no robot reset: fix the program, reset the block, go on.", 11, MUTED))
    return card(W, note_y + 16, "".join(s), "Recovery chain")


# ------------------------------------------------------------------ upgrade steps


def gd_upgrade_steps() -> str:
    dur = 10.0
    steps = [
        ("Read", "behaviour changes", "of all versions between", ACCENT),
        ("Search", "your program", "for the named inputs", ACCENT),
        ("Set", "explicitly", "what you relied on", GOLD),
        ("Build", "and simulate", "without the robot", PURPLE),
        ("Test", "at the robot", "slow, step by step", ACCENT2),
    ]
    s = [_t(20, 28, "Updating the library or the client: five steps", 14, INK, bold=True)]
    bw, bh, gap = 132, 70, 15
    y = 50
    n = len(steps)
    for i, (a, b, c, color) in enumerate(steps):
        x = 20 + i * (bw + gap)
        s.append(_box(x, y, bw, bh, color))
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="{color}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0.12;0" keyTimes="0;{i / n:.3f};{(i + 1) / n:.3f}" '
                 f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></rect>')  # fmt: skip
        s.append(_t(x + bw / 2, y + 22, f"{i + 1}  {a}", 13, color, "middle", bold=True))
        s.append(_t(x + bw / 2, y + 41, b, 11, INK, "middle"))
        s.append(_t(x + bw / 2, y + 57, c, 11, MUTED, "middle"))
        if i < n - 1:
            s.append(_arrow(x + bw + 2, y + bh / 2, x + bw + gap - 2, y + bh / 2))
    s.append(_t(20, y + bh + 26, "Library and client with the same first three digits behave the same: update both together.", 11, MUTED))
    return card(W, y + bh + 40, "".join(s), "Upgrade steps")
