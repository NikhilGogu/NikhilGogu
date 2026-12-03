"""Ferrotensor: the pull requests most recently merged upstream."""
from __future__ import annotations

from datetime import date

from canvas import PAD, WIDTH, Canvas, Theme, n

ROW = 56
SHOWN = 7
FIRST = 172
RAIL = PAD + 10

CSS = """
.pulse{opacity:0;transform-box:fill-box;transform-origin:center;animation:pulse 9s ease-out infinite}
@keyframes pulse{0%{opacity:0;transform:scale(1)}1%{opacity:.9;transform:scale(1)}11%,100%{opacity:0;transform:scale(3.2)}}
"""


def _day(iso: str) -> str:
    d = date.fromisoformat(iso[:10])
    return f"{d.day} {d:%b %Y}"


def ferrotensor(theme: Theme, prs: list[dict], total: int, updated: str) -> str:
    """prs: {"number", "title", "merged"} with the most recent first; total: how many are merged upstream."""
    t = theme
    rows = prs[:SHOWN]
    height = FIRST + ROW * (len(rows) - 1) + 96
    c = Canvas(
        t,
        height,
        f"{total} pull requests merged into Ferrotensor. The most recent: " + "; ".join(p["title"] for p in rows) + ".",
    )
    c.style(CSS)

    count = str(total)
    c.add(c.text(PAD, 104, count, font="display", size=48, fill=t.ink))
    c.add(c.text(PAD + c.ts.width(count, "display", 48) + 14, 104, "pull requests merged into Ferrotensor", size=21, fill=t.mute))

    last = FIRST + ROW * (len(rows) - 1)
    c.add(f'<path d="M{RAIL} {FIRST}V{last}" stroke="{t.line}" stroke-width="2"/>')
    room = WIDTH - PAD - 132 - (PAD + 124)
    for i, pr in enumerate(rows):
        y = FIRST + ROW * i
        title = pr["title"]
        while c.ts.width(title, "text", 20) > room:
            title = title[:-2].rstrip() + "…"
        c.add(f'<circle class="a pulse" style="--d:{n(1 + i * 0.3)}s" cx="{RAIL}" cy="{y}" r="6" fill="none" stroke="{t.accent}" stroke-width="1.5"/>')
        fill = t.accent if i == 0 else t.bg
        c.add(f'<circle cx="{RAIL}" cy="{y}" r="6" fill="{fill}" stroke="{t.accent}" stroke-width="2"/>')
        c.add(c.text(PAD + 44, y + 7, f"#{pr['number']}", font="monomed", size=19, fill=t.accent_ink))
        c.add(c.text(PAD + 124, y + 7, title, size=20, fill=t.ink))
        c.add(c.text(WIDTH - PAD, y + 7, _day(pr["merged"]), size=17, fill=t.mute, anchor="end", tnum=True))
    c.add(c.text(WIDTH - PAD, height - 34, f"Merged pull requests, updated {updated}", size=15, fill=t.faint, anchor="end"))
    return c.render()
