"""The faces the bar can be set in, and the widths its boxes keep for each."""

import re
from typing import NamedTuple


class BarFont(NamedTuple):
    # A CSS family list; later faces draw what the first doesn't.
    families: str
    # Each box's width, a little over the widest its text can get at 36px, so a
    # ticking number never nudges its neighbours or resizes the bar.
    rogue: int
    brightness: int
    sound: int
    bluetooth: int
    well: int
    sky: int
    # A face with even figures, for one whose own figures differ in width.
    figures: str | None = None
    # The wells' full and spent cells.
    cells: str = "▰▱"

    def sides(self) -> tuple[int, int]:
        """The rogue and sky boxes' widths that make both islands equally wide.

        Equal islands put the wells and the bar as a whole both mid-screen. The
        left island has four boxes to the right island's one; 98 is the padding
        and borders it has over it.
        """
        over = self.rogue + self.brightness + self.sound + self.bluetooth + 98 - self.sky
        return self.rogue + max(0, -over), self.sky + max(0, over)

    def span(self) -> tuple[str, str]:
        return (f"<span face='{self.figures}'>", "</span>") if self.figures else ("", "")


BAR_FONTS = {
    # Lining, tabular figures keep the counters from jumping about.
    "vellum": BarFont('"Vellum", "PxPlus IBM VGA 8x16", monospace', 660, 110, 100, 70, 260, 860),
    # Sold by MEK.txt and not bundled. Vellum draws the note.
    "dosage": BarFont(
        '"Dosage Humanist", "Vellum", "PxPlus IBM VGA 8x16", monospace',
        *(880, 136, 124, 84, 210, 1100),
        figures="Dosage Mono",
        cells="▮▯",
    ),
}

_PIECES = re.compile(r"<[^>]*>|&[^;\s]*;|\d+")


def figures(markup: str, font: BarFont) -> str:
    """Pango markup with its numbers in the font's even figures."""
    if not font.figures:
        return markup
    before, after = font.span()
    return _PIECES.sub(
        lambda m: f"{before}{m[0]}{after}" if m[0][0].isdecimal() else m[0],
        markup,
    )


def cells(markup: str, font: BarFont) -> str:
    """A well's markup with its cells in the shape the font draws."""
    return markup.translate(str.maketrans("▰▱", font.cells))
