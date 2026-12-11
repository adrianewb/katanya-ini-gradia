"""One weekly-task row. In accordion mode it expands to show details."""
import math

import flet as ft

from theme import *
from components.widgets import animated_checkbox, chip, pressable


def _mini_button(label, color, on_tap):
    body = ft.Container(
        content=txt(label, size=13, weight=BOLD),
        bgcolor=color, border=outline(2), border_radius=10,
        padding=ft.padding.symmetric(horizontal=14, vertical=6),
    )
    return pressable(body, on_tap=on_tap, radius=10)


def task_row(task, accordion, on_toggle, on_edit, on_delete):
    """accordion=False: compact row (tap is handled by the folder).
    accordion=True: tapping the row expands it."""
    done = bool(task["is_done"])
    checkbox = animated_checkbox(done, lambda checked: on_toggle(task["id"], checked))

    title_kwargs = {}
    if done:
        title_kwargs["style"] = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)
    title = txt(task["title"], size=15, color=MUTED if done else INK, expand=True,
                max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, **title_kwargs)

    header_items = [checkbox, title]
    chevron = None
    if accordion:
        chevron = ft.Container(
            content=ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN_ROUNDED, size=24, color=INK),
            rotate=ft.Rotate(0, alignment=ft.alignment.center),
            animate_rotation=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
        )
        header_items.append(chevron)
    header = ft.Row(header_items, spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    details = ft.Container(
        visible=False,
        padding=ft.padding.only(left=38, top=8),
        content=ft.Column(
            [
                ft.Row([txt(f"Due {pretty_date(task['deadline'])}", size=13, color=MUTED),
                        chip(task["priority"].upper(), PRIORITY_COLORS.get(task["priority"], YELLOW))],
                       spacing=8),
                txt(task["description"] or "No description", size=13, weight=W600),
                ft.Row([_mini_button("Edit", YELLOW, lambda e: on_edit(task)),
                        _mini_button("Delete", RED, lambda e: on_delete(task["id"]))], spacing=8),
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
