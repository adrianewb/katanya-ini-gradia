"""Bottom navigation bar with a blue indicator that slides to the tapped icon."""
import flet as ft

from theme import *
from components.widgets import pressable

ITEMS = [
    ("Home", ft.Icons.HOME_OUTLINED),
    ("Calendar", ft.Icons.CALENDAR_MONTH_OUTLINED),
    ("Graph", ft.Icons.BAR_CHART_ROUNDED),
    ("Timer", ft.Icons.ALARM),
    ("Deadlines", ft.Icons.NOTIFICATIONS_NONE_ROUNDED),
]


class NavBar:
    def __init__(self, on_select):
        self.index = 0
        self.icons = []

        # The indicator lives in a slot that is exactly 1/5 of the bar wide.
        # Offset(i, 0) moves it by i of its own widths, so it lands on icon i.
        self.indicator_slot = ft.Container(
            expand=1,
            alignment=ft.alignment.center,
            offset=ft.Offset(0, 0),
            animate_offset=ft.Animation(300, ft.AnimationCurve.EASE_IN_OUT),
            content=ft.Container(width=54, height=54, bgcolor=BLUE, border=outline(2), border_radius=16),
        )
        indicator_row = ft.Row([self.indicator_slot, ft.Container(expand=4)], spacing=0)

        slots = []
        for i, (label, icon) in enumerate(ITEMS):
            ic = ft.Icon(icon, size=28, color=WHITE if i == 0 else INK)
            self.icons.append(ic)
            tap_area = ft.Container(width=54, height=54, alignment=ft.alignment.center, content=ic)
            slots.append(ft.Container(
                expand=1, alignment=ft.alignment.center,
                content=pressable(tap_area, on_tap=lambda e, n=i: on_select(n), radius=16),
                tooltip=label,
            ))
        icon_row = ft.Row(slots, spacing=0)

        self.view = ft.Container(
            height=72,
            bgcolor=WHITE,
            border=outline(3),
            border_radius=36,
            shadow=ft.BoxShadow(spread_radius=0, blur_radius=10, color=ft.Colors.with_opacity(0.25, BLACK),
                                offset=ft.Offset(0, 4)),
            alignment=ft.alignment.center,
            margin=ft.margin.only(left=16, right=16, bottom=12, top=6),
            content=ft.Stack([indicator_row, icon_row]),
        )

    def set_index(self, index):
        self.index = index
        self.indicator_slot.offset = ft.Offset(index, 0)
        for i, ic in enumerate(self.icons):
            ic.color = WHITE if i == index else INK
