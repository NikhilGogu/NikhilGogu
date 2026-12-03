"""qnx-mcp: the two comparisons from the repository's proof tests, one dot for each case."""
from __future__ import annotations

from canvas import PAD, WIDTH, Canvas, Theme, n
from shapes import fill_in, rich

HEIGHT = 576
LOOP = 14
R, STEP, COLS = 8, 23, 10
STAGGER = 0.14

CSS = fill_in(
    """
.ov{animation:ov @L@s linear infinite}
@keyframes ov{0%{opacity:0}1.2%,86%{opacity:1}87.5%,100%{opacity:0}}
.run{opacity:0;animation:run @L@s linear infinite}
@keyframes run{0%{opacity:0}1.2%,5%{opacity:1}8.5%,100%{opacity:0}}
""",
    L=LOOP,
)


def qnx_mcp(theme: Theme) -> str:
    t = theme
    dark = t.name == "dark"
    c = Canvas(
        t,
        HEIGHT,
        "In 50 runs of a program that hangs, plain SSH left 50 processes running and qnx-mcp left none. "
        "Given 40 stale core files, gdb printed 30 unreadable stacks and 10 with the wrong function names, "
        "and qnx-mcp refused all 40.",
    )
    c.style(CSS)
    ring = "#474747" if dark else "#c9c9c5"
    fills = {"left": t.alert, "run": t.mute, "unreadable": t.faint, "wrong": t.alert, "refused": t.accent}

    def cell(x: float, top: float, tool: str, kinds: list[str], number: str, number_fill: str, label: str, start: float) -> None:
        c.add(c.text(x, top - 18, tool, font="medium", size=19, fill=t.ink))
        base, groups = [], {}
        for i, kind in enumerate(kinds):
            col, row = i % COLS, i // COLS
            cx, cy = x + R + STEP * col, top + R + STEP * row
            base.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{R - 0.75}"/>')
            groups.setdefault((col, kind), []).append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{R}"/>')
        c.add(f'<g fill="none" stroke="{ring}" stroke-width="1.5">{"".join(base)}</g>')
        for (col, kind), dots in groups.items():
            cls = "run" if kind == "run" else "ov"
            c.add(f'<g class="a {cls}" style="--d:{n(start + col * STAGGER)}s" fill="{fills[kind]}">{"".join(dots)}</g>')
        nx = x + COLS * STEP + 30
        c.add(c.text(nx, top + 58, number, font="display", size=64, fill=number_fill))
        c.add(c.text(nx + 3, top + 90, label, size=19, fill=t.mute))

    def title(y: float, lead: str, rest: str) -> None:
        c.add(rich(c, PAD, y, [(lead, "semibold", t.ink), (rest, "text", t.mute)], 21))

    left, right = PAD, 660
    title(92, "50 runs of a program that hangs.", " Each run times out.")
    cell(left, 154, "plain SSH", ["left"] * 50, "50", t.alert, "processes left running", 0.6)
    cell(right, 154, "qnx-mcp", ["run"] * 50, "0", t.ink, "processes left running", 0.6)

    c.add(f'<path d="M{PAD} 300H{WIDTH - PAD}" stroke="{t.line}"/>')
    title(350, "40 stale core files.", " Each comes from a different run than the one being debugged.")
    cell(left, 412, "gdb", ["unreadable"] * 30 + ["wrong"] * 10, "0", t.alert, "of 40 stacks right", 2.2)
    cell(right, 412, "qnx-mcp", ["refused"] * 40, "40", t.accent_ink, "refused, each with the reason", 2.2)

    ly = 531
    c.add(f'<circle cx="{left + R}" cy="{ly - 6}" r="{R - 1}" fill="{fills["unreadable"]}"/>')
    c.add(c.text(left + 26, ly, "30 unreadable", size=17, fill=t.mute))
    lx = left + 26 + c.ts.width("30 unreadable", "text", 17) + 28
    c.add(f'<circle cx="{n(lx + R)}" cy="{ly - 6}" r="{R - 1}" fill="{fills["wrong"]}"/>')
    c.add(c.text(lx + 26, ly, "10 with the wrong function names", size=17, fill=t.mute))
    return c.render()
