"""
Application entry point.

Run with:  flet run main.py            (desktop)
           flet run --web main.py      (browser)
           flet build apk              (Android build, once ready)
"""

import sys
from pathlib import Path

# Force this file's own folder onto sys.path. Some launchers (notably
# `flet run`, depending on version/OS) execute main.py without adding
# its directory to sys.path the way plain `python main.py` does — which
# is what causes "ModuleNotFoundError: No module named 'app'" even
# though the app/ package sits right next to this file.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import flet as ft

from app.core.constants.app_constants import AppRoutes
from app.core.router.app_router import build_view
from app.core.theme.app_theme import AppTheme


def main(page: ft.Page) -> None:
    page.title = "AI Interior Designer"
    AppTheme.apply(page)

    def route_change(e: ft.RouteChangeEvent) -> None:
        page.views.clear()
        page.views.append(build_view(page, page.route))
        page.update()

    def view_pop(e: ft.ViewPopEvent) -> None:
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go(AppRoutes.SPLASH)


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
