"""Focus timer with start / pause / reset, adjustable session and break length."""
import math
import threading
import time

import flet as ft

import fonts  # Lexend Exa (headings) + Space Grotesk (everything else); keep above theme import
import backend
from theme import *
from components.widgets import pressable, show_snack

_alarm = None

class TimerPage:
    def __init__(self, page):
        self.page = page
        saved = backend.get_timer_settings()     # values saved the last time the app was used
        self.session_min = saved["session_minutes"]
        self.break_min = saved["break_minutes"]
        self.daily_goal = saved["daily_goal"]
        self.mode = "focus"                # "focus" or "break"
        self.remaining = self.session_min * 60
        self.running = False
        self.token = 0                     # changes on every start/pause so old threads stop
        self.end_at = 0.0
        self.done_today = 0


        # clock
        self.mode_label = txt("FOCUS", size=16, weight=BLACK_W, heading=True)
        self.digits = [txt("00", size=38, weight=BLACK_W, heading=True) for _ in range(3)]

        def digit_box(t):
            return ft.Container(
                expand=1, height=96, bgcolor=CREAM, border=outline(1.5), border_radius=10,
                alignment=ft.alignment.center, content=t)

        def colon():
            # fixed width so the three digit boxes always stay the same size
            return ft.Container(
                width=14, alignment=ft.alignment.center,
                content=txt(":", size=34, weight=BLACK_W, color=RED))

        clock = ft.Container(
            bgcolor=WHITE, border=outline(2), border_radius=26, padding=12, shadow=hard_shadow(4),
            content=ft.Column(
                [ft.Row([ft.Container(content=self.mode_label, padding=ft.padding.only(left=4, bottom=2))],
                        alignment=ft.MainAxisAlignment.START),
                 ft.Row([digit_box(self.digits[0]), colon(), digit_box(self.digits[1]), colon(),
                         digit_box(self.digits[2])], spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER)],
                spacing=8))

        # START <-> PAUSE button: the label cross-fades in 250 ms
        self.start_label = ft.AnimatedSwitcher(
            content=self._label("START"), transition=ft.AnimatedSwitcherTransition.SCALE,
            duration=250, reverse_duration=250)
        start_body = ft.Container(
            height=58, bgcolor=YELLOW, border=outline(2), border_radius=16, shadow=hard_shadow(3),
            alignment=ft.alignment.center, content=self.start_label)
        reset_body = ft.Container(
            height=58, bgcolor=YELLOW, border=outline(2), border_radius=16, shadow=hard_shadow(3),
            alignment=ft.alignment.center, content=self._label("RESET"))

        # steppers
        self.session_value = txt(f"{self.session_min:02d}", size=32, weight=BLACK_W, heading=True)
        self.break_value = txt(f"{self.break_min:02d}", size=32, weight=BLACK_W, heading=True)
        self.goal_value = txt(f"{self.daily_goal:02d}", size=32, weight=BLACK_W, heading=True)

        # sessions today
        self.session_text = txt("", size=14, weight=BOLD)
        self.pills = ft.Row(spacing=8, run_spacing=8, wrap=True)    # wraps when the goal is big

        # The padding lives INSIDE the scrolling column (not outside it) so that:
        #  - the "Timer" title gets breathing room at the top,
        #  - the hard shadows on the right edge are not clipped by the scroll area,
        #  - the last card can be scrolled up above the floating navbar (bottom=110).
        content = ft.Container(
            padding=ft.padding.only(right=6, top=12, bottom=110),
            content=ft.Column(
                [txt("Timer", size=34, weight=BLACK_W, heading=True),
                 clock,
                 pressable(start_body, on_tap=self.toggle, radius=16),
                 pressable(reset_body, on_tap=self.reset, radius=16),
                 ft.Row([self._stepper("Session", self.session_value, "session"),
                         self._stepper("Break", self.break_value, "break")], spacing=14),
                 ft.Row([self._stepper("Daily goal", self.goal_value, "goal")], spacing=14),
                 ft.Container(
                     bgcolor=WHITE, border=outline(2), border_radius=18, padding=14, shadow=hard_shadow(3),
                     content=ft.Column([self.session_text, self.pills], spacing=8))],
                spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        )

        self.view = ft.Container(
            expand=True,
            padding=ft.padding.only(left=20, right=14, top=4),
            content=ft.Column([content], scroll=ft.ScrollMode.AUTO, expand=True),
        )
        self._show(self.remaining)
        self.load()

        self._show(self.remaining)
        self.load()
        self._setup_alarm()   

# ------------------------------------------------------------ alarm
    def _setup_alarm(self):
        """Create the alarm sound once and add it to the page overlay."""
        global _alarm
        if _alarm is None:
            try:
                _alarm = ft.Audio(src="alarm.mp3", autoplay=False)
                self.page.overlay.append(_alarm)
                self.page.update()
            except Exception as ex:
                print("Alarm setup error:", ex)

    def play_alarm(self):
        if _alarm is not None:
            try:
                _alarm.play()
            except Exception as ex:
                print("Alarm play error:", ex)


    # ------------------------------------------------------------ pieces
    def _label(self, text):
        return txt(text, size=24, weight=BLACK_W, heading=True)

    def _stepper(self, title, value_text, which):
        def small(sign, delta):
            body = ft.Container(
                width=30, height=30, bgcolor=YELLOW, border=outline(2), border_radius=8,
                alignment=ft.alignment.center, content=txt(sign, size=18, weight=BLACK_W))
            return pressable(body, on_tap=lambda e: self.change_length(which, delta), radius=8)

        step = 5 if which == "session" else 1
        return ft.Container(
            expand=1, bgcolor=WHITE, border=outline(2), border_radius=18, padding=12, shadow=hard_shadow(3),
            content=ft.Column(
                [txt(title, size=14, weight=BOLD),
                 ft.Row([small("-", -step), value_text, small("+", step)],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER)],
                spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER))

    def _show(self, seconds):
        seconds = max(0, int(math.ceil(seconds)))
        hours, rest = divmod(seconds, 3600)
        minutes, secs = divmod(rest, 60)
        self.digits[0].value = f"{hours:02d}"
        self.digits[1].value = f"{minutes:02d}"
        self.digits[2].value = f"{secs:02d}"
        self.mode_label.value = "FOCUS" if self.mode == "focus" else "BREAK"

    def _set_button(self, label):
        self.start_label.content = self._label(label)

    def _full_seconds(self):
        return (self.session_min if self.mode == "focus" else self.break_min) * 60

    def _update_sessions(self):
        goal = self.daily_goal
        shown = min(self.done_today + 1, goal)
        if self.done_today >= goal:
            self.session_text.value = f"Daily goal reached: {goal} of {goal} sessions"
        else:
            self.session_text.value = f"Session {shown} of {goal} today"
        self.pills.controls = [
            ft.Container(width=42, height=22, border=outline(1.5), border_radius=7,
                         bgcolor=GREEN if i < self.done_today else WHITE)
            for i in range(goal)]

    def load(self):
        self.done_today = backend.get_focus_sessions_today()
        self._update_sessions()

    # ----------------------------------------------------------- controls
    def toggle(self, e):
        if self.running:
            self.pause()
        else:
            self.start()

    def start(self):
        if self.running:          # never run two timers at once
            return
        self.running = True
        self.token += 1
        self.end_at = time.monotonic() + self.remaining
        self._set_button("PAUSE")
        self.page.update()
        threading.Thread(target=self._tick, args=(self.token,), daemon=True).start()

    def pause(self):
        if not self.running:
            return
        self.remaining = max(0.0, self.end_at - time.monotonic())   # keep elapsed time
        self.running = False
        self.token += 1
        self._set_button("START")
        self._show(self.remaining)
        self.page.update()

    def reset(self, e=None):
        self.running = False
        self.token += 1
        self.remaining = self._full_seconds()
        self._set_button("START")
        self._show(self.remaining)
        self.page.update()

    def change_length(self, which, delta):
        if which == "goal":              # the daily goal can change even while the timer runs
            self.change_goal(delta)
            return
        if self.running:
            show_snack(self.page, "Pause or reset the timer first", error=True)
            return
        if which == "session":
            self.session_min = min(120, max(5, self.session_min + delta))
            self.session_value.value = f"{self.session_min:02d}"
            backend.set_timer_setting("session_minutes", self.session_min)
        else:
            self.break_min = min(30, max(1, self.break_min + delta))
            self.break_value.value = f"{self.break_min:02d}"
            backend.set_timer_setting("break_minutes", self.break_min)
        self.remaining = self._full_seconds()
        self._show(self.remaining)
        self.page.update()

    def change_goal(self, delta):
        """Add or remove one session from the daily goal (saved, kept after closing the app)."""
        self.daily_goal = backend.set_timer_setting("daily_goal", self.daily_goal + delta)
        self.goal_value.value = f"{self.daily_goal:02d}"
        self._update_sessions()
        self.page.update()

    # ------------------------------------------------------------ thread
    def _tick(self, token):
        last_shown = None
        while self.running and self.token == token:
            left = self.end_at - time.monotonic()
            if left <= 0:
                self._finish(token)
                return
            secs = math.ceil(left)
            if secs != last_shown:       # only redraw when the visible second changes
                last_shown = secs
                self._show(secs)
                try:
                    self.page.update()
                except Exception:
                    return
            time.sleep(0.2)

    def _finish(self, token):
        if self.token != token:
            return
        self.running = False
        self.token += 1
        if self.mode == "focus":
            backend.add_focus_session(self.session_min)
            self.done_today = backend.get_focus_sessions_today()
            self.mode = "break"
            message = "Focus session done. Time for a break."
        else:
            self.mode = "focus"
            message = "Break is over. Ready for the next session?"
        self.remaining = self._full_seconds()
        self._set_button("START")
        self._show(self.remaining)
        self._update_sessions()
        self.page.update()
        show_snack(self.page, message)
        self._update_sessions()
        self.page.update()
        self.play_alarm()                  
        show_snack(self.page, message)