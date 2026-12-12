"""Gradia entry point: window setup, header, page switching, bottom navigation."""
import flet as ft

import backend
import theme
from theme import *
from components.navbar import NavBar
from pages.calendar import CalendarPage
from pages.graph import GraphPage
from pages.home import HomePage
from pages.reminder import ReminderPage
from pages.timer import TimerPage
from fonts import FONTS 


def main(page: ft.Page):
    page.title = "Gradia"
    page.bgcolor = BG
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    body_font = theme.setup_fonts(page)
    page.theme = ft.Theme(color_scheme_seed=BLUE, font_family=body_font)
    page.fonts = FONTS

    # phone-sized window when running on desktop (ignored on Android)
    page.window.width = 390
    page.window.height = 800

    backend.init_app()

    pages = [HomePage(page), CalendarPage(page), GraphPage(page), TimerPage(page), ReminderPage(page)]

    # page transition: 300 ms fade between pages
    switcher = ft.AnimatedSwitcher(
        content=pages[0].view,
        transition=ft.AnimatedSwitcherTransition.FADE,
        duration=300, reverse_duration=300,
        switch_in_curve=ft.AnimationCurve.EASE_OUT,
        switch_out_curve=ft.AnimationCurve.EASE_IN,
        expand=True,
    )

    def go(index):
        if index == nav.index:
            return
        pages[index].load()          # always show fresh data
        switcher.content = pages[index].view
        nav.set_index(index)         # slides the blue indicator
        page.update()

    nav = NavBar(on_select=go)

    header = ft.Container(
        padding=ft.padding.only(left=20, right=20, top=10, bottom=6),
        content=ft.Row(
            [txt("Gradia", size=36, weight=BLACK_W, heading=True,
                 style=ft.TextStyle(letter_spacing=3))],
            spacing=18, vertical_alignment=ft.CrossAxisAlignment.CENTER),
    )

    page.add(ft.SafeArea(expand=True, content=ft.Column([header, switcher, nav.view], spacing=0, expand=True)))


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")