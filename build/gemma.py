"""Gemma 4 Developer Agent Competition: five tries at a task, the repository's tests, a vote, and the place it took."""
from __future__ import annotations

from canvas import PAD, WIDTH, Canvas, Theme, mix, n
from shapes import fill_in, rich, rrect, window

HEIGHT = 540
LOOP = 14
WRITE, TEST, VOTE, END = 0.6, 3.0, 5.0, 13.4  # when each stage starts, and when everything clears again
TOP, TALL = 112, 220  # the band the three stages share
ROW_H, ROW_GAP = 36, 10
TRIES_W = 340
TESTS_X, TESTS_W, TESTS = 488, 340, 12
PATCH_X, PATCH_W = 912, 304
TEAMS, PLACE = 863, 5
PER_ROW = 144

# For each try: where on its two lines the change sits, and the test it breaks, if any.
TRIES = ((0, 3), (1, 1), (0, 3), (1, 4), (0, 1))
BREAKS = {1: 6, 4: 3}
AGREE = (0, 2)
SEGMENTS = ((46, 62, 34, 70, 52), (58, 40, 66, 48, 44))
PATCH = ((132, 0), (86, 1), (118, 1), (74, 0), (154, 0), (96, 1), (128, 0), (64, 0))  # width, changed or not

CSS = fill_in(
    """
.hop{opacity:0;animation:hop @L@s linear infinite}
@keyframes hop{0%{transform:translateX(0);opacity:0}.7%{opacity:1}4.3%{opacity:1}5%,100%{transform:translateX(46px);opacity:0}}
""",
    L=LOOP,
)


