"""Reminder: unfinished tasks, closest deadline first."""
import flet as ft

import fonts  # Lexend Exa (headings) + Space Grotesk (everything else); keep above theme import
import backend
from theme import *
from components.modal import show_modal
from components.widgets import chip, empty_state, pressable, show_snack

SIDE_PADDING = 20
SHADOW_OFFSET = 3             # size of the hard shadow on an urgent card
SHADOW_GUTTER = SHADOW_OFFSET # room on the right INSIDE the scrolling list, so the shadow is not clipped
BOTTOM_SPACE = 20             # same space at the bottom as on the left and right sides
CARD_HEIGHT = 82
CARD_RADIUS = 22
BORDER_WIDTH = 2
INNER_RADIUS = CARD_RADIUS - BORDER_WIDTH   # radius of what sits inside the outline (the colour bar)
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
        self.list_column = ft.Column(spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        self.view = ft.Container(
            expand=True,
            # equal margins on both sides; the shadow room is added inside the list below
            padding=ft.padding.only(left=SIDE_PADDING, right=SIDE_PADDING, top=4),
            content=ft.Column(
                [txt("Deadlines", size=26, weight=BOLD, heading=True),
                 txt("Closest one first.", size=14, weight=W700),
                 ft.Container(height=2),
                 ft.Container(content=self.list_column,
                              padding=ft.padding.only(right=SHADOW_GUTTER)),
                 ft.Container(height=BOTTOM_SPACE)],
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
            border=ft.border.only(right=ft.BorderSide(BORDER_WIDTH, BLACK)),
            # round the bar's outer corners to fit inside the card outline
            border_radius=ft.border_radius.only(top_left=INNER_RADIUS, bottom_left=INNER_RADIUS))
        body = ft.Column(
            [ft.Row([txt(task["title"], size=16, weight=BOLD, heading=True, expand=True, max_lines=1,
                         overflow=ft.TextOverflow.ELLIPSIS),
                     priority_chip],
                    spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
             txt(f"{pretty_date(task['deadline'])} - {_days_text(days)}", size=13,
                 weight=BOLD if urgent else W600, color=RED if urgent and days < 0 else INK)],
            spacing=4, alignment=ft.MainAxisAlignment.CENTER)
        card = ft.Container(
            height=CARD_HEIGHT, bgcolor=WHITE, border=outline(BORDER_WIDTH), border_radius=CARD_RADIUS,
            shadow=hard_shadow(SHADOW_OFFSET) if urgent else None,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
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
                             size=13, expand=True)],   # expand: long text wraps instead of being cut off
                        spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                 txt(task["description"] or "No description", size=14),
                 # the 2 px gutter keeps the right button's shadow inside the modal
                 ft.Container(
                     padding=ft.padding.only(right=2, bottom=2),
                     content=ft.Row([button("Close", WHITE, lambda e: close()),
                                     button("Mark done", GREEN, mark_done)],
                                    spacing=10))],
                spacing=12, tight=True)

        show_modal(self.page, build)