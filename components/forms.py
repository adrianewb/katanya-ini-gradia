"""Add / edit forms for tasks and schedules, shown in the pop-up modal."""
from datetime import datetime

import flet as ft

import backend
from theme import *
from components.modal import show_modal
from components.widgets import pressable, show_snack


def _check_date(text):
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def _check_time(text):
    try:
        return datetime.strptime(text.strip().replace(".", ":"), "%H:%M").strftime("%H:%M")
    except ValueError:
        return None


def _field(label, value="", **kwargs):
    return ft.TextField(
        label=label,
        value=value,
        border_color=BLACK,
        border_width=2,
        border_radius=12,
        focused_border_color=BLUE,
        cursor_color=BLUE,
        text_size=15,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=12),
        **kwargs,
    )


def _pick_date(page, field):
    def on_change(e):
        field.value = e.control.value.strftime("%Y-%m-%d")
        field.error_text = None
        page.update()

    page.open(ft.DatePicker(
        first_date=datetime(2020, 1, 1), last_date=datetime(2035, 12, 31), on_change=on_change))


def _pick_time(page, field):
    def on_change(e):
        field.value = e.control.value.strftime("%H:%M")
        field.error_text = None
        page.update()

    page.open(ft.TimePicker(on_change=on_change))


def _small_button(label, color, on_tap):
    body = ft.Container(
        expand=True,
        height=46,
        bgcolor=color,
        border=outline(2),
        border_radius=12,
        shadow=hard_shadow(2),
        alignment=ft.alignment.center,
        content=txt(label, size=15, weight=BOLD),
    )
    return ft.Container(content=pressable(body, on_tap=on_tap, radius=12), expand=True)


def _buttons(editing, on_cancel, on_save, on_delete):
    row = [_small_button("Cancel", WHITE, on_cancel), _small_button("Save", YELLOW, on_save)]
    if editing:
        delete_label = {"text": "Delete"}
        delete_btn_text = txt("Delete", size=15, weight=BOLD)
        confirm = {"armed": False}

        def delete_tap(e):
            # first tap arms the button, second tap deletes
            if not confirm["armed"]:
                confirm["armed"] = True
                delete_btn_text.value = "Tap again"
                delete_btn_text.update()
                return
            on_delete()

        body = ft.Container(
            height=46, bgcolor=RED, border=outline(2), border_radius=12,
            shadow=hard_shadow(2), alignment=ft.alignment.center, content=delete_btn_text,
        )
        delete_btn = ft.Container(content=pressable(body, on_tap=delete_tap, radius=12), expand=True)
        return ft.Column([ft.Row(row, spacing=10), ft.Row([delete_btn])], spacing=10)
    return ft.Row(row, spacing=10)


# ------------------------------------------------------------------ task
def open_task_form(page, task=None, on_saved=None):
    editing = task is not None

    def build(close):
        title = _field("Task title", task["title"] if editing else "")
        desc = _field("Description", task["description"] if editing else "",
                      multiline=True, min_lines=2, max_lines=4)
        deadline = _field("Deadline (YYYY-MM-DD)",
                          task["deadline"] if editing else datetime.now().strftime("%Y-%m-%d"))
        deadline.suffix = ft.IconButton(
            icon=ft.Icons.CALENDAR_MONTH_OUTLINED, on_click=lambda e: _pick_date(page, deadline))
        priority = ft.Dropdown(
            label="Priority",
            value=task["priority"] if editing else "medium",
            border_color=BLACK, border_width=2, border_radius=12, text_size=15,
            options=[ft.dropdown.Option("low", "Low"),
                     ft.dropdown.Option("medium", "Medium"),
                     ft.dropdown.Option("high", "High")],
        )
        error = txt("", size=13, color=RED, weight=W700, visible=False)

        def save(e):
            title.error_text = None
            deadline.error_text = None
            error.visible = False
            ok = True
            if not title.value or not title.value.strip():
                title.error_text = "Title is required"
                ok = False
            clean_date = _check_date(deadline.value or "")
            if clean_date is None:
                deadline.error_text = "Use the format YYYY-MM-DD"
                ok = False
            if not ok:
                page.update()
                return
            try:
                if editing:
                    backend.update_task(task["id"], title.value.strip(), (desc.value or "").strip(),
                                        clean_date, priority.value)
                else:
                    backend.add_task(title.value.strip(), (desc.value or "").strip(),
                                     clean_date, priority.value)
            except Exception as ex:
                error.value = f"Could not save: {ex}"
                error.visible = True
                page.update()
                return
            close()
            show_snack(page, "Task updated" if editing else "Task added")
            if on_saved:
                on_saved()

        def delete():
            try:
                backend.delete_task(task["id"])
            except Exception as ex:
                error.value = f"Could not delete: {ex}"
                error.visible = True
                page.update()
                return
            close()
            show_snack(page, "Task deleted")
            if on_saved:
                on_saved()

        return ft.Column(
            [txt("Edit task" if editing else "New task", size=22, weight=BOLD, heading=True),
             title, desc, deadline, priority, error,
             _buttons(editing, lambda e: close(), save, delete)],
            spacing=12, tight=True)

    show_modal(page, build)


