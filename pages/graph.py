"""Graph: weekly task donut, stat tiles and a bar chart of schedules per day."""
import flet as ft

import backend
from theme import *
from components.widgets import empty_state

SIDE_PADDING = 20
SHADOW_GUTTER = 5  # extra room on the right so hard shadows are not clipped
BOTTOM_SPACE = 110  # room so the last card can scroll above the floating navbar
CARD_RADIUS = 24
CARD_PADDING = 16
DONUT_HEIGHT = 190
BAR_CHART_HEIGHT = 200
SECTION_SPACING = 14

HEADING_FONT = "Lexend Exa"
BODY_FONT = "Space Grotesk"

FONTS = {
    "Lexend Exa": "https://github.com/google/fonts/raw/main/ofl/lexendexa/LexendExa%5Bwght%5D.ttf",
    "Space Grotesk": "https://github.com/google/fonts/raw/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
}

def txt(value="", size=14, weight=None, color=INK, heading=False, **kwargs):
    return ft.Text(
        value, size=size, weight=weight, color=color,
        font_family=HEADING_FONT if heading else BODY_FONT,
        **kwargs,
    )

def _card():
    """White card with the shared outline, radius and hard shadow."""
    return ft.Container(
        bgcolor=WHITE, border=outline(2), border_radius=CARD_RADIUS,
        padding=CARD_PADDING, shadow=hard_shadow(4))


def _legend_item(color, label):
    return ft.Row(
        [ft.Container(width=22, height=22, bgcolor=color, border=outline(2), border_radius=4),
         txt(label, size=14, weight=BOLD)],
        spacing=8)


def _legend(*items):
    return ft.Row([_legend_item(c, label) for c, label in items],
                  alignment=ft.MainAxisAlignment.SPACE_AROUND)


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
        self.donut_card = _card()
        self.completed_num = txt("0", size=30, weight=BLACK_W, heading=True)
        self.pending_num = txt("0", size=30, weight=BLACK_W, heading=True)
        self.today_label = txt("", size=13, weight=W700, color=MUTED)
        self.bar_card = _card()

        stat_row = ft.Row(
            [_stat_tile(self.completed_num, "Completed"),
             _stat_tile(self.pending_num, "Pending")],
            spacing=CARD_PADDING)

        # The shadow gutter and the bottom space live INSIDE the scrolling column:
        # the scroll area clips anything outside it, so padding placed outside would
        # cut the hard shadows on the right and hide the last card behind the navbar.
        content = ft.Container(
            padding=ft.padding.only(right=SHADOW_GUTTER, bottom=BOTTOM_SPACE),
            content=ft.Column(
                [self.headline, self.subline, self.donut_card, stat_row, self.bar_card],
                spacing=SECTION_SPACING,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )

        self.view = ft.Container(
            expand=True,
            # equal visible margins: the right side loses SHADOW_GUTTER here because
            # the inner container adds it back for the shadow
            padding=ft.padding.only(left=SIDE_PADDING, right=SIDE_PADDING - SHADOW_GUTTER, top=4),
            content=ft.Column([content], scroll=ft.ScrollMode.AUTO, expand=True),
        )
        self.load()

    def refresh(self):
        self.load()
        self.page.update()

    def load(self):
        data = backend.get_graph_data()
        self._load_headline(data)
        self._load_donut(data)
        self._load_counts(data)
        self._load_schedules(data)

    # ------------------------------------------------------------ sections
    def _load_headline(self, data):
        if data["task_total"] == 0:
            self.headline.value = "No tasks yet"
            self.subline.value = "Add a task with a deadline this week to see your progress."
            return

        self.headline.value = f"You're at {data['task_percent']}%"
        left = data["task_total"] - data["task_done"]
        if left == 0:
            self.subline.value = "Every task this week is done."
        elif left == 1:
            self.subline.value = "One more task and this week is done."
        else:
            self.subline.value = f"{left} more tasks and this week is done."

    def _load_donut(self, data):
        if data["task_total"] == 0:
            self.donut_card.content = empty_state(
                "No weekly tasks to chart yet.", icon=ft.Icons.DONUT_LARGE, compact=True)
            return

        pending = data["task_total"] - data["task_done"]
        sections = [
            ft.PieChartSection(value, title="", color=color, radius=34,
                               border_side=ft.BorderSide(2, BLACK))
            for value, color in ((data["task_done"], GREEN), (pending, RED))
            if value
        ]
        pie = ft.PieChart(sections=sections, sections_space=2, center_space_radius=50)
        center = ft.Container(
            left=0, right=0, top=0, bottom=0, alignment=ft.alignment.center,
            content=txt(f"{data['task_percent']}%", size=26, weight=BLACK_W, heading=True))
        self.donut_card.content = ft.Column(
            [ft.Container(height=DONUT_HEIGHT, content=ft.Stack([pie, center])),
             _legend((GREEN, "Submitted"), (RED, "Unfinished"))],
            spacing=12)

    def _load_counts(self, data):
        self.completed_num.value = str(data["completed"])
        self.pending_num.value = str(data["pending"])

    def _load_schedules(self, data):
        if data["today_schedule_total"]:
            self.today_label.value = f"Today: {data['today_schedule_percent']}% done"
        else:
            self.today_label.value = "Today: no schedules"

        # title and "Today" label stacked, so the title never wraps onto two lines
        title_row = ft.Column(
            [txt("Daily schedules / week", size=16, weight=BOLD, heading=True),
             self.today_label],
            spacing=4, horizontal_alignment=ft.CrossAxisAlignment.START)

        if data["week_schedule_total"] == 0:
            body = empty_state("No schedules this week.", compact=True)
            self.bar_card.content = ft.Column([title_row, body], spacing=12)
        else:
            self.bar_card.content = ft.Column(
                [title_row,
                 self._bar_chart(data["per_day"]),
                 _legend((GREEN, "Done"), (YELLOW, "Pending"))],
                spacing=12)

    def _bar_chart(self, per_day):
        top = max((max(d["done"], d["pending"]) for d in per_day), default=0)
        max_y = top + 1
        step = 1 if max_y <= 6 else 2

        groups = [
            ft.BarChartGroup(
                x=i, bars_space=3,
                bar_rods=[
                    ft.BarChartRod(from_y=0, to_y=d["done"], width=11, color=GREEN,
                                   border_radius=3, tooltip=f"{d['done']} done"),
                    ft.BarChartRod(from_y=0, to_y=d["pending"], width=11, color=YELLOW,
                                   border_radius=3, tooltip=f"{d['pending']} pending"),
                ])
            for i, d in enumerate(per_day)
        ]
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
            min_y=0, max_y=max_y, interactive=True, height=BAR_CHART_HEIGHT)