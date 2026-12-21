"""Figures of the client pages ({{figure cl_...}}).

- cl_cpp_install: the two ways into a C++ project (source code with FetchContent, ready-made package
  with find_package) that end at the same CMake target; the steps of both ways light up in turn.
- cl_cpp_threads: the program of the user and the cycle thread of SrciClient over time: execute, start
  and call; a cursor runs along the time axis.
"""

from __future__ import annotations

from figures_guides import _arrow, _blink, _box, _t
from svg import ACCENT, ACCENT2, FILL, INK, LINE, MUTED, WARN, card

__all__ = ["cl_cpp_install", "cl_cpp_threads"]

W = 760


def cl_cpp_install() -> str:
    dur = 8.0
    s = [_t(20, 28, "Two ways into your project, one target: srci::client", 14, INK, bold=True)]
    ways = [
        ("Source code", ACCENT, [("FetchContent", "GIT_TAG in CMakeLists.txt"), ("CMake builds it", "with your compiler, once")]),
        ("Ready-made package", ACCENT2, [("Release archive", "unpack .zip / .tar.gz"), ("find_package", "CMAKE_PREFIX_PATH")]),
    ]
    bw, bh, xs = 160, 50, (24, 224)
    ys = (76, 176)
    n = 4  # phases: two steps, target, program
    for k, (title, color, steps) in enumerate(ways):
        y = ys[k]
        s.append(_t(xs[0], y - 10, title, 12, color, bold=True))
        for i, ((name, note), x) in enumerate(zip(steps, xs)):
            s.append(_box(x, y, bw, bh, color, FILL))
            s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="none" stroke="{color}" '
                     f'stroke-width="3" opacity="0">{_blink(i / n, (i + 1) / n - 0.01, dur)}</rect>')  # fmt: skip
            s.append(_t(x + bw / 2, y + 21, name, 12, INK, "middle", bold=True))
            s.append(_t(x + bw / 2, y + 38, note, 10.5, MUTED, "middle"))
        s.append(_arrow(xs[0] + bw + 4, y + bh / 2, xs[1] - 4, y + bh / 2, color))
        s.append(_arrow(xs[1] + bw + 4, y + bh / 2, 426, 151 + (-12 if k == 0 else 12), color))
    # target and program
    for x, w, name, note, i in ((430, 130, "srci::client", "or client_shared (DLL)", 2), (606, 130, "Your program", "target_link_libraries", 3)):
        s.append(_box(x, 122, w, 58, INK, "#ffffff"))
        s.append(f'<rect x="{x}" y="122" width="{w}" height="58" rx="6" fill="none" stroke="{WARN}" '
                 f'stroke-width="3" opacity="0">{_blink(i / n, min((i + 1) / n, 0.99), dur)}</rect>')  # fmt: skip
        s.append(_t(x + w / 2, 147, name, 12.5, INK, "middle", bold=True))
        s.append(_t(x + w / 2, 166, note, 10.5, MUTED, "middle"))
    s.append(_arrow(564, 151, 602, 151, MUTED))
    s.append(_t(20, 258, "The program is the same in both cases. Change between them at any time by changing CMakeLists.txt only.", 11, MUTED))
    return card(W, 272, "".join(s), "Two ways to install the C++ client")


def cl_cpp_threads() -> str:
    dur = 10.0
    x0, x1 = 130, 736
    y_main, y_cyc = 74, 190
    n = 24
    step = (x1 - x0) / n

    def cx(i: float) -> float:
        return x0 + i * step

    s = [_t(20, 28, "Your program waits, the cycle thread works", 14, INK, bold=True)]
    s.append(_t(20, y_main + 19, "Your program", 12, ACCENT, bold=True))
    s.append(_t(20, y_cyc + 12, "Cycle thread", 12, ACCENT2, bold=True))
    s.append(_t(20, y_cyc + 28, "every 10 ms", 10.5, MUTED))
    # what the program does: (from cycle, to cycle, text, waiting?)
    parts = [
        (1, 8, "execute(move)", True),
        (9, 10.6, "start", False),
        (11, 14, "own code", False),
        (15, 16.4, "call", False),
        (17, 23, "wait_done(move)", True),
    ]
    for a, b, text, waiting in parts:
        dash = ' stroke-dasharray="5 3"' if waiting else ""
        s.append(_box(cx(a), y_main, cx(b) - cx(a), 30, ACCENT, "#ffffff" if waiting else FILL, 5, dash))
        s.append(_t((cx(a) + cx(b)) / 2, y_main + 19, text, 11, INK, "middle", mono=True))
    s.append(_t(cx(4.5), y_main - 8, "waits for Done", 10.5, MUTED, "middle"))
    s.append(_t(cx(20), y_main - 8, "waits for Done", 10.5, MUTED, "middle"))
    # cycles; the block is called in the coloured ones
    s.append(f'<line x1="{x0}" y1="{y_cyc + 34}" x2="{x1}" y2="{y_cyc + 34}" stroke="{LINE}" stroke-width="1.5"/>')
    for i in range(n):
        active = 1 <= i < 8 or 10 <= i < 23
        s.append(f'<rect x="{cx(i) + 3:.1f}" y="{y_cyc}" width="{step - 6:.1f}" height="30" rx="3" '
                 f'fill="{ACCENT2 if active else "#ffffff"}" stroke="{ACCENT2}" stroke-width="1.2"/>')  # fmt: skip
    # links between the two threads
    for a, down, text, anchor, dx in ((1.5, True, "Execute TRUE", "start", 6), (7.5, False, "Done", "end", -6),
                                      (10.3, True, "Execute TRUE", "start", 6), (22.5, False, "Done", "end", -6)):  # fmt: skip
        top, bottom = y_main + 33, y_cyc - 3
        s.append(_arrow(cx(a), top if down else bottom, cx(a), bottom if down else top, ACCENT if down else ACCENT2))
        s.append(_t(cx(a) + dx, (top + bottom) / 2 + 4, text, 10.5, MUTED, anchor))
    s.append(_arrow(cx(15.7), y_main + 33, cx(15.7), y_cyc - 3, WARN))
    s.append(_t(cx(15.7) + 6, (y_main + y_cyc) / 2 + 8, "between two cycles", 10.5, WARN))
    # cursor
    s.append(f'<line x1="{x0}" y1="{y_main - 4}" x2="{x0}" y2="{y_cyc + 38}" stroke="{WARN}" stroke-width="1.6" opacity="0.75">'
             f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{x1 - x0} 0" dur="{dur}s" '
             f'repeatCount="indefinite"/></line>')  # fmt: skip
    ly = y_cyc + 60
    s.append(f'<rect x="20" y="{ly - 10}" width="14" height="12" rx="2" fill="{ACCENT2}"/>')
    s.append(_t(40, ly, "the block is called in this cycle: it must exist (create), its data are accessed in call", 11, INK))
    s.append(f'<rect x="20" y="{ly + 9}" width="14" height="12" rx="2" fill="#ffffff" stroke="{ACCENT2}"/>')
    s.append(_t(40, ly + 19, "the block is out of the program: a local variable may end, the outputs can be read directly", 11, INK))
    return card(W, ly + 34, "".join(s), "Program thread and cycle thread")
