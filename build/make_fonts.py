"""Cut the static, subsetted fonts in fonts/ from the upstream releases.

Run once when the typefaces change:

    python build/make_fonts.py <Inter[opsz,wght].ttf> <JetBrainsMono-Regular.ttf> <JetBrainsMono-Medium.ttf>

Inter comes from github.com/google/fonts (ofl/inter), JetBrains Mono from
github.com/JetBrains/JetBrainsMono. Both are under the SIL Open Font License.
"""
import sys
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "fonts"
TEXT = "".join(chr(c) for c in range(0x20, 0x7F)) + "·’‘“”…×→←↑↓±≤≥°µ£€"

INTER = {
    "Inter-Display-SemiBold.ttf": {"opsz": 32, "wght": 600},
    "Inter-Text-Regular.ttf": {"opsz": 18, "wght": 400},
    "Inter-Text-Medium.ttf": {"opsz": 18, "wght": 500},
    "Inter-Text-SemiBold.ttf": {"opsz": 18, "wght": 600},
}


def subset(font: TTFont, path: Path) -> None:
    options = Options()
    options.layout_features = ["*"]
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    options.notdef_outline = True
    options.hinting = False
    subsetter = Subsetter(options)
    subsetter.populate(text=TEXT)
    subsetter.subset(font)
    font.save(path)


def main(inter: str, mono_regular: str, mono_medium: str) -> None:
    OUT.mkdir(exist_ok=True)
    for name, axes in INTER.items():
        subset(instantiateVariableFont(TTFont(inter), axes), OUT / name)
    subset(TTFont(mono_regular), OUT / "JetBrainsMono-Regular.ttf")
    subset(TTFont(mono_medium), OUT / "JetBrainsMono-Medium.ttf")


if __name__ == "__main__":
    main(*sys.argv[1:4])
