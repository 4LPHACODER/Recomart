import flet as ft

from view.components.page_layout import AppPageLayout
from view.theme import PRIMARY_BLUE, TEXT_MUTED


class PlaceholderView:
    """Reusable placeholder page for modules under development."""

    def __init__(
        self,
        page: ft.Page,
        admin: dict,
        title: str,
        message: str,
        active_route: str,
        on_navigate,
        on_logout,
    ):
        self.page = page
        self.admin = admin
        self.title = title
        self.message = message
        self.active_route = active_route
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))

    def build(self) -> ft.Control:
        content = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.CONSTRUCTION, size=64, color=PRIMARY_BLUE),
                    ft.Text(
                        self.title,
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=PRIMARY_BLUE,
                    ),
                    ft.Text(
                        self.message,
                        size=14,
                        color=TEXT_MUTED,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=16,
            ),
            alignment=ft.Alignment.CENTER,
            expand=True,
        )

        return AppPageLayout(
            title=self.title,
            username=self.display_name,
            active_route=self.active_route,
            on_navigate=self.on_navigate,
            on_logout=self.on_logout,
            content=content,
        )
