"""Schedule rows (Home folder, accordion) and schedule cards (Calendar page)."""
import math

import flet as ft

from theme import *
from components.widgets import animated_checkbox, pressable
from components.task_card import _mini_button


def schedule_row(s, accordion, on_toggle, on_edit, on_delete):
    """Row for the 'Daily Learning Schedule' folder on Home."""
    done = bool(s["is_done"])
    checkbox = animated_checkbox(done, lambda checked: on_toggle(s["id"], checked))

    time_chip = ft.Container(
        content=txt(pretty_time(s["start_time"]), size=13, weight=BOLD),
        bgcolor=CREAM, border=outline(1.5), border_radius=8,
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
    )
    title_kwargs = {}
    if done:
        title_kwargs["style"] = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)
    title = txt(s["title"], size=15, color=MUTED if done else INK, expand=True,
                max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, **title_kwargs)

    items = [checkbox, time_chip, title]
    chevron = None
    if accordion:
        chevron = ft.Container(
            content=ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN_ROUNDED, size=24, color=INK),
            rotate=ft.Rotate(0, alignment=ft.alignment.center),
            animate_rotation=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
        )
        items.append(chevron)
    header = ft.Row(items, spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    details = ft.Container(
        visible=False,
        padding=ft.padding.only(left=38, top=8),
        content=ft.Column(
            [
                txt(f"{pretty_date(s['date'])}  {pretty_time(s['start_time'])}-{pretty_time(s['end_time'])}",
                    size=13, color=MUTED),
                txt(s["description"] or "No description", size=13),
                ft.Row([_mini_button("Edit", YELLOW, lambda e: on_edit(s)),
                        _mini_button("Delete", RED, lambda e: on_delete(s["id"]))], spacing=8),
            ],
            spacing=8,
        ),
    )

    def toggle_details(e):
        details.visible = not details.visible
        chevron.rotate = ft.Rotate(math.pi if details.visible else 0, alignment=ft.alignment.center)
        card.update()

    head = pressable(header, on_tap=toggle_details, radius=8, scale=0.98) if accordion else header
    card = ft.Container(
        content=ft.Column([head, details], spacing=0, tight=True),
        bgcolor=WHITE,
        border_radius=10,
        padding=ft.padding.symmetric(horizontal=10, vertical=9),
        animate_size=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
    )
    return card


def schedule_card(s, color, on_tap, on_toggle):
    """Card for the Calendar page: colored bar, title, time range, checkbox."""
    done = bool(s["is_done"])
    bar = ft.Container(width=14, bgcolor=color, border=ft.border.only(right=ft.BorderSide(2, BLACK)))
    title_kwargs = {}
    if done:
        title_kwargs["style"] = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)
    body = ft.Column(
        [txt(s["title"], size=17, weight=BOLD, heading=True, color=MUTED if done else INK,
             max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, **title_kwargs),
         txt(f"{pretty_time(s['start_time'])}-{pretty_time(s['end_time'])}", size=13, weight=W700)],
        spacing=2, alignment=ft.MainAxisAlignment.CENTER, expand=True,
    )
    checkbox = animated_checkbox(done, lambda checked: on_toggle(s["id"], checked))
    card = ft.Container(
        height=76,
        bgcolor=WHITE,
        border=outline(2),
        border_radius=20,
        shadow=hard_shadow(3),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=ft.Row(
            [bar, ft.Container(content=body, expand=True, padding=ft.padding.only(left=12)),
             ft.Container(content=checkbox, padding=ft.padding.only(right=14))],
            spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH),
    )
    return pressable(card, on_tap=lambda e: on_tap(s), radius=20)
