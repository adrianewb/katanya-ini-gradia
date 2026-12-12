"""Space Grotesk untuk seluruh teks, Lexend Exa hanya untuk kata "Gradia".

Import modul ini sekali di main.py, SEBELUM page atau komponen apa pun di-import.
Modul ini membungkus theme.txt, sehingga setiap pemanggilan txt() di aplikasi
otomatis memakai font yang baru.
"""
import re

import flet as ft

import theme

BRAND_WORD = "Gradia"
BRAND_FONT = "Lexend Exa"
BODY_FONT = "Space Grotesk"

FONTS = {
    "Lexend Exa": "https://github.com/google/fonts/raw/main/ofl/lexendexa/LexendExa%5Bwght%5D.ttf",
    "Space Grotesk": "https://github.com/google/fonts/raw/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
}

_BRAND_PATTERN = re.compile(rf"({re.escape(BRAND_WORD)})", re.IGNORECASE)

_original_txt = theme.txt


def _apply_brand_font(control):
    """Semua teks Space Grotesk; kata 'Gradia' saja yang Lexend Exa."""
    control.font_family = BODY_FONT

    value = getattr(control, "value", None)
    if not isinstance(value, str) or not _BRAND_PATTERN.search(value):
        return control

    # Teks hanya berisi "Gradia" -> seluruh control memakai Lexend Exa
    if value.strip().lower() == BRAND_WORD.lower():
        control.font_family = BRAND_FONT
        return control

    # Teks campuran (mis. "Selamat datang di Gradia") -> hanya kata Gradia yang berbeda font
    spans = []
    for part in _BRAND_PATTERN.split(value):
        if not part:
            continue
        is_brand = part.lower() == BRAND_WORD.lower()
        spans.append(
            ft.TextSpan(
                part,
                style=ft.TextStyle(font_family=BRAND_FONT if is_brand else BODY_FONT),
            )
        )
    control.value = None
    control.spans = spans
    return control


def txt(*args, heading=False, **kwargs):
    """Sama seperti theme.txt, tetapi memakai font yang baru."""
    control = _original_txt(*args, heading=heading, **kwargs)
    return _apply_brand_font(control)


theme.txt = txt  # setiap `from theme import *` setelah ini menerima versi ini

_original_text_init = ft.Text.__init__


def _patched_text_init(self, *args, **kwargs):
    _original_text_init(self, *args, **kwargs)
    _apply_brand_font(self)


ft.Text.__init__ = _patched_text_init


def brand(size=24, color=None, weight=None, **kwargs):
    """Opsional: teks 'Gradia' siap pakai (logo/judul) dengan Lexend Exa."""
    return ft.Text(
        BRAND_WORD,
        size=size,
        color=color,
        weight=weight,
        font_family=BRAND_FONT,
        **kwargs,
    )


def setup(page: ft.Page):
    """Daftarkan font dan jadikan Space Grotesk font default seluruh aplikasi."""
    page.fonts = FONTS
    page.theme = ft.Theme(font_family=BODY_FONT)