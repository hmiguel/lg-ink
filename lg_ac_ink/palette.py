from enum import Enum


class DisplayMode(Enum):
    MONOCHROME = "monochrome"
    COLOR = "color"


# Approximate Spectra 6 panel colors (muted, not pure RGB primaries).
BLACK = (0x00, 0x00, 0x00)
WHITE = (0xFF, 0xFF, 0xFF)
RED = (0xA0, 0x20, 0x20)
YELLOW = (0xF0, 0xE0, 0x50)
GREEN = (0x60, 0x80, 0x50)
BLUE = (0x50, 0x80, 0xB8)

CARD_ACCENT_COLORS = [RED, BLUE, GREEN, YELLOW]
