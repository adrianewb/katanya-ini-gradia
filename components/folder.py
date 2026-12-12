"""Folder block used on Home ('Weekly Task' and 'Daily Learning Schedule').

Compact mode: short block with its own vertical scroll.
Expanded mode: the body grows (350 ms) to fill the screen and shows the + button."""
import flet as ft
import flet.canvas as cv

from theme import *
from components.widgets import empty_state, pressable

TAB_H = 12
HEADER_H = 52
COLLAPSED_BODY = 160
FOLDER_BLOCK_H = TAB_H + HEADER_H + COLLAPSED_BODY + 18   # block height incl. gap

# --- folder-tab geometry (visual only) -------------------------------------
HEAD_TOTAL = TAB_H + HEADER_H      # canvas height = old tab + old header
BAR_TOP = 16                       # y where the lower (right) white bar starts
TITLE_SIZE = 18                    # title font size (also used to size the tab)
CHAR_W = 0.57                      # avg glyph width / font size for the title font
SLOPE_W = 30                       # horizontal run of the step-down
CORNER = 12                        # corner radius of the white tab / bar
STROKE = 2
SCROLL_W = 12                      # custom scrollbar track width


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

        # ---- header: canvas outline behind transparent title/edit row ------
        self._title = title
        self._head_w = 360
        self.head_canvas = cv.Canvas(
            shapes=self._head_shapes(360),
            on_resize=self._on_head_resize,
            left=0, right=0, top=0, bottom=0,
        )
        header = ft.Container(
            height=HEAD_TOTAL,
            content=ft.Stack([
                self.head_canvas,
                ft.Container(
                    left=0, right=0, top=BAR_TOP, bottom=0,
                    padding=ft.padding.symmetric(horizontal=14),
                    content=ft.Row(
                        [self.back_btn,
                         txt(title, size=TITLE_SIZE, weight=BOLD, heading=True, expand=True),
                         pencil],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                ),
            ]),
        )

        # ---- body: rows keep their own scroll; scrollbar is drawn on top ---
        self.rows = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO,
                              left=0, right=SCROLL_W + 6, top=0, bottom=0,
                              on_scroll=self._on_rows_scroll)
        self.thumb = ft.Container(
            left=0, right=0, top=0, bottom=0,
            bgcolor=BLACK, border_radius=6,
        )
        self.track = ft.Container(
            width=SCROLL_W, right=0, top=0, bottom=0,
            bgcolor=WHITE, border=ft.border.all(1.5, BLACK), border_radius=7,
            content=ft.Stack([self.thumb]),
        )
        self.fab = ft.Container(
            visible=False, right=SCROLL_W + 12, bottom=6,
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
            border=ft.border.only(left=ft.BorderSide(STROKE, BLACK), right=ft.BorderSide(STROKE, BLACK),
                                  bottom=ft.BorderSide(STROKE, BLACK)),
            border_radius=ft.border_radius.only(bottom_left=14, bottom_right=14),
            shadow=hard_shadow(3),
            animate=ft.Animation(350, ft.AnimationCurve.EASE_IN_OUT),
            # hide Flutter's native scrollbar: the custom one above replaces it
            theme=ft.Theme(scrollbar_theme=ft.ScrollbarTheme(thickness=0, thumb_visibility=False)),
            content=ft.Stack([self.rows, self.track, self.fab]),
        )
        self.view = ft.GestureDetector(
            on_tap=self._block_tap,
            content=ft.Container(
                padding=ft.padding.only(right=5, bottom=8),
                content=ft.Column([header, self.body], spacing=0,
                                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            ),
        )

    # folder outline (visual only) ----------------------------------------
    def _head_shapes(self, w):
        h = HEAD_TOTAL
        p = STROKE / 2                       # inset so the stroke is not clipped
        l, r, t, b = p, w - p, p, h - p
        s = SLOPE_W
        R = CORNER

        # raised tab is sized from the title text so the shape fits the font
        back_w = 38 if self.expanded else 0          # back arrow shown when expanded
        text_end = 14 + back_w + len(self._title) * TITLE_SIZE * CHAR_W
        tw = text_end + 10 + s                       # x where the step-down ends
        tw = min(max(tw, 120), w - 110)              # keep room for flap + edit bar
        x0, x1 = tw - s, tw                          # slope start / end

        # cream back flap, tucked behind the white tab
        ct = 6
        fx0 = x0 - 12
        fx1 = min(tw + 54, w - 56)
        fs = min(s, max(fx1 - x1 + s, 16))           # flap slope run
        flap = [
            cv.Path.MoveTo(fx0, BAR_TOP + 4),
            cv.Path.LineTo(fx0, ct),
            cv.Path.LineTo(fx1 - fs, ct),
            cv.Path.CubicTo(fx1 - fs * 0.5, ct, fx1 - fs * 0.5, BAR_TOP, fx1, BAR_TOP),
            cv.Path.LineTo(fx1, BAR_TOP + 4),
            cv.Path.Close(),
        ]

        # white folder header: raised left tab -> smooth S-slope -> low right bar
        tab = [
            cv.Path.MoveTo(l, b),
            cv.Path.LineTo(l, t + R),
            cv.Path.QuadraticTo(l, t, l + R, t),
            cv.Path.LineTo(x0, t),
            cv.Path.CubicTo(x0 + s * 0.5, t, x1 - s * 0.5, BAR_TOP, x1, BAR_TOP),
            cv.Path.LineTo(r - R, BAR_TOP),
            cv.Path.QuadraticTo(r, BAR_TOP, r, BAR_TOP + R),
            cv.Path.LineTo(r, b),
            cv.Path.Close(),
        ]

        fill = lambda c: ft.Paint(color=c, style=ft.PaintingStyle.FILL)
        line = ft.Paint(color=BLACK, stroke_width=STROKE, style=ft.PaintingStyle.STROKE,
                        stroke_join=ft.StrokeJoin.ROUND)
        return [
            cv.Path(flap, paint=fill(CREAM)),
            cv.Path(flap, paint=line),
            cv.Path(tab, paint=fill(WHITE)),
            cv.Path(tab, paint=line),
        ]

    def _on_head_resize(self, e):
        self._head_w = float(e.width)
        self._redraw_head()

    def _redraw_head(self):
        try:
            self.head_canvas.shapes = self._head_shapes(self._head_w)
            self.head_canvas.update()
        except Exception:
            pass

    # custom scrollbar (visual only, follows the existing Column scroll) ----
    def _on_rows_scroll(self, e):
        try:
            vp, mx, px = e.viewport_dimension, e.max_scroll_extent, e.pixels
            if not vp:
                return
            if mx <= 0:
                self.thumb.top, self.thumb.bottom, self.thumb.height = 0, 0, None
            else:
                th = max(28.0, vp * vp / (vp + mx))
                px = min(max(px, 0), mx)
                self.thumb.top = px / mx * (vp - th)
                self.thumb.bottom = None
                self.thumb.height = th
            self.thumb.update()
        except Exception:
            pass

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
        self._redraw_head()          # visual only: tab width follows the back arrow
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