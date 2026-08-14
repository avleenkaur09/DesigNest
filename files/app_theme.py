"""
Applies the app's visual theme to a Flet Page.

Call `AppTheme.apply(page)` once at startup. Every screen then reads its
styling from `page.theme` / `page.theme_mode` rather than hardcoding
fonts or colors, so switching themes only ever requires editing this file.
"""

import flet as ft

from app.core.theme.app_colors import AppColors


class AppTheme:
    @staticmethod
    def _build(color_scheme_seed: str) -> ft.Theme:
        return ft.Theme(
            color_scheme_seed=color_scheme_seed,
            font_family="Poppins",
            use_material3=True,
            visual_density=ft.VisualDensity.COMFORTABLE,
            elevated_button_theme=ft.ElevatedButtonTheme(
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=18),
                    padding=ft.padding.symmetric(vertical=16, horizontal=24),
                    bgcolor=AppColors.PRIMARY,
                    color=ft.Colors.WHITE,
                )
            ),
            card_theme=ft.CardTheme(
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=24),
            ),
        )

    @staticmethod
    def apply(page: ft.Page) -> None:
        page.theme = AppTheme._build(AppColors.PRIMARY)
        page.dark_theme = AppTheme._build(AppColors.PRIMARY)
        page.theme_mode = ft.ThemeMode.SYSTEM
        page.bgcolor = AppColors.LIGHT_BACKGROUND
        # NOTE: "Poppins" is set as the theme font family above, but no
        # .ttf file is bundled yet — Flet falls back to the platform
        # default font until you drop real font files in assets/fonts/
        # and register them here via page.fonts = {"Poppins": "fonts/Poppins-Regular.ttf"}.
        page.padding = 0
