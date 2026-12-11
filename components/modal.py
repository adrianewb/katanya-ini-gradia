"""Pop-up modal: dark scrim fades in, the card scales up and fades in."""
import time

import flet as ft

from theme import *


def show_modal(page, build_content):
    """build_content(close) must return the control shown inside the card.
    Returns the close function."""
    scrim = ft.Container(
        left=0, right=0, top=0, bottom=0,
        bgcolor=ft.Colors.with_opacity(0.55, INK),
        opacity=0,
        animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
    )
    card = ft.Container(
        width=min((page.width or 400) - 40, 420),
        bgcolor=WHITE,
        border=outline(3),
        border_radius=22,
        padding=18,
        shadow=hard_shadow(5),
        scale=0.85,
        opacity=0,
        animate_scale=ft.Animation(250, ft.AnimationCurve.EASE_OUT_BACK),
        animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
    )
    centered = ft.Container(
        left=0, right=0, top=0, bottom=0,
        alignment=ft.alignment.center,
        padding=ft.padding.symmetric(vertical=20),
        content=ft.Column([card], scroll=ft.ScrollMode.AUTO, tight=True,
                          horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    )
    layer = ft.Stack([scrim, centered], expand=True)

    def close(e=None):
        card.scale = 0.9
        card.opacity = 0
        scrim.opacity = 0
        page.update()
        time.sleep(0.25)
        if layer in page.overlay:
            page.overlay.remove(layer)
        page.update()

    card.content = build_content(close)
    page.overlay.append(layer)
    page.update()
    time.sleep(0.05)  # let the first frame render so the animation actually plays
    card.scale = 1
    card.opacity = 1
    scrim.opacity = 1
    page.update()
    return close
