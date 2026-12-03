"""Measure first: which of the competition's public tasks pass both controls, and what E4B resolved on them."""
from __future__ import annotations

from canvas import PAD, WIDTH, Canvas, Theme, n
from shapes import fill_in, pct, rich

HEIGHT = 480
LOOP = 14
COLS, ROWS, R, STEP = 43, 3, 9, 27
TOP = 122
SCAN, SWEEP, HOLD = 0.6, 1.8, 11.2  # the check starts, takes this long, and its result stays this long
PUBLIC, SOUND = 129, 50
REACH = STEP * (COLS - 1)

CSS = fill_in(
    """
.ov{animation:ov @L@s linear infinite}
@keyframes ov{0%{opacity:0}1%,@H@{opacity:1}@H2@,100%{opacity:0}}
.scan{opacity:0;animation:scan @L@s linear infinite}
@keyframes scan{0%,@A0@{transform:translateX(0);opacity:0}@A1@{transform:translateX(0);opacity:1}@A2@{transform:translateX(@REACH@px);opacity:1}@A3@,100%{transform:translateX(@REACH@px);opacity:0}}
""",
    L=LOOP,
    REACH=REACH,
    H=pct(HOLD, LOOP),
    H2=pct(HOLD + 0.14, LOOP),
    A0=pct(SCAN - 0.05, LOOP),
    A1=pct(SCAN, LOOP),
    A2=pct(SCAN + SWEEP, LOOP),
    A3=pct(SCAN + SWEEP + 0.07, LOOP),
)


def measure_first(theme: Theme) -> str:
    t = theme
    dark = t.name == "dark"
    c = Canvas(
        t,
        HEIGHT,
        "Of the competition's 129 public tasks, 50 pass both controls: the reference patch passes and an empty patch fails. "
        "On those 50 tasks, Gemma 4 E4B resolved 3 with the starter agent and 7 with cx. "
        "The release also lists 86 evaluation tasks, one per repository, and 3,046 training tasks from other repositories.",
    )
    c.style(CSS)
    grey = "#3d3d3d" if dark else "#cfcfcb"
    ring = "#474747" if dark else "#c9c9c5"

    c.add(rich(c, PAD, 92, [("129 public tasks", "semibold", t.ink), (" in the competition", "text", t.mute)], 21))
    base, checked = [], []
    for col in range(COLS):
        cx = PAD + R + STEP * col
        dots = []
        for row in range(ROWS):
            i = col * ROWS + row
            if i >= PUBLIC:
                break
            cy = TOP + R + STEP * row
            base.append(f'<circle cx="{n(cx)}" cy="{cy}" r="{R}"/>')
            if i < SOUND:
                dots.append(f'<circle cx="{n(cx)}" cy="{cy}" r="{R}" fill="{t.accent}"/>')
            else:
                dots.append(f'<circle cx="{n(cx)}" cy="{cy}" r="{R - 0.75}" fill="{t.bg}" stroke="{ring}" stroke-width="1.5"/>')
        delay = SCAN + SWEEP * col / (COLS - 1)
        # A slightly larger background disc hides the grey dot's edge under each result.
        cover = "".join(f'<circle cx="{n(cx)}" cy="{TOP + R + STEP * row}" r="{R + 1}" fill="{t.bg}"/>' for row in range(len(dots)))
        checked.append(f'<g class="a ov" style="--d:{n(delay)}s">{cover}{"".join(dots)}</g>')
    c.add(f'<g fill="{grey}">{"".join(base)}</g>', "".join(checked))
    bottom = TOP + 2 * R + STEP * (ROWS - 1)
    c.add(f'<path class="a scan" d="M{PAD + R} {TOP - 12}V{bottom + 12}" stroke="{t.ink}" stroke-width="1.6" stroke-linecap="round"/>')
    c.add(
        rich(
            c,
            PAD,
            bottom + 48,
            [("50 pass both controls.", "semibold", t.ink), (" The reference patch passes and an empty patch fails.", "text", t.mute)],
            21,
        )
    )

    c.add(f'<path d="M{PAD} {bottom + 84}H{WIDTH - PAD}" stroke="{t.line}"/>')
    y = bottom + 132
    c.add(rich(c, PAD, y, [("Gemma 4 E4B", "semibold", t.ink), (" on those 50 tasks", "text", t.mute)], 21))
    for k, (label, solved) in enumerate((("starter agent", 3), ("with cx", 7))):
        ry = y + 50 + 44 * k
        c.add(c.text(PAD, ry, label, size=19, fill=t.ink2))
        c.add("".join(f'<circle cx="{230 + R + STEP * i}" cy="{ry - 6}" r="{R}" fill="{t.accent}"/>' for i in range(solved)))
        c.add(rich(c, 230 + STEP * solved + 8, ry, [(str(solved), "semibold", t.ink), (" resolved", "text", t.mute)], 19))

    # What the release holds besides the public tasks.
    for x, value, lines in ((720, "86", ("evaluation tasks,", "one per repository")), (960, "3,046", ("training tasks from", "other repositories"))):
        c.add(c.text(x, y + 44, value, font="display", size=46, fill=t.ink))
        for k, line in enumerate(lines):
            c.add(c.text(x + 2, y + 72 + 24 * k, line, size=17, fill=t.mute))
    return c.render()
