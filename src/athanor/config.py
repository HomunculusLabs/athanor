import tomllib
import unicodedata
from dataclasses import dataclass, field
from typing import NamedTuple

from .bar import BAR_FONTS
from .paths import config_dir

DEFAULT_ROOM = "Dust hangs in the lamplight. A terminal hums on the desk."

# The character is written into the lock screen and the greeter, one line each.
CHARACTER_LEN = 64


class TerminalFont(NamedTuple):
    family: str
    px: int
    # foot puts bold on the regular face's baseline, so a taller bold face gets
    # its tops clipped.
    bold: str | None = None
    italic: str | None = None
    # A second face for what the first doesn't draw, as foot's "Family:pixelsize=N".
    fallback: str | None = None
    # Use the face's own box drawing and shades, where they fill the cell; foot draws
    # its own otherwise.
    own_boxes: bool = False


TERMINAL_FONTS = {
    "tandy": TerminalFont("Px437 Tandy2K", 16, bold="Px437 AT&T PC6300", italic="Ttyp0"),
    "terminus": TerminalFont("Terminus (TTF)", 16),
    "cozette": TerminalFont("CozetteVector", 13),
    "compaq": TerminalFont("Px437 CompaqThin 8x16", 16),
    "vga": TerminalFont("PxPlus IBM VGA 8x16", 16),
    # MEK Mono has no Nerd Font icons; JetBrains Mono fills them in.
    "mek": TerminalFont("MEK Mono", 22, fallback="JetBrainsMono Nerd Font:pixelsize=20"),
    # Sold by MEK.txt and not bundled. Sharp only at multiples of 12px, with no icons either.
    "dosage": TerminalFont(
        "Dosage Mono", 24, fallback="JetBrainsMono Nerd Font:pixelsize=22", own_boxes=True
    ),
}


@dataclass(frozen=True)
class Config:
    place: tuple[float, float] | None = None
    name: str = ""
    title: str = "the Wizard"
    race: str = ""
    room_name: str = "A Dim Chamber"
    room_description: str = DEFAULT_ROOM
    exits: dict[str, str] = field(default_factory=dict)
    pixel_scale: int = 0
    terminal_font: str = "tandy"
    bar_font: str = "vellum"
    tarot_on_login: bool = True
    stages: bool = False
    icons: bool = True
    app_icons: bool = True
    gtk: bool = True
    folders: dict[str, str] = field(default_factory=dict)
    folder_signs: list[str] = field(default_factory=list)
    words: dict[str, str] = field(default_factory=dict)
    boot_scheme: str = "umber"
    boot_autologin: bool = False


def _line(value: object) -> str:
    """One short line: no control characters or line breaks, at most CHARACTER_LEN."""
    text = "".join(c for c in str(value) if unicodedata.category(c) not in ("Cc", "Zl", "Zp"))
    return text.strip()[:CHARACTER_LEN]


def load() -> Config:
    path = config_dir() / "athanor.toml"
    try:
        raw = tomllib.loads(path.read_text())
    except FileNotFoundError:
        return Config()
    place = raw.get("place", {})
    room = raw.get("room", {})
    character = raw.get("character", {})
    lat, lon = place.get("latitude"), place.get("longitude")
    display = raw.get("display", {})
    font = str(display.get("terminal_font", Config.terminal_font)).lower()
    if font not in TERMINAL_FONTS:
        font = Config.terminal_font
    bar_font = str(display.get("bar_font", Config.bar_font)).lower()
    if bar_font not in BAR_FONTS:
        bar_font = Config.bar_font
    return Config(
        place=(float(lat), float(lon)) if lat is not None and lon is not None else None,
        name=_line(character.get("name", "")),
        title=_line(character.get("title", Config.title)),
        race=_line(character.get("race", "")),
        room_name=room.get("name", Config.room_name),
        room_description=room.get("description", DEFAULT_ROOM),
        exits=dict(room.get("exits", {})),
        pixel_scale=int(display.get("pixel_scale", 0)),
        terminal_font=font,
        bar_font=bar_font,
        tarot_on_login=bool(raw.get("tarot", {}).get("on_login", True)),
        stages=bool(raw.get("transmute", {}).get("stages", False)),
        icons=bool(display.get("icons", True)),
        app_icons=bool(display.get("app_icons", True)),
        gtk=bool(display.get("gtk", True)),
        folders={str(k): str(v) for k, v in raw.get("folders", {}).items()},
        folder_signs=[str(p) for p in raw.get("folder_signs", {}).get("inside", [])],
        words={str(k): str(v) for k, v in raw.get("folder_signs", {}).get("words", {}).items()},
        boot_scheme=str(raw.get("boot", {}).get("scheme", Config.boot_scheme)),
        boot_autologin=bool(raw.get("boot", {}).get("autologin", False)),
    )
