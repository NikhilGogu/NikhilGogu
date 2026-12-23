"""IEEE challenge: passages found in long reports, an answer written from them, and the place in Phase 1."""
from __future__ import annotations

from canvas import PAD, WIDTH, Canvas, Theme, mix, n
from shapes import fill_in, pct, rich, rrect, window

HEIGHT = 500
LOOP = 14
SCAN, SWEEP, END = 0.6, 2.2, 13.4  # the search starts, takes this long, and everything it led to stays until the end
TOP, TALL = 112, 220  # the band the three stages share
PAGES_W, PAGE_W, PAGE_H, GAP = 340, 76, 104, 12
CARDS_X, CARDS_W, CARD_H = 488, 340, 64
ANSWER_X, ANSWER_W = 912, 304
ENTRIES, PLACE = 125, 2

LINES = (50, 44, 52, 38, 48, 53, 41, 47)
FOUND = ((4, 2, 3), (1, 3, 2), (7, 1, 3))  # page, first line, number of lines
PASSAGES = ((286, 268, 150), (274, 292, 196), (290, 252, 118))
ANSWER = (252, 232, 258, 204, 246, 222, 258, 148)
SOURCES = {1: 0, 4: 1, 7: 2}  # lines of the answer that end on a passage

CSS = fill_in(
    """
.scan{opacity:0;animation:scan @L@s linear infinite}
@keyframes scan{0%,@A0@{transform:translateX(0);opacity:0}@A1@{transform:translateX(0);opacity:1}@A2@{transform:translateX(@W@px);opacity:1}@A3@,100%{transform:translateX(@W@px);opacity:0}}
.hop{opacity:0;animation:hop @L@s linear infinite}
@keyframes hop{0%{transform:translateX(0);opacity:0}.7%{opacity:1}4.3%{opacity:1}5%,100%{transform:translateX(46px);opacity:0}}
""",
    L=LOOP,
    W=PAGES_W,
    A0=pct(SCAN - 0.05, LOOP),
    A1=pct(SCAN, LOOP),
    A2=pct(SCAN + SWEEP, LOOP),
    A3=pct(SCAN + SWEEP + 0.07, LOOP),
)


def ieee(theme: Theme) -> str:
    t = theme
    grey = "#3d3d3d" if t.name == "dark" else "#cfcfcb"
    written = mix(t.ink2, t.bg, 0.22)
    c = Canvas(
        t,
        HEIGHT,
        "The system searches long technical reports, keeps the passages that matter, and a language model answers from them. "
        "A solo entry, it came second of 125 in Phase 1.",
    )
    c.style(CSS)
    mid = TOP + TALL / 2
    moments: list[str] = []

    def from_(start: float) -> str:
        """The class of a part that appears at this time and leaves with all the others."""
        name = f"k{len(moments)}"
        moments.append(name)
        c.style(window(name, start, END, LOOP) + f".{name}{{animation:{name} {LOOP}s linear infinite}}")
        return f'class="a {name}"'

    for x, label in ((PAD, "Long technical reports"), (CARDS_X, "The right passages"), (ANSWER_X, "An answer from them")):
        c.add(c.text(x, 84, label, font="semibold", size=21, fill=t.ink))

    # The reports, and the lines the search finds in them.
    hits = {(page, line): k for k, (page, first, count) in enumerate(FOUND) for line in range(first, first + count)}
    base, lit = [], []
    for page in range(8):
        px = PAD + (PAGE_W + GAP) * (page % 4)
        py = TOP + (PAGE_H + GAP) * (page // 4)
        base.append(rrect(px, py, PAGE_W, PAGE_H, 7, t.panel, t.line))
        for i in range(8):
            w = LINES[(i + 3 * page) % len(LINES)]
            y = py + 15 + 10 * i
            base.append(rrect(px + 11, y, w, 4, 2, grey))
            if (page, i) in hits:
                start = SCAN + 0.12 + SWEEP * (px + 11 + w / 2 - PAD) / PAGES_W
                lit.append(f"<g {from_(start)}>{rrect(px + 11, y, w, 4, 2, t.accent)}</g>")
    c.add("".join(base), "".join(lit))
    c.add(f'<path class="a scan" d="M{PAD} {TOP - 10}V{TOP + TALL + 10}" stroke="{t.ink}" stroke-width="1.6" stroke-linecap="round"/>')

    # From one stage to the next.
    for x, start in ((PAD + PAGES_W + 16, SCAN + SWEEP), (CARDS_X + CARDS_W + 16, SCAN + SWEEP + 1.9)):
        c.add(f'<path d="M{x} {n(mid)}h52m-7 -6l7 6l-7 6" fill="none" stroke="{t.faint}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
        c.add(f'<circle class="a hop" style="--d:{n(start)}s" cx="{x + 2}" cy="{n(mid)}" r="4" fill="{t.accent}"/>')

    # The passages that were kept.
    for k, widths in enumerate(PASSAGES):
        y = TOP + (CARD_H + 14) * k
        lines = "".join(rrect(CARDS_X + 24, y + 15 + 13 * i, w, 6, 3, t.mute) for i, w in enumerate(widths))
        c.add(
            rrect(CARDS_X, y, CARDS_W, CARD_H, 9, "none", t.line),
            f"<g {from_(SCAN + SWEEP + 0.9 + 0.25 * k)}>"
            + rrect(CARDS_X, y, CARDS_W, CARD_H, 9, t.panel, t.line)
            + rrect(CARDS_X + 10, y + 12, 4, CARD_H - 24, 2, t.accent)
            + lines
            + "</g>",
        )

    # The answer, with a mark where it rests on a passage.
    c.add(rrect(ANSWER_X, TOP, ANSWER_W, TALL, 9, t.panel, t.line))
    for i, w in enumerate(ANSWER):
        y = TOP + 26 + 23 * i
        mark = rrect(ANSWER_X + 22 + w - 18, y, 18, 7, 3.5, t.accent) if i in SOURCES else ""
        w = w - 24 if i in SOURCES else w
        c.add(f"<g {from_(SCAN + SWEEP + 2.8 + 0.16 * i)}>{rrect(ANSWER_X + 22, y, w, 7, 3.5, written)}{mark}</g>")

    # Every entry of Phase 1 in order, first place on the left.
    y = TOP + TALL + 44
    c.add(f'<path d="M{PAD} {y}H{WIDTH - PAD}" stroke="{t.line}"/>')
    c.add(rich(c, PAD, y + 48, [("Second of 125", "semibold", t.ink), (" in Phase 1, as a solo entry", "text", t.mute)], 21))
    r, big = 3, 5.3
    step = (WIDTH - 2 * PAD - 2 * r) / (ENTRIES - 1)
    dots = []
    for i in range(ENTRIES):
        cx = PAD + r + step * i
        if i != PLACE - 1:
            dots.append(f'<circle cx="{n(cx)}" cy="{y + 80}" r="{r}"/>')
    c.add(f'<g fill="{grey}">{"".join(dots)}</g>')
    c.add(f'<circle cx="{n(PAD + r + step * (PLACE - 1))}" cy="{y + 80}" r="{big}" fill="{t.accent}"/>')
    return c.render()