def gemma(theme: Theme) -> str:
    t = theme
    grey = "#3d3d3d" if t.name == "dark" else "#cfcfcb"
    written = mix(t.ink2, t.bg, 0.22)
    c = Canvas(
        t,
        HEIGHT,
        "A small Gemma model tries each coding task five times. The repository's own tests rule out the tries that break something, "
        "and a vote among the rest decides which changes stay. The entry placed 5th of 863 teams on the small-model leaderboard, "
        "tied on score with 1st place.",
    )
    c.style(CSS)
    moments: list[str] = []

    def from_(start: float) -> str:
        """The class of a part that appears at this time and leaves with all the others."""
        name = f"k{len(moments)}"
        moments.append(name)
        c.style(window(name, start, END, LOOP) + f".{name}{{animation:{name} {LOOP}s linear infinite}}")
        return f'class="a {name}"'

    for x, label in ((PAD, "Five tries at each task"), (TESTS_X, "The repository’s own tests"), (PATCH_X, "A vote on what stays")):
        c.add(c.text(x, 84, label, font="semibold", size=21, fill=t.ink))

    def row(k: int) -> float:
        return TOP + (ROW_H + ROW_GAP) * k

    # The tries: the same two lines of code each time, with the change in a different place.
    for k, change in enumerate(TRIES):
        y = row(k)
        c.add(rrect(PAD, y, TRIES_W, ROW_H, 8, t.panel, t.line))
        step = 0
        for line, widths in enumerate(SEGMENTS):
            x = PAD + 16
            for i, w in enumerate(widths):
                fill = t.accent if (line, i) == change else t.mute
                c.add(f"<g {from_(WRITE + 0.1 * k + 0.13 * step)}>{rrect(x, y + 10 + 11 * line, w, 5, 2.5, fill)}</g>")
                x += w + 8
                step += 1

    mid = TOP + TALL / 2
    x = PAD + TRIES_W + 16
    c.add(f'<path d="M{x} {n(mid)}h52m-7 -6l7 6l-7 6" fill="none" stroke="{t.faint}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    c.add(f'<circle class="a hop" style="--d:{n(TEST - 0.5)}s" cx="{x + 2}" cy="{n(mid)}" r="4" fill="{t.accent}"/>')

    # The tests: a try is out at the first one it breaks.
    gap = (TESTS_W - 50) / (TESTS - 1)
    for k in range(len(TRIES)):
        cy = row(k) + ROW_H / 2
        c.add(f'<g fill="{grey}">' + "".join(f'<circle cx="{n(TESTS_X + 6 + gap * i)}" cy="{n(cy)}" r="5"/>' for i in range(TESTS)) + "</g>")
        for i in range(TESTS):
            start = TEST + 0.1 * i + 0.05 * k
            cx = TESTS_X + 6 + gap * i
            if BREAKS.get(k) == i:
                cross = f'<path d="M{n(cx - 5)} {n(cy - 5)}l10 10m0 -10l-10 10" stroke="{t.alert}" stroke-width="2.6" stroke-linecap="round"/>'
                c.add(f'<g {from_(start)}><circle cx="{n(cx)}" cy="{n(cy)}" r="6.5" fill="{t.bg}"/>{cross}</g>')
                break
            c.add(f'<circle {from_(start)} cx="{n(cx)}" cy="{n(cy)}" r="5" fill="{written}"/>')
        end = TESTS_X + TESTS_W - 14
        if k in BREAKS:
            veil = rrect(PAD - 1, row(k) - 1, TRIES_W + 2, ROW_H + 2, 9, t.bg, "none", 'opacity="0.62"')
            c.add(f"<g {from_(TEST + 1.5)}>{veil}</g>")
        else:
            c.add(
                f'<path {from_(TEST + 1.4 + 0.05 * k)} d="M{end - 6} {n(cy)}l4.5 5l8.5 -10" fill="none" stroke="{t.ink}" '
                'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            )

    # The vote: the tries that agree carry the change into the patch.
    x0, x1 = TESTS_X + TESTS_W + 14, PATCH_X - 10
    for k in sorted(set(range(len(TRIES))) - set(BREAKS), key=lambda k: k in AGREE):
        y = row(k) + ROW_H / 2
        wins = k in AGREE
        c.add(
            f'<path {from_(VOTE + (0.0 if wins else 0.35))} d="M{x0} {n(y)}C{x0 + 34} {n(y)} {x1 - 34} {n(mid)} {x1} {n(mid)}" fill="none" '
            f'stroke="{t.accent if wins else t.mute}" stroke-width="{2.4 if wins else 1.8}" stroke-linecap="round"'
            + ("" if wins else ' stroke-dasharray="1 6"')
            + "/>"
        )

    c.add(rrect(PATCH_X, TOP, PATCH_W, TALL, 9, t.panel, t.line))
    for i, (w, changed) in enumerate(PATCH):
        y = TOP + 26 + 23 * i
        x = PATCH_X + 22 + (28 if i in (1, 2, 5, 6) else 0)
        tail = PATCH_W - 44 - (x - PATCH_X - 22) - w - 10
        tail = min(tail, 92 - 9 * (i % 3))
        body = rrect(x, y, w, 7, 3.5, t.accent if changed else written) + rrect(x + w + 10, y, tail, 7, 3.5, t.accent if changed else written)
        c.add(f"<g {from_(VOTE + 0.9 + 0.14 * i)}>{body}</g>")

    # Every team on the leaderboard in order, first place at the top left.
    y = TOP + TALL + 44
    c.add(f'<path d="M{PAD} {y}H{WIDTH - PAD}" stroke="{t.line}"/>')
    c.add(rich(c, PAD, y + 48, [("5th of 863 teams", "semibold", t.ink), (" on the small-model leaderboard, tied on score with 1st place", "text", t.mute)], 21))
    r, big = 2.5, 5
    step = (WIDTH - 2 * PAD - 2 * r) / (PER_ROW - 1)
    marks = []
    for i in range(TEAMS):
        if i != PLACE - 1:
            marks.append(f"M{n(PAD + r + step * (i % PER_ROW))} {n(y + 80 + step * (i // PER_ROW))}h0")
    c.add(f'<path d="{"".join(marks)}" stroke="{grey}" stroke-width="{2 * r}" stroke-linecap="round"/>')
    c.add(f'<circle cx="{n(PAD + r + step * (PLACE - 1))}" cy="{y + 80}" r="{big}" fill="{t.accent}"/>')
    return c.render()
