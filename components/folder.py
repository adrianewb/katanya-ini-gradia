"""Folder block used on Home ('Weekly Task' and 'Daily Learning Schedule').

Compact mode: short block with its own vertical scroll.
Expanded mode: the body grows (350 ms) to fill the screen and shows the + button."""
import flet as ft

from theme import *
from components.widgets import empty_state, pressable

TAB_H = 12
HEADER_H = 52
COLLAPSED_BODY = 160
FOLDER_BLOCK_H = TAB_H + HEADER_H + COLLAPSED_BODY + 18   # block height incl. gap


class Folder:
    def __init__(self, title, empty_message, on_open, on_add, on_close):
        self.expanded = False
        self.empty_message = empty_message
        self._on_open = on_open
        self._on_add = on_add

        self.back_btn = ft.Container(
            visible=False,
            content=pressable(ft.Icon(ft.Icons.ARROW_BACK_ROUNDED, size=22, color=INK),
                              on_tap=lambda e: on_close(), radius=8),
        )
        pencil = pressable(ft.Icon(ft.Icons.EDIT_OUTLINED, size=22, color=INK),
                           on_tap=self._pencil_tap, radius=8)

        header = ft.Container(
            height=HEADER_H,
            bgcolor=WHITE,
            border=outline(2),
            border_radius=ft.border_radius.only(top_left=16, top_right=16),
            padding=ft.padding.symmetric(horizontal=14),
            content=ft.Row(
                [self.back_btn, txt(title, size=18, weight=BOLD, heading=True, expand=True), pencil],
                vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
        )
        tab = ft.Container(
            width=84, height=TAB_H, bgcolor=CREAM,
            margin=ft.margin.only(left=150),
            border=ft.border.only(top=ft.BorderSide(2, BLACK), left=ft.BorderSide(2, BLACK),
                                  right=ft.BorderSide(2, BLACK)),
            border_radius=ft.border_radius.only(top_left=8, top_right=8),
        )

        self.rows = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, left=0, right=0, top=0, bottom=0)
        self.fab = ft.Container(
            visible=False, right=6, bottom=6,
            content=pressable(
                ft.Container(
                    width=54, height=54, bgcolor=WHITE, border=outline(2), border_radius=30,
                    alignment=ft.alignment.center, shadow=hard_shadow(2),
                    content=ft.Icon(ft.Icons.ADD_ROUNDED, size=30, color=INK)),
                on_tap=lambda e: self._on_add(), radius=30),
        )
        self.body = ft.Container(
            height=COLLAPSED_BODY,
            bgcolor=GRAY,
            padding=8,
            border=ft.border.only(left=ft.BorderSide(2, BLACK), right=ft.BorderSide(2, BLACK),
                                  bottom=ft.BorderSide(2, BLACK)),
            border_radius=ft.border_radius.only(bottom_left=14, bottom_right=14),
            shadow=hard_shadow(3),
            animate=ft.Animation(350, ft.AnimationCurve.EASE_IN_OUT),
            content=ft.Stack([self.rows, self.fab]),
        )
        self.view = ft.GestureDetector(
            on_tap=self._block_tap,
            content=ft.Container(
                padding=ft.padding.only(right=5, bottom=8),
                content=ft.Column([tab, header, self.body], spacing=0),
            ),
        )

    # taps ---------------------------------------------------------------
    def _block_tap(self, e):
        # tapping anywhere on the compact block opens the full list
        if not self.expanded:
            self._on_open()

    def _pencil_tap(self, e):
        if self.expanded:
            self._on_add()
        else:
            self._on_open()

    # state --------------------------------------------------------------
    def set_expanded(self, expanded, available_height=0):
        self.expanded = expanded
        self.back_btn.visible = expanded
        self.fab.visible = expanded
        if expanded:
            self.body.height = max(available_height - TAB_H - HEADER_H - 14, 200)
        else:
            self.body.height = COLLAPSED_BODY

    def set_rows(self, controls):
        if not controls:
            hint = self.empty_message if self.expanded else self.empty_message + " Tap to open."
            controls = [empty_state(hint, compact=True)]
        elif self.expanded:
            controls = controls + [ft.Container(height=70)]   # room so the + button never hides a row
        self.rows.controls = controls
