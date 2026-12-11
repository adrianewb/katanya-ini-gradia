"""Small reusable pieces: pressable wrapper, animated checkbox, chips, empty state."""
import threading
import time

import flet as ft

from theme import *


def pressable(content, on_tap=None, radius=12, scale=0.95):
    """Wrap any control so it shrinks to 95% while pressed (150 ms)."""
    box = ft.Container(
        content=content,
        scale=1,
        animate_scale=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
        border_radius=radius,
    )

    def reset(e=None):
        try:
            box.scale = 1
            box.update()
        except Exception:
            pass  # control was already removed from the page

    def press(e):
        try:
            box.scale = scale
            box.update()
        except Exception:
            pass
        # safety net: if the finger slides away and no tap fires, still go back to normal
        threading.Timer(0.6, reset).start()

    def tap(e):
        threading.Timer(0.12, reset).start()  # keep the pressed look visible for a moment
        if on_tap:
            on_tap(e)

    return ft.GestureDetector(content=box, on_tap_down=press, on_tap=tap)


def animated_checkbox(checked, on_toggle):
    """Square checkbox with a bouncing tick. on_toggle(new_value) runs after the animation."""
    state = {"checked": checked}
    tick = ft.Container(
        content=ft.Icon(ft.Icons.CHECK_ROUNDED, size=20, color=INK),
        scale=1 if checked else 0,
        animate_scale=ft.Animation(220, ft.AnimationCurve.BOUNCE_OUT),
    )
    box = ft.Container(
        width=28,
        height=28,
        bgcolor=GREEN if checked else WHITE,
        border=outline(2),
        border_radius=7,
        alignment=ft.alignment.center,
        content=tick,
        animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
    )

    def toggle(e):
        state["checked"] = not state["checked"]
        tick.scale = 1 if state["checked"] else 0
        box.bgcolor = GREEN if state["checked"] else WHITE
        box.update()
        time.sleep(0.3)  # let the tick animation finish before the list refreshes
        on_toggle(state["checked"])

    return pressable(box, on_tap=toggle, radius=7)


def big_button(label, color, on_tap, icon=None, height=52):
    """Full-width yellow style button used for 'Add schedule', Save, etc."""
    row_items = []
    if icon:
        row_items.append(ft.Icon(icon, size=20, color=INK))
    row_items.append(txt(label, size=16, weight=BOLD, heading=True))
    body = ft.Container(
        height=height,
        bgcolor=color,
        border=outline(2),
        border_radius=14,
        shadow=hard_shadow(3),
        alignment=ft.alignment.center,
        content=ft.Row(row_items, alignment=ft.MainAxisAlignment.CENTER, spacing=10),
    )
    return pressable(body, on_tap=on_tap, radius=14)


def chip(text, color, text_color=INK):
    return ft.Container(
        content=txt(text, size=11, weight=BOLD, color=text_color),
        bgcolor=color,
        border=outline(1.5),
        border_radius=10,
        padding=ft.padding.symmetric(horizontal=8, vertical=2),
    )


def empty_state(message, icon=ft.Icons.CALENDAR_MONTH_OUTLINED, compact=False):
    circle = ft.Container(
        width=44 if compact else 64,
        height=44 if compact else 64,
        bgcolor=YELLOW,
        border=outline(2),
        border_radius=40,
        alignment=ft.alignment.center,
        content=ft.Icon(icon, size=22 if compact else 30, color=INK),
    )
    return ft.Container(
        content=ft.Column(
            [circle, txt(message, size=14 if compact else 18, weight=BOLD, heading=True,
                         text_align=ft.TextAlign.CENTER)],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        border=ft.border.all(2, ft.Colors.with_opacity(0.5, INK)),
        border_radius=22,
        padding=ft.padding.symmetric(vertical=16 if compact else 36, horizontal=16),
        alignment=ft.alignment.center,
        bgcolor=ft.Colors.with_opacity(0.55, WHITE),
    )


def show_snack(page, message, error=False):
    page.open(
        ft.SnackBar(
            content=txt(message, size=14, weight=W700, color=WHITE),
            bgcolor=RED if error else INK,
            duration=2200,
        )
    )
