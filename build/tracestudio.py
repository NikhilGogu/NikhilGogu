"""QNX Trace Studio: the priority inversion from the repository's example trace, as three thread lanes."""
from __future__ import annotations

from canvas import PAD, WIDTH, Canvas, Theme, n
from shapes import fill_in, pill, rich, rrect

HEIGHT = 548
X0, X1 = 280, WIDTH - PAD
SPAN = X1 - X0
LANE_H = 60
TOPS = (100, 196, 292)
LOOP = 13

# The segments are drawn whole and a cover in the background colour shrinks
# towards the right edge, which shows them in time order.
CSS = fill_in(
    """
.stage{animation:stage @L@s ease infinite}
@keyframes stage{0%{opacity:0}3%,95%{opacity:1}100%{opacity:0}}
.cover{transform-origin:@X1@px 0;transform:scaleX(0);animation:cover @L@s linear infinite}
@keyframes cover{0%,4%{transform:scaleX(1)}42%,100%{transform:scaleX(0)}}
.head{opacity:0;animation:head @L@s linear infinite}
@keyframes head{0%,4%{transform:translateX(0);opacity:0}5%{opacity:1}42%{transform:translateX(@SPAN@px);opacity:1}45%,100%{transform:translateX(@SPAN@px);opacity:0}}
.note{animation:note @L@s ease infinite}
@keyframes note{0%,44%{opacity:0;transform:translateY(8px)}49%,100%{opacity:1;transform:none}}
.verdict{animation:verdict @L@s ease infinite}
@keyframes verdict{0%,52%{opacity:0;transform:translateY(8px)}57%,100%{opacity:1;transform:none}}
""",
    L=LOOP,
    X1=X1,
    SPAN=SPAN,
)

LANES = [
    ("hi", "priority 30", [(0, 0.34, "idle", "NANOSLEEP"), (0.34, 0.56, "send", "SEND"), (0.56, 0.86, "late", "SEND, past the deadline"), (0.86, 1, "idle", "")]),
    ("psrv-rx", "priority 10", [(0, 0.16, "idle", "RECEIVE"), (0.16, 0.24, "run", "RUN"), (0.24, 0.76, "ready", "READY"), (0.76, 0.86, "run", "RUN"), (0.86, 1, "idle", "RECEIVE")]),
    ("hog", "priority 20", [(0, 0.24, "idle", "NANOSLEEP"), (0.24, 0.76, "run", "RUNNING on CPU 0"), (0.76, 1, "idle", "NANOSLEEP")]),
]


def trace_studio(theme: Theme) -> str:
    t = theme
    dark = t.name == "dark"
    c = Canvas(
        t,
        HEIGHT,
        "Three thread lanes from a QNX kernel trace. hi, at priority 30, waits in SEND past its deadline. "
        "Its server psrv-rx, at priority 10, is READY. hog, at priority 20, holds CPU 0. "
        "Trace Studio reports a suspected priority inversion.",
    )
    c.style(CSS)

    def x(f: float) -> float:
        return X0 + SPAN * f

    styles = {
        "idle": (t.panel, t.faint, ""),
        "run": (t.ink2 if dark else "#262626", "#0b0b0b" if dark else "#ffffff", ""),
        "ready": ("url(#hatch)", t.accent_ink, f'stroke="{t.accent}" stroke-width="1.3"'),
        "send": (t.accent, "#0b0b0b", ""),
        "late": (t.alert, "#0b0b0b" if dark else "#ffffff", ""),
    }
    c.define(
        f'<pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="10" height="10" fill="{t.accent}" fill-opacity="{0.10 if dark else 0.12}"/>'
        f'<rect width="3.4" height="10" fill="{t.accent}" fill-opacity="{0.42 if dark else 0.5}"/></pattern>'
    )

    segs = []
    for (name, prio, parts), top in zip(LANES, TOPS):
        c.add(c.text(PAD, top + 27, name, font="monomed", size=24, fill=t.ink))
        c.add(c.text(PAD, top + 51, prio, size=17, fill=t.mute))
        for a, b, kind, label in parts:
            fill, ink, extra = styles[kind]
            xa, xb = x(a) + 2.5, x(b) - 2.5
            w = xb - xa
            segs.append(rrect(xa, top + 4, w, LANE_H - 8, 8, fill, "none", extra))
            lw = c.ts.width(label, "monomed", 15.5, tracking=0.02)
            if label and lw < w - 16:
                if kind == "ready":
                    segs.append(rrect(xa + w / 2 - lw / 2 - 10, top + 16, lw + 20, 28, 7, t.bg))
                segs.append(c.text(xa + w / 2, top + 35.5, label, font="monomed", size=15.5, fill=ink, anchor="middle", tracking=0.02))
    c.add(
        '<g class="a stage">'
        + "".join(segs)
        + f'<rect class="a cover" x="{X0 + 1}" y="{TOPS[0] + 1}" width="{SPAN - 2}" height="{TOPS[2] + LANE_H - TOPS[0] - 2}" fill="{t.bg}"/>'
    )
    c.add("".join(rrect(X0, top, SPAN, LANE_H, 10, "none", t.line) for top in TOPS))

    # The deadline of hi's request, and the playhead.
    dx = x(0.56)
    c.add(
        f'<path d="M{n(dx)} 76V{TOPS[0] + LANE_H + 8}" stroke="{t.ink2}" stroke-width="1.5" stroke-dasharray="5 5"/>'
        + c.text(dx, 62, "deadline", size=17, fill=t.mute, anchor="middle")
    )
    c.add(
        f'<g class="a head"><path d="M{X0} 84V{TOPS[2] + LANE_H + 10}" stroke="{t.ink}" stroke-opacity=".55" stroke-width="1.3"/>'
        f'<path d="M{X0 - 6} 76h12l-6 8z" fill="{t.ink}" fill-opacity=".7"/></g>'
    )

    # What the three lanes show together.
    bx1, bx2, by = x(0.24), x(0.76), TOPS[2] + LANE_H + 26
    mid = (bx1 + bx2) / 2
    mono = "monomed"
    c.add(
        f'<g class="a note"><path d="M{n(bx1)} {by - 9}v9H{n(bx2)}v-9" fill="none" stroke="{t.accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        + rich(c, mid, by + 38, [("hi", mono, t.ink), (" waits in SEND. Its server ", "text", t.mute), ("psrv-rx", mono, t.ink), (" is READY.", "text", t.mute)], 20, anchor="middle")
        + rich(c, mid, by + 67, [("hog", mono, t.ink), (" holds CPU 0, the only CPU the server may use.", "text", t.mute)], 20, anchor="middle")
        + "</g>"
    )
    c.add(pill(c, mid, by + 112, "suspected priority inversion", "semibold", 18, t.accent_ink, t.accent, attrs='class="a verdict"'))
    c.add("</g>")
    return c.render()
