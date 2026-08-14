"""
Centralized color palette for the app.

Every screen should import colors from here instead of hardcoding hex
values, so the whole app's look stays consistent and easy to re-theme.
"""

import flet as ft


class AppColors:
    # Brand
    PRIMARY = "#6C63FF"
    PRIMARY_DARK = "#4B45B2"
    ACCENT = "#00D2A8"

    # Light theme surfaces
    LIGHT_BACKGROUND = "#F5F6FA"
    LIGHT_SURFACE = "#FFFFFF"
    LIGHT_SURFACE_VARIANT = "#EDEFF7"

    # Dark theme surfaces
    DARK_BACKGROUND = "#0E0E12"
    DARK_SURFACE = "#1A1A22"
    DARK_SURFACE_VARIANT = "#23232D"

    # Text
    LIGHT_TEXT_PRIMARY = "#1C1C28"
    LIGHT_TEXT_SECONDARY = "#6E6E82"
    DARK_TEXT_PRIMARY = "#F5F5F7"
    DARK_TEXT_SECONDARY = "#A0A0B2"

    # Status
    SUCCESS = "#34C759"
    WARNING = "#FFB020"
    ERROR = "#FF3B30"

    # Glassmorphism helpers (ARGB hex for opacity)
    GLASS_FILL_LIGHT = "#8CFFFFFF"
    GLASS_FILL_DARK = "#14FFFFFF"
    GLASS_BORDER_LIGHT = "#59FFFFFF"
    GLASS_BORDER_DARK = "#1FFFFFFF"

    GRADIENT = ft.LinearGradient(
        begin=ft.alignment.top_left,
        end=ft.alignment.bottom_right,
        colors=[PRIMARY, PRIMARY_DARK],
    )
