"""
The first view shown on app launch.

Displays the app brand for AppConstants.SPLASH_DURATION_SEC, then
navigates to Home. Once auth (Phase 3) exists, this is where we'll
branch to Login vs Home based on session state.
"""

import asyncio

import flet as ft

from app.core.constants.app_constants import AppConstants, AppRoutes
from app.core.theme.app_colors import AppColors


def SplashView(page: ft.Page) -> ft.View:
    logo = ft.Container(
        content=ft.Icon(ft.Icons.AUTO_AWESOME_ROUNDED, color=ft.Colors.WHITE, size=48),
        height=96,
        width=96,
        bgcolor="#26FFFFFF",
        border_radius=28,
        border=ft.border.all(1, "#66FFFFFF"),
        alignment=ft.alignment.center,
        scale=ft.Scale(0.85),
        animate_scale=ft.Animation(700, ft.AnimationCurve.EASE_OUT_BACK),
        opacity=0,
        animate_opacity=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
    )

    title = ft.Text(
        AppConstants.APP_NAME,
        size=26,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
        text_align=ft.TextAlign.CENTER,
    )

    subtitle = ft.Text(
        "Redesign your space with AI",
        color="#D9FFFFFF",
        text_align=ft.TextAlign.CENTER,
    )

    async def animate_and_navigate():
        # Trigger the fade/scale-in animation shortly after mount.
        await asyncio.sleep(0.05)
        logo.opacity = 1
        logo.scale = ft.Scale(1.0)
        page.update()

        await asyncio.sleep(AppConstants.SPLASH_DURATION_SEC)
        page.go(AppRoutes.HOME)

    page.run_task(animate_and_navigate)

    return ft.View(
        route=AppRoutes.SPLASH,
        padding=0,
        controls=[
            ft.Container(
                expand=True,
                gradient=AppColors.GRADIENT,
                alignment=ft.alignment.center,
                content=ft.Column(
                    [logo, ft.Container(height=24), title, ft.Container(height=8), subtitle],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    tight=True,
                ),
            )
        ],
    )
