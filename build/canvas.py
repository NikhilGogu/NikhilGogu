"""The frame every figure shares: palette, canvas, timing."""
from __future__ import annotations

from dataclasses import dataclass

from typeset import Typesetter

WIDTH = 1280
PAD = 64


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    panel: str
    line: str
    ink: str
    ink2: str
    mute: str
    faint: str
    accent: str
    accent_ink: str
    alert: str
    good: str


DARK = Theme(
    name="dark",
    bg="#0b0b0b",
    panel="#161616",
    line="#262626",
    ink="#f4f4f4",
    ink2="#e2e2e2",
    mute="#a3a3a3",
    faint="#6e6e6e",
    accent="#ff9a1f",
    accent_ink="#ff9a1f",
    alert="#ff5d47",
    good="#7ddf9c",
)

LIGHT = Theme(
    name="light",
    bg="#ffffff",
    panel="#f5f5f4",
    line="#e3e3e0",
    ink="#0b0b0b",
    ink2="#262626",
    mute="#636363",
    faint="#9a9a9a",
    accent="#ff9a1f",
    accent_ink="#b85a00",
    alert="#d93a22",
    good="#1c8a47",
)

THEMES = {"dark": DARK, "light": LIGHT}


def n(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def mix(a: str, b: str, t: float) -> str:
    """Blend two #rrggbb colours; t = 0 gives a, t = 1 gives b."""
    t = max(0.0, min(1.0, t))
    pa = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# Every animation takes its delay from --d on the element and --t on the root.
# Setting --t to a time and pausing all animations renders that exact frame,
# which is how the figures are checked before they are published. The rule
# goes last in the sheet so the animation shorthands above it cannot reset it.
BASE_CSS = """
.a{animation-delay:calc(var(--d,0s) - var(--t,0s));animation-fill-mode:both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Canvas:
    def __init__(self, theme: Theme, height: int, label: str, width: int = WIDTH) -> None:
        self.theme = theme
        self.w = width
        self.h = height
        self.label = label
        self.ts = Typesetter()
        self.css: list[str] = []
        self.defs: list[str] = []
        self.body: list[str] = []

    def add(self, *parts: str) -> None:
        self.body.extend(parts)

    def style(self, css: str) -> None:
        self.css.append(css)

    def define(self, markup: str) -> None:
        self.defs.append(markup)

    def text(self, *args, **kwargs) -> str:
        return self.ts.text(*args, **kwargs)

    def render(self) -> str:
        t = self.theme
        label = self.label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        frame = (
            f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="20" '
            f'fill="{t.bg}" stroke="{t.line}"/>'
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{label}" style="--t:0s">'
            f"<title>{label}</title>"
            f"<style>{''.join(self.css)}{BASE_CSS}</style>"
            f'<defs><clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="20"/></clipPath>'
            f"{''.join(self.defs)}{self.ts.defs()}</defs>"
            f'{frame}<g clip-path="url(#frame)">{"".join(self.body)}</g></svg>'
        )
