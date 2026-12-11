"""Reminder: unfinished tasks, closest deadline first."""
import flet as ft

import fonts  # Lexend Exa (headings) + Space Grotesk (everything else); keep above theme import
import backend
from theme import *
from components.modal import show_modal
from components.widgets import chip, empty_state, pressable, show_snack

SIDE_PADDING = 20
SHADOW_GUTTER = 5   # extra room on the right so the hard shadow is not clipped
CARD_HEIGHT = 82
CARD_RADIUS = 22
BAR_WIDTH = 14
TEXT_PADDING = 14   # same space on the left and right of the card text


def _days_text(days):
    if days < 0:
        return f"overdue by {-days} day{'s' if days != -1 else ''}"
    if days == 0:
        return "due today"
    return f"{days} day{'s' if days != 1 else ''} left"


def _urgency_color(days):
    if days <= 2:
        return RED
    if days <= 5:
        return YELLOW
    return BLUE


class ReminderPage:
    def __init__(self, page):
        self.page = page
        self.list_column = ft.Column(spacing=12)
        self.view = ft.Container(
            expand=True,
            # same visible margin on both sides: the right side also holds the shadow
            padding=ft.padding.only(left=SIDE_PADDING, right=SIDE_PADDING + SHADOW_GUTTER, top=4),
            content=ft.Column(
                [txt("Deadlines", size=26, weight=BOLD, heading=True),
                 txt("Closest one first.", size=14, weight=W700),
                 ft.Container(height=2),
                 self.list_column,
                 ft.Container(height=8)],
                spacing=4,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )
        self.load()

    def refresh(self):
        self.load()
        self.page.update()

    def load(self):
        tasks = backend.get_upcoming_tasks()
        if not tasks:
            self.list_column.controls = [empty_state("Nothing due. Nice.")]
        else:
            self.list_column.controls = [self._card(t) for t in tasks]

    def _card(self, task):
        days = task["days_left"]
        urgent = days <= 2
        priority_chip = chip(task["priority"].upper(), PRIORITY_COLORS.get(task["priority"], YELLOW))

        bar = ft.Container(
            width=BAR_WIDTH, bgcolor=_urgency_color(days),
            border=ft.border.only(right=ft.BorderSide(2, BLACK)))
        body = ft.Column(
            [ft.Row([txt(task["title"], size=16, weight=BOLD, heading=True, expand=True, max_lines=1,
                         overflow=ft.TextOverflow.ELLIPSIS),
                     priority_chip],
                    spacing=8),
             txt(f"{pretty_date(task['deadline'])} - {_days_text(days)}", size=13,
                 weight=BOLD if urgent else W600, color=RED if urgent and days < 0 else INK)],
            spacing=4, alignment=ft.MainAxisAlignment.CENTER)
        card = ft.Container(
            height=CARD_HEIGHT, bgcolor=WHITE, border=outline(2), border_radius=CARD_RADIUS,
            shadow=hard_shadow(3) if urgent else None,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Row(
                [bar,
                 ft.Container(content=body, expand=True,
                              padding=ft.padding.symmetric(horizontal=TEXT_PADDING))],
                spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        return pressable(card, on_tap=lambda e, t=task: self.show_detail(t), radius=CARD_RADIUS)

    def show_detail(self, task):
        def build(close):
            def mark_done(e):
                backend.set_task_done(task["id"], True)
                close()
                show_snack(self.page, "Task marked as done")
                self.refresh()

            def button(label, color, handler):
                body = ft.Container(
                    height=46, bgcolor=color, border=outline(2), border_radius=12,
                    shadow=hard_shadow(2), alignment=ft.alignment.center,
                    content=txt(label, size=15, weight=BOLD))
                return ft.Container(content=pressable(body, on_tap=handler, radius=12), expand=True)

            return ft.Column(
                [txt(task["title"], size=20, weight=BOLD, heading=True),
                 ft.Row([chip(task["priority"].upper(), PRIORITY_COLORS.get(task["priority"], YELLOW)),
                         txt(f"{pretty_date(task['deadline'])} - {_days_text(task['days_left'])}",
                             size=13)],
                        spacing=10),
                 txt(task["description"] or "No description", size=14),
                 ft.Row([button("Close", WHITE, lambda e: close()),
                         button("Mark done", GREEN, mark_done)],
                        spacing=10)],
                spacing=12, tight=True)

        show_modal(self.page, build)