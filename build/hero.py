"""The opening figure: a year of contributions drawn as a skyline."""
from __future__ import annotations

import math
from datetime import date

from canvas import PAD, WIDTH, Canvas, Theme, mix, n

HEIGHT = 560
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LEVELS = 8
MAX_BAR = 236
ROW_DX, ROW_DY = 6.4, 7.4
BASE_Y = HEIGHT - 92

CSS = """
.rs{transform-box:fill-box;transform-origin:50% 100%;animation:rs .95s cubic-bezier(.16,1,.3,1)}
@keyframes rs{from{transform:scaleY(0)}}
.rt{animation:rt .95s cubic-bezier(.16,1,.3,1)}
@keyframes rt{from{transform:translateY(var(--h))}}
.up{animation:up .9s cubic-bezier(.16,1,.3,1)}
@keyframes up{from{opacity:0;transform:translateY(14px)}}
.in{animation:in 1.2s ease-out}
@keyframes in{from{opacity:0}}
.roll{transform:translateY(var(--o));animation:roll 1.7s cubic-bezier(.2,.85,.2,1)}
@keyframes roll{from{transform:translateY(0)}}
.shine{transform:translateX(-300px) skewX(-18deg);animation:shine 11s cubic-bezier(.4,0,.2,1) infinite}
@keyframes shine{0%{transform:translateX(-300px) skewX(-18deg)}16%,100%{transform:translateX(1000px) skewX(-18deg)}}
.sweep{transform:translateX(-260px);animation:sweep 11s cubic-bezier(.4,0,.2,1) infinite}
@keyframes sweep{0%,8%{transform:translateX(-260px)}34%,100%{transform:translateX(1500px)}}
.beacon{transform-box:fill-box;transform-origin:center;animation:beacon 2.4s ease-out infinite}
@keyframes beacon{0%{transform:scale(.4);opacity:.9}100%{transform:scale(3.4);opacity:0}}
"""


def _ramp(theme: Theme, u: float) -> tuple[str, str, str, str]:
    """Front-top, front-bottom, top-face and side-face colours for a bar of relative height u."""
    if theme.name == "dark":
        return (
            mix("#a85a08", "#ffb04a", u),
            mix("#2b1803", "#7a4306", u),
            mix("#d98a2b", "#ffe2b3", u),
            mix("#4a2904", "#b3670f", u),
        )
    return (
        mix("#ffbf73", "#f08300", u),
        mix("#ffe2bd", "#ffb558", u),
        mix("#ffe6c4", "#ffb04a", u),
        mix("#f0b877", "#c96a00", u),
    )


def _height(count: int, peak: int) -> float:
    if count <= 0:
        return 0.0
    return 5 + (MAX_BAR - 5) * (math.log1p(count) / math.log1p(max(peak, 2))) ** 1.3


def _rolling(c: Canvas, x: float, y: float, value: str, size: float, fill: str, delay: float, uid: str) -> float:
    """Draw a number whose digits roll into place. Returns its width."""
    pitch = size * 1.3
    pen = x
    for i, ch in enumerate(value):
        adv = c.ts.width(ch, "display", size, tnum=True)
        if not ch.isdigit():
            c.add(c.text(pen, y, ch, font="display", size=size, fill=fill, tnum=True, attrs=f'class="a in" style="--d:{n(delay)}s"'))
            pen += adv
            continue
        d = int(ch)
        steps = 10 + d
        strip = "".join(
            c.text(pen, y + k * pitch, str(k % 10), font="display", size=size, fill=fill, tnum=True)
            for k in range(steps + 1)
        )
        cid = f"{uid}{i}"
        c.define(f'<clipPath id="{cid}"><rect x="{n(pen - 2)}" y="{n(y - size * 0.86)}" width="{n(adv + 4)}" height="{n(size * 1.12)}"/></clipPath>')
        c.add(
            f'<g clip-path="url(#{cid})"><g class="a roll" style="--o:{n(-steps * pitch)}px;--d:{n(delay + i * 0.12)}s">{strip}</g></g>'
        )
        pen += adv
    return pen - x


