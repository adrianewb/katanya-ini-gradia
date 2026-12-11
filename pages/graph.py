"""Graph: weekly task donut, stat tiles and a bar chart of schedules per day."""
import flet as ft

import backend
from theme import *
from components.widgets import empty_state


def _legend_item(color, label):
    return ft.Row([ft.Container(width=22, height=22, bgcolor=color, border=outline(2), border_radius=4),
                   txt(label, size=14, weight=BOLD)], spacing=8)


def _stat_tile(number_text, label):
    return ft.Container(
        expand=1, bgcolor=YELLOW, border=outline(2), border_radius=16, shadow=hard_shadow(3),
        padding=ft.padding.symmetric(vertical=14),
        content=ft.Column([number_text, txt(label, size=14, weight=BOLD)], spacing=2,
                          horizontal_alignment=ft.CrossAxisAlignment.CENTER))


class GraphPage:
    def __init__(self, page):
        self.page = page
        self.headline = txt("", size=32, weight=BLACK_W, heading=True)
        self.subline = txt("", size=15, weight=W700)
        self.donut_card = ft.Container(
            bgcolor=WHITE, border=outline(2), border_radius=24, padding=16, shadow=hard_shadow(4))
        self.completed_num = txt("0", size=30, weight=BLACK_W, heading=True)
        self.pending_num = txt("0", size=30, weight=BLACK_W, heading=True)
        self.today_label = txt("", size=13, weight=W700, color=MUTED)
        self.bar_card = ft.Container(
            bgcolor=WHITE, border=outline(2), border_radius=24, padding=16, shadow=hard_shadow(4))

        self.view = ft.Container(
            expand=True,
            padding=ft.padding.only(left=20, right=20, top=4),
            content=ft.Column(
                [self.headline, self.subline, self.donut_card,
                 ft.Row([_stat_tile(self.completed_num, "Completed"),
                         _stat_tile(self.pending_num, "Pending")], spacing=16),
                 self.bar_card, ft.Container(height=8)],
                spacing=14, scroll=ft.ScrollMode.AUTO, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )
        self.load()

    def refresh(self):
        self.load()
        self.page.update()

    def load(self):
        data = backend.get_graph_data()

        # headline
        if data["task_total"] == 0:
            self.headline.value = "No tasks yet"
            self.subline.value = "Add a task with a deadline this week to see your progress."
        else:
            self.headline.value = f"You're at {data['task_percent']}%"
            left = data["task_total"] - data["task_done"]
            if left == 0:
                self.subline.value = "Every task this week is done."
            elif left == 1:
                self.subline.value = "One more task and this week is done."
            else:
                self.subline.value = f"{left} more tasks and this week is done."

        # donut
        if data["task_total"] == 0:
            self.donut_card.content = empty_state("No weekly tasks to chart yet.", icon=ft.Icons.DONUT_LARGE,
                                                  compact=True)
        else:
            sections = []
            if data["task_done"]:
                sections.append(ft.PieChartSection(
                    data["task_done"], title="", color=GREEN, radius=34,
                    border_side=ft.BorderSide(2, BLACK)))
            pending = data["task_total"] - data["task_done"]
            if pending:
                sections.append(ft.PieChartSection(
                    pending, title="", color=RED, radius=34, border_side=ft.BorderSide(2, BLACK)))
            pie = ft.PieChart(sections=sections, sections_space=2, center_space_radius=50)
            center = ft.Container(
                left=0, right=0, top=0, bottom=0, alignment=ft.alignment.center,
                content=txt(f"{data['task_percent']}%", size=26, weight=BLACK_W, heading=True))
            self.donut_card.content = ft.Column(
                [ft.Container(height=190, content=ft.Stack([pie, center])),
                 ft.Row([_legend_item(GREEN, "Submitted"), _legend_item(RED, "Unfinished")],
                        alignment=ft.MainAxisAlignment.SPACE_AROUND)],
                spacing=12)

        # counts
        self.completed_num.value = str(data["completed"])
        self.pending_num.value = str(data["pending"])

        # schedules per day
        if data["today_schedule_total"]:
            self.today_label.value = f"Today: {data['today_schedule_percent']}% done"
        else:
            self.today_label.value = "Today: no schedules"
        title_row = ft.Row(
            [txt("Daily schedules / week", size=16, weight=BOLD, heading=True, expand=True),
             self.today_label], vertical_alignment=ft.CrossAxisAlignment.CENTER)
        if data["week_schedule_total"] == 0:
            self.bar_card.content = ft.Column(
                [title_row, empty_state("No schedules this week.", compact=True)], spacing=12)
        else:
            self.bar_card.content = ft.Column(
                [title_row, self._bar_chart(data["per_day"]),
                 ft.Row([_legend_item(GREEN, "Done"), _legend_item(YELLOW, "Pending")],
                        alignment=ft.MainAxisAlignment.SPACE_AROUND)],
                spacing=12)

    def _bar_chart(self, per_day):
        top = max(max(d["done"], d["pending"]) for d in per_day)
        max_y = top + 1
        step = 1 if max_y <= 6 else 2
        groups = []
        for i, d in enumerate(per_day):
            groups.append(ft.BarChartGroup(
                x=i, bars_space=3,
                bar_rods=[
                    ft.BarChartRod(from_y=0, to_y=d["done"], width=11, color=GREEN, border_radius=3,
                                   tooltip=f"{d['done']} done"),
                    ft.BarChartRod(from_y=0, to_y=d["pending"], width=11, color=YELLOW, border_radius=3,
                                   tooltip=f"{d['pending']} pending"),
                ]))
        return ft.BarChart(
            bar_groups=groups,
            bottom_axis=ft.ChartAxis(
                labels=[ft.ChartAxisLabel(value=i, label=txt(d["label"], size=11, weight=W700))
                        for i, d in enumerate(per_day)],
                labels_size=26),
            left_axis=ft.ChartAxis(
                labels=[ft.ChartAxisLabel(value=v, label=txt(str(v), size=11, color=MUTED))
                        for v in range(0, max_y + 1, step)],
                labels_size=24),
            horizontal_grid_lines=ft.ChartGridLines(color=GRAY, width=1, dash_pattern=[3, 3]),
            min_y=0, max_y=max_y, interactive=True, height=200)
