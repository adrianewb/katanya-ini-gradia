"""Applies Lexend Exa to heading text and Space Grotesk to everything else.

Import this module once, in main.py, BEFORE any page or component is imported.
It wraps theme.txt, so every txt() call in the app gets the new fonts.
"""
import flet as ft

import theme

HEADING_FONT = "Lexend Exa"
BODY_FONT = "Space Grotesk"

FONTS = {
    "Lexend Exa": "https://github.com/google/fonts/raw/main/ofl/lexendexa/LexendExa%5Bwght%5D.ttf",
    "Space Grotesk": "https://github.com/google/fonts/raw/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
}

_original_txt = theme.txt


def txt(*args, heading=False, **kwargs):
    """Same as theme.txt, but forces the new font family."""
    control = _original_txt(*args, heading=heading, **kwargs)
    control.font_family = HEADING_FONT if heading else BODY_FONT
    return control


theme.txt = txt  # every later `from theme import *` now receives this version


def setup(page: ft.Page):
    """Register the fonts and make Space Grotesk the default for the whole app."""
    page.fonts = FONTS
    page.theme = ft.Theme(font_family=BODY_FONT)