# -------------------------------------------------------------- schedule
def open_schedule_form(page, schedule=None, default_date=None, on_saved=None):
    editing = schedule is not None

    def build(close):
        title = _field("Schedule title", schedule["title"] if editing else "")
        desc = _field("Description", schedule["description"] if editing else "",
                      multiline=True, min_lines=2, max_lines=4)
        day = _field("Date (YYYY-MM-DD)",
                     schedule["date"] if editing else (default_date or datetime.now().strftime("%Y-%m-%d")))
        day.suffix = ft.IconButton(
            icon=ft.Icons.CALENDAR_MONTH_OUTLINED, on_click=lambda e: _pick_date(page, day))
        start = _field("Start (HH:MM)", schedule["start_time"] if editing else "", expand=True)
        start.suffix = ft.IconButton(
            icon=ft.Icons.ACCESS_TIME, on_click=lambda e: _pick_time(page, start))
        end = _field("End (HH:MM)", schedule["end_time"] if editing else "", expand=True)
        end.suffix = ft.IconButton(
            icon=ft.Icons.ACCESS_TIME, on_click=lambda e: _pick_time(page, end))
        error = txt("", size=13, color=RED, weight=W700, visible=False)

        def save(e):
            for f in (title, day, start, end):
                f.error_text = None
            error.visible = False
            ok = True
            if not title.value or not title.value.strip():
                title.error_text = "Title is required"
                ok = False
            clean_day = _check_date(day.value or "")
            if clean_day is None:
                day.error_text = "Use YYYY-MM-DD"
                ok = False
            clean_start = _check_time(start.value or "")
            if clean_start is None:
                start.error_text = "HH:MM"
                ok = False
            clean_end = _check_time(end.value or "")
            if clean_end is None:
                end.error_text = "HH:MM"
                ok = False
            if clean_start and clean_end and clean_end <= clean_start:
                end.error_text = "After start"
                ok = False
            if not ok:
                page.update()
                return
            try:
                args = (title.value.strip(), (desc.value or "").strip(), clean_day, clean_start, clean_end)
                if editing:
                    backend.update_schedule(schedule["id"], *args)
                else:
                    backend.add_schedule(*args)
            except Exception as ex:
                error.value = f"Could not save: {ex}"
                error.visible = True
                page.update()
                return
            close()
            show_snack(page, "Schedule updated" if editing else "Schedule added")
            if on_saved:
                on_saved()

        def delete():
            try:
                backend.delete_schedule(schedule["id"])
            except Exception as ex:
                error.value = f"Could not delete: {ex}"
                error.visible = True
                page.update()
                return
            close()
            show_snack(page, "Schedule deleted")
            if on_saved:
                on_saved()

        return ft.Column(
            [txt("Edit schedule" if editing else "New schedule", size=22, weight=BOLD, heading=True),
             title, desc, day, ft.Row([start, end], spacing=10), error,
             _buttons(editing, lambda e: close(), save, delete)],
            spacing=12, tight=True)

    show_modal(page, build)
