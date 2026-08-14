"""
Home dashboard view: the main screen after Splash.

Composes a hero banner (driving the user toward uploading a room) and
a quick-actions grid (Saved Designs / Cart / Order History). Entry
point to every other feature.
"""

import flet as ft

from app.core.constants.app_constants import AppConstants, AppRoutes
from app.core.theme.app_colors import AppColors
from app.core.widgets.glass_card import GlassCard


def _home_banner(page: ft.Page) -> ft.Control:
    return ft.Container(
        padding=24,
        border_radius=28,
        gradient=AppColors.GRADIENT,
        content=ft.Column(
            [
                ft.Text(
                    "Turn any room into\nyour dream space",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE,
                ),
                ft.Container(height=8),
                ft.Text(
                    "Upload a photo and let AI redesign it for you.",
                    color="#E6FFFFFF",
                ),
                ft.Container(height=20),
                ft.ElevatedButton(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.CAMERA_ALT_ROUNDED, color=AppColors.PRIMARY),
                            ft.Text("Upload a Room", color=AppColors.PRIMARY),
                        ],
                        spacing=8,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.WHITE,
                    on_click=lambda e: page.go(AppRoutes.UPLOAD_ROOM),
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _quick_action_card(page: ft.Page, icon: str, label: str, route: str) -> ft.Control:
    return GlassCard(
        padding=20,
        on_click=lambda e: page.go(route),
        content=ft.Column(
            [
                ft.Icon(icon, size=28, color=AppColors.PRIMARY),
                ft.Container(height=10),
                ft.Text(label, text_align=ft.TextAlign.CENTER, size=13),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            tight=True,
        ),
    )


def HomeView(page: ft.Page) -> ft.View:
    quick_actions = ft.ResponsiveRow(
        [
            ft.Container(
                _quick_action_card(
                    page, ft.Icons.BOOKMARK_BORDER_ROUNDED, "Saved\nDesigns", AppRoutes.SAVED_DESIGNS
                ),
                col=4,
            ),
            ft.Container(
                _quick_action_card(page, ft.Icons.SHOPPING_CART_OUTLINED, "Cart", AppRoutes.CART),
                col=4,
            ),
            ft.Container(
                _quick_action_card(
                    page, ft.Icons.RECEIPT_LONG_OUTLINED, "Order\nHistory", AppRoutes.ORDER_HISTORY
                ),
                col=4,
            ),
        ],
        spacing=AppConstants.SPACE_MD,
        run_spacing=AppConstants.SPACE_MD,
    )

    return ft.View(
        route=AppRoutes.HOME,
        appbar=ft.AppBar(
            title=ft.Text(AppConstants.APP_NAME),
            actions=[
                ft.IconButton(
                    icon=ft.Icons.PERSON_OUTLINE_ROUNDED,
                    on_click=lambda e: page.go(AppRoutes.PROFILE),
                )
            ],
        ),
        padding=AppConstants.SPACE_MD,
        controls=[
            ft.Column(
                [
                    _home_banner(page),
                    ft.Container(height=AppConstants.SPACE_LG),
                    ft.Text("Quick Actions", size=18, weight=ft.FontWeight.W_600),
                    ft.Container(height=AppConstants.SPACE_MD),
                    quick_actions,
                ],
                scroll=ft.ScrollMode.AUTO,
            )
        ],
    )
