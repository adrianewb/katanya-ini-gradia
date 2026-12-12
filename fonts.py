"""Lexend Exa untuk teks heading (bekas "Gradia"), Space Grotesk untuk semua teks lain.

Cara pakai:
  1. `import fonts` di baris pertama main.py (sebelum import page/komponen).
  2. Panggil `fonts.setup(page)` di awal fungsi main.
  3. Panggil `fonts.apply_fonts(view)` pada setiap page/view sebelum ditambahkan ke page.
"""
import flet as ft

import theme

HEADING_FONT = "Lexend Exa"
BODY_FONT = "Space Grotesk"
OLD_HEADING_FONT = "Gradia"

# Path relatif terhadap assets_dir (lihat ft.app(..., assets_dir="assets") di main.py)
FONTS = {
    HEADING_FONT: "fonts/LexendExa.ttf",
    BODY_FONT: "fonts/SpaceGrotesk.ttf",
}

# ---------------------------------------------------------------------------
# Lapis 1: bungkus theme.txt supaya setiap txt() langsung memakai font baru
# ---------------------------------------------------------------------------
if not getattr(theme.txt, "_fonts_patched", False):
    _original_txt = theme.txt

    def txt(*args, heading=False, **kwargs):
        try:
            control = _original_txt(*args, heading=heading, **kwargs)
        except TypeError:  # theme.txt asli tidak punya parameter `heading`
            control = _original_txt(*args, **kwargs)
        control.font_family = HEADING_FONT if heading else BODY_FONT
        return control

    txt._fonts_patched = True
    theme.txt = txt


# ---------------------------------------------------------------------------
# Lapis 2: sisir pohon control dan perbaiki setiap ft.Text yang terlewat
# ---------------------------------------------------------------------------
_CHILD_ATTRS = (
    "content", "controls", "title", "subtitle", "leading", "trailing",
    "actions", "tabs", "tab_content", "label", "icon_content",
)


def apply_fonts(node):
    """Ganti font_family semua ft.Text di dalam `node` (control, list, atau None)."""
    if node is None:
        return node

    if isinstance(node, (list, tuple)):
        for child in node:
            apply_fonts(child)
        return node

    if not isinstance(node, ft.Control):
        return node

    if isinstance(node, ft.Text):
        if node.font_family == OLD_HEADING_FONT:
            node.font_family = HEADING_FONT
        elif node.font_family != HEADING_FONT:
            node.font_family = BODY_FONT

    for attr in _CHILD_ATTRS:
        child = getattr(node, attr, None)
        if child is not None:
            apply_fonts(child)

    return node


# ---------------------------------------------------------------------------
# Lapis 3: daftarkan font + jadikan Space Grotesk default seluruh app
# ---------------------------------------------------------------------------
def setup(page: ft.Page):
    page.fonts = FONTS
    if page.theme is None:
        page.theme = ft.Theme(font_family=BODY_FONT)
    else:  # jangan timpa warna/tema yang sudah kamu atur
        page.theme.font_family = BODY_FONT
    page.update()