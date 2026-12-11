"""Home: greeting, progress, and the two folders."""
from datetime import date

import flet as ft

import backend
from theme import *
from components.folder import Folder, FOLDER_BLOCK_H
from components.forms import open_schedule_form, open_task_form
from components.schedule_card import schedule_row
from components.task_card import task_row
from components.widgets import show_snack

TOP_H = 104
PROGRESS_H = 134
ANIMATION_MS = 350
SHADOW_GUTTER = 5  # room on the right so hard shadows are not clipped
HEADER_FOOTER_SPACE = 230  # app header + navbar + padding


def _block(content, height, bottom=0):
    """Container whose height and opacity animate, used to collapse parts of Home.

    Every block gets the same right gutter, so the progress card and both
    folders always have exactly the same width. `bottom` is the vertical gap
    below the block; it collapses together with the block.
    """
    curve = ft.AnimationCurve.EASE_IN_OUT
    return ft.Container(
        content=content,
        height=height,
        opacity=1,
        padding=ft.padding.only(right=SHADOW_GUTTER, bottom=bottom),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        animate=ft.Animation(ANIMATION_MS, curve),
        animate_opacity=ft.Animation(ANIMATION_MS, curve),
    )


class HomePage:
    def __init__(self, page):
        self.page = page
        self.mode = None  # None, "tasks" or "schedules"
        self.tasks = []
        self.schedules = []

        self._build_header()
        self._build_progress()
        self._build_folders()

        self.view = ft.Container(
            expand=True,
            padding=ft.padding.only(left=20, right=20, top=6),
            content=ft.Column(
                [self.top_block, self.progress_block, self.task_block, self.schedule_block],
                spacing=0,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
        )
        self.load()

    # ------------------------------------------------------------ build
    def _build_header(self):
        self.greeting = txt("", size=20, weight=BOLD, heading=True)
        self.date_label = txt("", size=14, weight=W700)
        self.top_block = _block(
            ft.Column([self.greeting, self.date_label], spacing=6),
            TOP_H,
            bottom=18,  # gap between the sentence and the progress card
        )

    def _build_progress(self):
        self.progress_count = txt("0/0", size=14, weight=BOLD, color=WHITE)
        self.progress_bar = ft.Container(
            height=20,
            border=outline(2),
            border_radius=11,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Row([]),
        )
        card = ft.Container(
            bgcolor=BLUE,
            border=outline(3),
            border_radius=24,
            padding=16,
            shadow=hard_shadow(4),
            content=ft.Column(
                [
                    ft.Row(
                        [
                            txt("Today's progress", size=14, weight=BOLD, color=WHITE),
                            self.progress_count,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    self.progress_bar,
                ],
                spacing=10,
            ),
        )
        self.progress_block = _block(
            ft.Container(content=card, padding=ft.padding.only(bottom=8)),
            PROGRESS_H,
            bottom=16,  # gap between the progress card and the first folder
        )

    def _build_folders(self):
        self.task_folder = Folder(
            "Weekly Task",
            "No tasks this week.",
            on_open=lambda: self.open_folder("tasks"),
            on_add=self.add_task,
            on_close=self.close_folder,
        )
        self.schedule_folder = Folder(
            "Daily Learning Schedule",
            "Nothing scheduled today.",
            on_open=lambda: self.open_folder("schedules"),
            on_add=self.add_schedule,
            on_close=self.close_folder,
        )
        # gap between the two folders
        self.task_block = _block(self.task_folder.view, FOLDER_BLOCK_H, bottom=12)
        self.schedule_block = _block(self.schedule_folder.view, FOLDER_BLOCK_H)

    # ------------------------------------------------------------ data
    def load(self):
        """Read from the backend and rebuild contents (no page.update here)."""
        today = date.today()
        self.date_label.value = f"{today.strftime('%A')}, {today.day} {today.strftime('%B %Y')}"

        progress = backend.get_today_progress()
        left = progress["left"]
        if progress["total"] == 0:
            self.greeting.value = "Hi, Friend, nothing planned yet"
        elif left == 0:
            self.greeting.value = "Hi, Friend, all done for today!"
        else:
            self.greeting.value = f"Hi, Friend, {left} {'Work' if left == 1 else 'Works'} Left Today"
        self.progress_count.value = f"{progress['done']}/{progress['total']}"
        self._fill_bar(progress["done"], progress["total"])

        self.tasks = backend.get_weekly_tasks()
        self.schedules = backend.get_today_schedules()
        self._fill_rows()
        self._apply_layout()

    def refresh(self):
        self.load()
        self.page.update()

    def _fill_bar(self, done, total):
        if total == 0 or done == 0:
            parts = [ft.Container(expand=1, bgcolor=WHITE)]
        elif done >= total:
            parts = [ft.Container(expand=1, bgcolor=GREEN)]
        else:
            parts = [
                ft.Container(expand=done, bgcolor=GREEN),
                ft.Container(expand=total - done, bgcolor=WHITE),
            ]
        self.progress_bar.content = ft.Row(
            parts,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def _fill_rows(self):
        self.task_folder.set_rows([
            task_row(t, self.mode == "tasks", self.toggle_task, self.edit_task, self.delete_task)
            for t in self.tasks
        ])
        self.schedule_folder.set_rows([
            schedule_row(
                s,
                self.mode == "schedules",
                self.toggle_schedule,
                self.edit_schedule,
                self.delete_schedule,
            )
            for s in self.schedules
        ])

    # ------------------------------------------------- folder animation
    def _available_height(self):
        # page height minus the app header, the navbar and some padding
        return max((self.page.height or 700) - HEADER_FOOTER_SPACE, 320)

    def _apply_layout(self):
        avail = self._available_height()
        collapsed = self.mode is None

        self.top_block.height = TOP_H if collapsed else 0
        self.top_block.opacity = 1 if collapsed else 0
        self.progress_block.height = PROGRESS_H if collapsed else 0
        self.progress_block.opacity = 1 if collapsed else 0

        folders = (
            ("tasks", self.task_block, self.task_folder),
            ("schedules", self.schedule_block, self.schedule_folder),
        )
        for name, block, folder in folders:
            if collapsed:
                block.height, block.opacity = FOLDER_BLOCK_H, 1
                folder.set_expanded(False)
            elif self.mode == name:
                block.height, block.opacity = avail, 1
                folder.set_expanded(True, avail)
            else:
                block.height, block.opacity = 0, 0
                folder.set_expanded(False)

    def open_folder(self, name):
        if self.mode is not None:
            return
        self.mode = name
        self._fill_rows()
        self._apply_layout()
        self.page.update()

    def close_folder(self):
        self.mode = None
        self._fill_rows()
        self._apply_layout()
        self.page.update()

    # ----------------------------------------------------------- actions
    def toggle_task(self, task_id, done):
        backend.set_task_done(task_id, done)
        self.refresh()

    def toggle_schedule(self, schedule_id, done):
        backend.set_schedule_done(schedule_id, done)
        self.refresh()

    def add_task(self):
        open_task_form(self.page, None, on_saved=self.refresh)

    def edit_task(self, task):
        open_task_form(self.page, task, on_saved=self.refresh)

    def delete_task(self, task_id):
        backend.delete_task(task_id)
        show_snack(self.page, "Task deleted")
        self.refresh()

    def add_schedule(self):
        open_schedule_form(
            self.page,
            None,
            default_date=date.today().strftime("%Y-%m-%d"),
            on_saved=self.refresh,
        )

    def edit_schedule(self, schedule):
        open_schedule_form(self.page, schedule, on_saved=self.refresh)

    def delete_schedule(self, schedule_id):
        backend.delete_schedule(schedule_id)
        show_snack(self.page, "Schedule deleted")
        self.refresh()