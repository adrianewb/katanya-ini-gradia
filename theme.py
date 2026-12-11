"""Colors, fonts and small helpers shared by every file."""
import os
from datetime import date, datetime

import flet as ft

# Gradia palette (taken from the mockups)
BG = "#EAF1FF"
BLUE = "#3358FF"
YELLOW = "#FFD23F"
GREEN = "#3DDC97"
RED = "#FF6B6B"
INK = "#131B35"
BLACK = "#000000"
WHITE = "#FFFFFF"
GRAY = "#D9D9D9"
CREAM = "#FAF7F0"
MUTED = "#6B7390"

PRIORITY_COLORS = {"high": RED, "medium": YELLOW, "low": GREEN}

W600 = ft.FontWeight.W_600
W700 = ft.FontWeight.W_700
BOLD = ft.FontWeight.W_800
BLACK_W = ft.FontWeight.W_900

HEADING_FONT = None
BODY_FONT = None


def setup_fonts(page):
    """Use assets/fonts/heading.ttf and body.ttf if they exist. Falls back to the default font."""
    global HEADING_FONT, BODY_FONT
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts")
    fonts = {}
    if os.path.exists(os.path.join(base, "heading.ttf")):
        fonts["Heading"] = "fonts/heading.ttf"
        HEADING_FONT = "Heading"
    if os.path.exists(os.path.join(base, "body.ttf")):
        fonts["Body"] = "fonts/body.ttf"
        BODY_FONT = "Body"
    if fonts:
        page.fonts = fonts
    return BODY_FONT


def txt(value, size=14, weight=W600, color=INK, heading=False, **kwargs):
    """Text with the Gradia defaults."""
    return ft.Text(
        value,
        size=size,
        weight=weight,
        color=color,
        font_family=HEADING_FONT if heading else None,
        **kwargs,
    )


def outline(width=2.0):
    return ft.border.all(width, BLACK)


def hard_shadow(offset=3):
    """The solid offset shadow used on every card."""
    return ft.BoxShadow(
        spread_radius=0, blur_radius=0, color=BLACK, offset=ft.Offset(offset, offset)
    )


def to_date(value):
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def pretty_date(value):
    """'Thu, 10 Dec'"""
    d = to_date(value)
    return f"{d.strftime('%a')}, {d.day} {d.strftime('%b')}"


def pretty_time(value):
    """'17:00' -> '17.00'"""
    return value.replace(":", ".")