def hero(theme: Theme, weeks: list[list[dict]], stats: dict) -> str:
    """weeks: columns of {"date", "count", "weekday"}; stats: contributions, active_days, merged_prs, updated."""
    t = theme
    dark = t.name == "dark"
    c = Canvas(
        t,
        HEIGHT,
        f"Nikhil Reddy Gogu, PhD student in Finance at the ICMA Centre, University of Reading. "
        f"{stats['contributions']:,} contributions on GitHub in the last year on {stats['active_days']} days, "
        f"drawn as a skyline; {stats['merged_prs']} pull requests merged.",
    )
    c.style(CSS)

    cols = len(weeks)
    pitch = (WIDTH - 2 * PAD - 6 * ROW_DX - 6) / cols
    cw = pitch - 5.4
    cdx, cdy = ROW_DX - 1.5, -(ROW_DY - 1.9)
    peak = max((d["count"] for w in weeks for d in w), default=0)

    cells = []
    for i, week in enumerate(weeks):
        for d in week:
            k = 6 - d["weekday"]
            x = PAD + i * pitch + k * ROW_DX
            y = BASE_Y - k * ROW_DY
            cells.append((k, i, x, y, d))

    # Warm light on the floor under the busiest stretch.
    weight = sum(d["count"] for *_, d in cells) or 1
    cx = sum(x * d["count"] for _, _, x, _, d in cells) / weight if peak else WIDTH * 0.7
    c.define(
        f'<radialGradient id="pool" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{t.accent}" stop-opacity="{0.20 if dark else 0.09}"/>'
        f'<stop offset="1" stop-color="{t.accent}" stop-opacity="0"/></radialGradient>'
    )
    c.add(f'<ellipse class="a in" style="--d:1.1s" cx="{n(cx)}" cy="{BASE_Y - 46}" rx="430" ry="190" fill="url(#pool)"/>')

    # Ground tiles.
    tile_fill = "#151515" if dark else "#f2f2f0"
    tile_line = "#242424" if dark else "#e2e2df"
    tiles = []
    for k, i, x, y, d in cells:
        tiles.append(f"M{n(x)} {n(y)}h{n(cw)}l{n(cdx)} {n(cdy)}h{n(-cw)}z")
    c.add(f'<path class="a in" style="--d:.1s" d="{"".join(tiles)}" fill="{tile_fill}" stroke="{tile_line}" stroke-width=".8"/>')

    for q in range(LEVELS):
        top, bottom, _, _ = _ramp(t, q / (LEVELS - 1))
        c.define(
            f'<linearGradient id="f{q}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
        )

    c.define(
        f'<linearGradient id="mirror" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.accent}" stop-opacity="{0.30 if dark else 0.22}"/>'
        f'<stop offset="1" stop-color="{t.accent}" stop-opacity="0"/></linearGradient>'
    )
    bars, glow, silhouettes, mirrors = [], [], [], []
    latest = None
    for k, i, x, y, d in sorted(cells, key=lambda cell: (-cell[0], cell[1])):
        h = _height(d["count"], peak)
        if h <= 0:
            continue
        u = h / MAX_BAR
        q = min(LEVELS - 1, int(u * LEVELS))
        _, _, top_fill, side_fill = _ramp(t, q / (LEVELS - 1))
        delay = 0.35 + i * 0.022 + (6 - k) * 0.012
        front = f'<rect class="a rs" x="{n(x)}" y="{n(y - h)}" width="{n(cw)}" height="{n(h)}" fill="url(#f{q})"/>'
        side = (
            f'<path class="a rs" d="M{n(x + cw)} {n(y)}l{n(cdx)} {n(cdy)}v{n(-h)}l{n(-cdx)} {n(-cdy)}z" fill="{side_fill}"/>'
        )
        top = f'<path class="a rt" d="M{n(x)} {n(y - h)}h{n(cw)}l{n(cdx)} {n(cdy)}h{n(-cw)}z" fill="{top_fill}"/>'
        if u > 0.25:
            top += f'<path class="a rt" d="M{n(x)} {n(y - h + 0.5)}h{n(cw)}" stroke="#fff" stroke-opacity="{0.55 if dark else 0.7}" stroke-width="1"/>'
        mirrors.append(f'<rect x="{n(x)}" y="{n(y + 1.5)}" width="{n(cw)}" height="{n(min(h * 0.5, 15 + k * ROW_DY))}"/>')
        bars.append(f'<g style="--d:{n(delay)}s;--h:{n(h)}px">{front}{side}{top}</g>')
        silhouettes.append(
            f"M{n(x)} {n(y)}h{n(cw)}l{n(cdx)} {n(cdy)}v{n(-h)}h{n(-cw)}l{n(-cdx)} {n(-cdy)}z"
        )
        if u > 0.45:
            glow.append(f'<rect x="{n(x - 2)}" y="{n(y - h)}" width="{n(cw + 4)}" height="{n(h)}"/>')
        if latest is None or d["date"] > latest[0]:
            latest = (d["date"], x + cw / 2 + cdx / 2, y - h + cdy / 2)

    c.add(f'<g class="a in" style="--d:1.5s" fill="url(#mirror)">{"".join(mirrors)}</g>')
    if dark and glow:
        c.define('<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>')
        c.add(f'<g class="a in" style="--d:1.3s" filter="url(#glow)" fill="{t.accent}" opacity=".34">{"".join(glow)}</g>')
    c.add("".join(bars))

    # A band of light crosses the finished skyline.
    c.define(f'<clipPath id="bars"><path d="{"".join(silhouettes)}"/></clipPath>')
    c.define(
        '<linearGradient id="band" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity="{0.5 if dark else 0.6}"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    c.add(
        f'<g clip-path="url(#bars)"><rect class="a sweep" style="--d:3.4s" x="0" y="{BASE_Y - MAX_BAR - 70}" '
        f'width="230" height="{MAX_BAR + 90}" fill="url(#band)"/></g>'
    )
    if latest:
        _, bx, by = latest
        dot = t.ink if dark else t.accent_ink
        c.add(
            f'<g class="a in" style="--d:3s"><circle class="a beacon" style="--d:3s" cx="{n(bx)}" cy="{n(by)}" r="3.2" fill="{dot}"/>'
            f'<circle cx="{n(bx)}" cy="{n(by)}" r="2.4" fill="{dot}"/></g>'
        )

    # Month labels under the front row.
    last_month, last_col = None, -9
    for i, week in enumerate(weeks):
        first = date.fromisoformat(week[0]["date"])
        if first.month != last_month and i - last_col >= 3 and i < cols - 1:
            c.add(c.text(PAD + i * pitch, BASE_Y + 30, MONTHS[first.month - 1], size=15, fill=t.faint, attrs=f'class="a in" style="--d:{n(0.5 + i * 0.022)}s"'))
            last_col = i
        last_month = first.month
    c.add(
        c.text(WIDTH - PAD, BASE_Y + 58, f"GitHub contributions, updated {stats['updated']}", size=15, fill=t.faint, anchor="end", attrs='class="a in" style="--d:1.8s"')
    )

    # Name and role.
    name = "Nikhil Reddy Gogu"
    c.add(c.text(PAD, 132, name, font="display", size=64, fill=t.ink, tracking=-0.021, attrs='class="a up" style="--d:.05s"'))
    c.define(
        '<linearGradient id="glint" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<mask id="namemask" maskUnits="userSpaceOnUse" x="0" y="60" width="1280" height="100">'
        '<rect class="a shine" style="--d:1.6s" x="0" y="60" width="210" height="100" fill="url(#glint)"/></mask>'
    )
    c.add(f'<g mask="url(#namemask)">{c.text(PAD, 132, name, font="display", size=64, fill=t.accent if dark else t.accent_ink, tracking=-0.021)}</g>')
    c.add(c.text(PAD, 180, "PhD student in Finance", font="medium", size=25, fill=t.ink2, attrs='class="a up" style="--d:.2s"'))
    c.add(c.text(PAD, 215, "ICMA Centre, University of Reading", size=25, fill=t.mute, attrs='class="a up" style="--d:.3s"'))

    # Three counts, right-aligned.
    items = [
        (f"{stats['merged_prs']:,}", "pull requests merged"),
        (f"{stats['active_days']:,}", "active days"),
        (f"{stats['contributions']:,}", "contributions in the last year"),
    ]
    right = WIDTH - PAD
    for j, (value, label) in enumerate(items):
        vw = c.ts.width(value, "display", 44, tnum=True)
        lw = c.ts.width(label, "text", 16.5)
        block = max(vw, lw)
        x = right - block
        _rolling(c, x, 126, value, 44, t.ink, 0.9 + (2 - j) * 0.18, f"r{j}")
        c.add(c.text(x, 155, label, size=16.5, fill=t.mute, attrs=f'class="a in" style="--d:{n(1.0 + (2 - j) * 0.18)}s"'))
        right = x - 36

    return c.render()
