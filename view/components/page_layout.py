import flet as ft

from view.components.header import Header
from view.components.sidebar import Sidebar
from view.theme import BG_LIGHT


def AppPageLayout(
    title: str,
    username: str,
    active_route: str,
    on_navigate,
    on_logout,
    content: ft.Control,
) -> ft.Row:
    return ft.Row(
        controls=[
            Sidebar(
                active_route=active_route,
                on_navigate=on_navigate,
                on_logout=on_logout,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        Header(title=title, username=username),
                        ft.Container(
                            content=content,
                            padding=32,
                            expand=True,
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
                expand=True,
                bgcolor=BG_LIGHT,
            ),
        ],
        spacing=0,
        expand=True,
    )
