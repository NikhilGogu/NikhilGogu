"""Text set as glyph outlines.

An SVG shown through an <img> tag cannot load a web font, and system fonts
differ from one machine to the next. Each glyph is therefore drawn once as a
path and placed with <use>, shaped by HarfBuzz so kerning and tabular figures
match the typeface.
"""
from __future__ import annotations

from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parent.parent / "fonts"

FILES = {
    "display": "Inter-Display-SemiBold.ttf",
    "text": "Inter-Text-Regular.ttf",
    "medium": "Inter-Text-Medium.ttf",
    "semibold": "Inter-Text-SemiBold.ttf",
    "mono": "JetBrainsMono-Regular.ttf",
    "monomed": "JetBrainsMono-Medium.ttf",
}
CODES = {name: chr(ord("a") + i) for i, name in enumerate(FILES)}


class Face:
    def __init__(self, name: str) -> None:
        path = FONTS / FILES[name]
        self.code = CODES[name]
        self.tt = TTFont(path)
        self.upm = self.tt["head"].unitsPerEm
        self.font = hb.Font(hb.Face(path.read_bytes()))
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        os2 = self.tt["OS/2"]
        self.cap = getattr(os2, "sCapHeight", 0) or int(self.upm * 0.72)
        self.xheight = getattr(os2, "sxHeight", 0) or int(self.upm * 0.52)

    def shape(self, text: str, features: dict[str, bool] | None = None):
        if not text:
            return []
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, features or {})
        return [
            (info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
        ]

    def outline(self, gid: int) -> str:
        pen = SVGPathPen(self.glyphs)
        self.glyphs[self.order[gid]].draw(pen)
        return pen.getCommands()


_FACES: dict[str, Face] = {}


def face(name: str) -> Face:
    if name not in _FACES:
        _FACES[name] = Face(name)
    return _FACES[name]


def _n(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Typesetter:
    """Collects the glyphs one document uses and hands back <use> runs."""

    def __init__(self) -> None:
        self._defs: dict[str, str] = {}

    def width(self, text: str, font: str, size: float, tracking: float = 0.0, tnum: bool = False) -> float:
        f = face(font)
        run = f.shape(text, {"tnum": True} if tnum else None)
        return sum(adv + tracking * f.upm for _, adv, _, _ in run) * size / f.upm

    def text(
        self,
        x: float,
        y: float,
        text: str,
        font: str = "text",
        size: float = 16,
        fill: str = "#000",
        anchor: str = "start",
        tracking: float = 0.0,
        tnum: bool = False,
        attrs: str = "",
    ) -> str:
        """One line of text with its baseline at y. tracking is in em."""
        f = face(font)
        run = f.shape(text, {"tnum": True} if tnum else None)
        scale = size / f.upm
        track = tracking * f.upm
        total = sum(adv + track for _, adv, _, _ in run)
        if anchor == "middle":
            x -= total * scale / 2
        elif anchor == "end":
            x -= total * scale
        uses, pen = [], 0.0
        for gid, adv, dx, dy in run:
            d = self._glyph(f, gid)
            if d:
                pos = f' x="{_n(pen + dx)}"' if pen + dx else ""
                pos += f' y="{_n(dy)}"' if dy else ""
                uses.append(f'<use href="#{f.code}{gid}"{pos}/>')
            pen += adv + track
        extra = f" {attrs}" if attrs else ""
        return (
            f'<g transform="translate({_n(x)} {_n(y)}) scale({scale:.5f} -{scale:.5f})" fill="{fill}"{extra}>'
            + "".join(uses)
            + "</g>"
        )

    def _glyph(self, f: Face, gid: int) -> str:
        key = f"{f.code}{gid}"
        if key not in self._defs:
            self._defs[key] = f.outline(gid)
        return self._defs[key]

    def defs(self) -> str:
        return "".join(f'<path id="{key}" d="{d}"/>' for key, d in self._defs.items() if d)
