"""
Single source of truth for app navigation.

`build_view(page, route)` maps every AppRoutes path to its view
builder. Features not yet implemented in the current phase resolve to
ComingSoonView, so the whole app stays navigable and runs cleanly at
every phase rather than having dangling/missing routes.
"""

import flet as ft

from app.core.constants.app_constants import AppRoutes
from app.core.widgets.coming_soon_view import ComingSoonView
from app.features.home.home_view import HomeView
from app.features.splash.splash_view import SplashView

_COMING_SOON_TITLES = {
    AppRoutes.LOGIN: "Login",
    AppRoutes.REGISTER: "Register",
    AppRoutes.UPLOAD_ROOM: "Upload Room",
    AppRoutes.RESULT: "Result",
    AppRoutes.FURNITURE: "Furniture",
    AppRoutes.PRODUCT_DETAILS: "Product Details",
    AppRoutes.CART: "Cart",
    AppRoutes.CHECKOUT: "Checkout",
    AppRoutes.PROFILE: "Profile",
    AppRoutes.SETTINGS: "Settings",
    AppRoutes.SAVED_DESIGNS: "Saved Designs",
    AppRoutes.ORDER_HISTORY: "Order History",
}


def build_view(page: ft.Page, route: str) -> ft.View:
    if route == AppRoutes.SPLASH:
        return SplashView(page)
    if route == AppRoutes.HOME:
        return HomeView(page)
    if route in _COMING_SOON_TITLES:
        return ComingSoonView(page, _COMING_SOON_TITLES[route])

    # Unknown route — fall back to Home rather than a blank screen.
    return HomeView(page)
