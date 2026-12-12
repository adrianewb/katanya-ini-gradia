"""Calendar: month grid, schedules of the selected day, add / edit / delete."""
import calendar as pycal
from datetime import date

import flet as ft

import fonts  # Lexend Exa (headings) + Space Grotesk (everything else); keep above theme import
import backend
from theme import *
import components.forms
from components.schedule_card import schedule_card
from components.widgets import big_button, empty_state, pressable

BAR_COLORS = [BLUE, YELLOW]

SIDE_PADDING = 20
SHADOW_GUTTER = 5  # extra room on the right so the hard shadow is not clipped
BOTTOM_SPACE = 110  # room so the last item can scroll above the floating navbar
SECTION_SPACING = 14
ARROW_SIZE = 40
CELL_HEIGHT = 44   # empty cells and day cells share one height so rows stay even
DAY_SIZE = 40
DAY_NAMES = ("M", "T", "W", "T", "F", "S", "S")


class CalendarPage:
    def __init__(self, page):
        self.page = page
        today = date.today()
        self.year = today.year
        self.month = today.month
        self.selected = today
        self.marked = set()

        self.month_label = txt("", size=24, weight=BOLD, heading=True, expand=True)
        self.grid_switcher = ft.AnimatedSwitcher(
            content=ft.Container(), transition=ft.AnimatedSwitcherTransition.FADE,
            duration=200, reverse_duration=200)
        self.day_label = txt("", size=16, weight=BOLD, heading=True)
        self.count_text = txt("", size=12, weight=W700)
        self.list_column = ft.Column(spacing=12)

        grid_card = ft.Container(
            bgcolor=WHITE, border=outline(2), border_radius=22, padding=12, shadow=hard_shadow(3),
            content=self.grid_switcher)
        count_pill = ft.Container(
            content=self.count_text, bgcolor=WHITE, border=outline(1.5), border_radius=12,
            padding=ft.padding.symmetric(horizontal=12, vertical=4))

        month_row = ft.Row(
            [self.month_label,
             self._arrow(ft.Icons.CHEVRON_LEFT_ROUNDED, -1),
             self._arrow(ft.Icons.CHEVRON_RIGHT_ROUNDED, 1)],
            spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        day_row = ft.Row([self.day_label, count_pill],
                         alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                         vertical_alignment=ft.CrossAxisAlignment.CENTER)

        # The shadow gutter and the bottom space live INSIDE the scrolling column:
        # the scroll area clips anything outside it, so padding placed outside would
        # cut the hard shadows on the right and hide the last button behind the navbar.
        content = ft.Container(
            padding=ft.padding.only(right=SHADOW_GUTTER, bottom=BOTTOM_SPACE),
            content=ft.Column(
                [txt("Calendar", size=34, weight=BLACK_W, heading=True),
                 month_row,
                 grid_card,
                 day_row,
                 self.list_column,
                 big_button("Add schedule", YELLOW, lambda e: self.add_schedule(), icon=ft.Icons.ADD)],
                spacing=SECTION_SPACING,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )

        self.view = ft.Container(
            expand=True,
            # equal visible margins: the right side loses SHADOW_GUTTER here because
            # the inner container adds it back for the shadow
            padding=ft.padding.only(left=SIDE_PADDING, right=SIDE_PADDING - SHADOW_GUTTER, top=4),
            content=ft.Column([content], scroll=ft.ScrollMode.AUTO, expand=True),
        )
        self.load()

    # ------------------------------------------------------------ build
    def _arrow(self, icon, step):
        return pressable(
            ft.Container(
                width=ARROW_SIZE, height=ARROW_SIZE, bgcolor=WHITE, border=outline(2),
                border_radius=12, alignment=ft.alignment.center,
                content=ft.Icon(icon, size=22, color=INK)),
            on_tap=lambda e: self.change_month(step), radius=12)

    # ------------------------------------------------------------ data
    def load(self):
        self.month_label.value = f"{pycal.month_name[self.month]} {self.year}"
        self.marked = backend.get_dates_with_schedules(self.year, self.month)
        self.grid_switcher.content = self._build_grid()

        d = self.selected
        self.day_label.value = pretty_date(d)
        rows = backend.get_schedules_by_date(d.strftime("%Y-%m-%d"))
        if rows:
            self.count_text.value = f"{len(rows)} schedule{'s' if len(rows) > 1 else ''}"
            self.list_column.controls = [
                schedule_card(s, BAR_COLORS[i % 2], self.edit_schedule, self.toggle_schedule)
                for i, s in enumerate(rows)]
        else:
            self.count_text.value = "No schedules"
            self.list_column.controls = [empty_state("Nothing planned for this day.", compact=True)]

    def refresh(self):
        self.load()
        self.page.update()

    def _build_grid(self):
        today = date.today()
        header = ft.Row(
            [ft.Container(expand=1, alignment=ft.alignment.center,
                          content=txt(name, size=12, weight=BOLD, color=MUTED))
             for name in DAY_NAMES],
            spacing=0)
        rows = [header]
        for week in pycal.monthcalendar(self.year, self.month):
            cells = [
                ft.Container(expand=1, height=CELL_HEIGHT) if day == 0
                else self._day_cell(date(self.year, self.month, day), today)
                for day in week
            ]
            rows.append(ft.Row(cells, spacing=0))
        return ft.Container(content=ft.Column(rows, spacing=4))

    def _day_cell(self, d, today):
        is_selected = d == self.selected
        has_items = d.strftime("%Y-%m-%d") in self.marked
        dot = ft.Container(
            width=6, height=6, border_radius=3,
            bgcolor=(YELLOW if is_selected else BLUE) if has_items else ft.Colors.TRANSPARENT)
        inner = ft.Container(
            width=DAY_SIZE, height=CELL_HEIGHT, border_radius=12, alignment=ft.alignment.center,
            bgcolor=BLUE if is_selected else None,
            border=outline(2) if (is_selected or d == today) else None,
            content=ft.Column(
                [txt(str(d.day), size=15, weight=BOLD, color=WHITE if is_selected else INK), dot],
                spacing=1, alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        return ft.Container(
            expand=1, alignment=ft.alignment.center,
            content=pressable(inner, on_tap=lambda e, day=d: self.select_day(day), radius=12))

    # ----------------------------------------------------------- actions
    def select_day(self, d):
        self.selected = d
        self.refresh()

    def change_month(self, step):
        month = self.month + step
        year = self.year
        if month < 1:
            month, year = 12, year - 1
        elif month > 12:
            month, year = 1, year + 1
        self.month, self.year = month, year
        today = date.today()
        self.selected = today if (today.year, today.month) == (year, month) else date(year, month, 1)
        self.refresh()

    def add_schedule(self):
        components.forms.open_schedule_form(
            self.page, None, default_date=self.selected.strftime("%Y-%m-%d"),
            on_saved=self.refresh)

    def edit_schedule(self, schedule):
        components.forms.open_schedule_form(self.page, schedule, on_saved=self.refresh)

    def toggle_schedule(self, schedule_id, done):
        backend.set_schedule_done(schedule_id, done)
        self.refresh()