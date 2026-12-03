"""Small drawing and timing helpers shared by the figures."""
from __future__ import annotations

from canvas import Canvas, n


def rrect(x: float, y: float, w: float, h: float, r: float, fill: str = "none", stroke: str = "none", attrs: str = "") -> str:
    extra = f" {attrs}" if attrs else ""
    line = f' stroke="{stroke}"' if stroke != "none" else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}"{line}{extra}/>'


def rich(c: Canvas, x: float, y: float, parts: list[tuple[str, str, str]], size: float, anchor: str = "start", attrs: str = "") -> str:
    """One line built from (text, font, fill) runs, so names can sit in monospace inside a sentence."""
    sizes = [size * (0.94 if font.startswith("mono") else 1) for _, font, _ in parts]
    widths = [c.ts.width(text, font, s) for (text, font, _), s in zip(parts, sizes)]
    total = sum(widths)
    pen = x - (total / 2 if anchor == "middle" else total if anchor == "end" else 0)
    out = []
    for (text, font, fill), s, w in zip(parts, sizes, widths):
        out.append(c.text(pen, y, text, font=font, size=s, fill=fill))
        pen += w
    extra = f" {attrs}" if attrs else ""
    return f"<g{extra}>{''.join(out)}</g>"


def pill(c: Canvas, cx: float, cy: float, text: str, font: str, size: float, ink: str, stroke: str, fill: str = "none", pad: float = 20, attrs: str = "") -> str:
    w = c.ts.width(text, font, size) + pad * 2
    h = size * 2.05
    extra = f" {attrs}" if attrs else ""
    return (
        f"<g{extra}>"
        + rrect(cx - w / 2, cy - h / 2, w, h, h / 2, fill, stroke, 'stroke-width="1.5"')
        + c.text(cx, cy + size * 0.36, text, font=font, size=size, fill=ink, anchor="middle")
        + "</g>"
    )


def pct(seconds: float, loop: float) -> str:
    """A time in the loop as a keyframe percentage."""
    return f"{max(0.0, min(100.0, seconds / loop * 100)):.2f}%"


def window(name: str, start: float, end: float, loop: float, fade: float = 0.25) -> str:
    """Keyframes that show an element between two times of the loop and hide it outside them."""
    a, b, c, d = (pct(s, loop) for s in (start - fade, start, end, end + fade))
    return f"@keyframes {name}{{0%,{a}{{opacity:0}}{b},{c}{{opacity:1}}{d},100%{{opacity:0}}}}"


def fill_in(css: str, **values: object) -> str:
    """Replace @NAME@ markers, so the braces of a stylesheet need no escaping."""
    for key, value in values.items():
        css = css.replace(f"@{key}@", str(value))
    return css
