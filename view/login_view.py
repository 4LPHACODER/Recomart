import flet as ft

from controller.auth_controller import AuthController
from model.logger import get_logger
from view.components.ui_helpers import show_snackbar
from view.theme import (
    ACCENT_GREEN,
    BG_LIGHT,
    CARD_WHITE,
    PRIMARY_BLUE,
    TEXT_MUTED,
)


class LoginView:
    def __init__(self, page: ft.Page, on_login_success):
        self.page = page
        self.on_login_success = on_login_success
        self.logger = get_logger("login_view")
        self.username_field = ft.TextField(
            label="Username",
            hint_text="Enter your username",
            prefix_icon=ft.Icons.PERSON_OUTLINE,
            border_radius=8,
            filled=True,
            bgcolor=BG_LIGHT,
        )
        self.password_field = ft.TextField(
            label="Password",
            hint_text="Enter your password",
            prefix_icon=ft.Icons.LOCK_OUTLINE,
            password=True,
            can_reveal_password=True,
            border_radius=8,
            filled=True,
            bgcolor=BG_LIGHT,
        )
        self.error_text = ft.Text("", size=13, color=ft.Colors.RED_400, visible=False)

    def build(self) -> ft.Control:
        login_button = ft.ElevatedButton(
            content="Sign In",
            icon=ft.Icons.LOGIN,
            bgcolor=ACCENT_GREEN,
            color=ft.Colors.WHITE,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=32, vertical=16),
            ),
            on_click=self._handle_login,
        )

        card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Image(src="RecoMart.png", width=220),
                    ft.Row(
                        controls=[
                            ft.Text("Reco", size=28, weight=ft.FontWeight.BOLD, color=PRIMARY_BLUE),
                            ft.Text("Mart", size=28, weight=ft.FontWeight.BOLD, color=ACCENT_GREEN),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Text(
                        "Retail Product Recommendation System",
                        size=14,
                        color=TEXT_MUTED,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Divider(height=24, color=ft.Colors.TRANSPARENT),
                    self.username_field,
                    self.password_field,
                    self.error_text,
                    login_button,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            width=420,
            bgcolor=CARD_WHITE,
            border_radius=16,
            padding=40,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=20,
                color=ft.Colors.with_opacity(0.1, ft.Colors.BLACK),
                offset=ft.Offset(0, 8),
            ),
        )

        return ft.Container(
            content=card,
            expand=True,
            alignment=ft.Alignment.CENTER,
            bgcolor=BG_LIGHT,
        )

    def _handle_login(self, _e):
        username = self.username_field.value or ""
        password = self.password_field.value or ""

        result = AuthController.login(username, password)

        if result["success"]:
            self.error_text.visible = False
            show_snackbar(self.page, result["message"], success=True)
            self.on_login_success(result["admin"])
        else:
            self.logger.warning("Login failed for user '%s': %s", username, result["message"])
            self.error_text.value = result["message"]
            self.error_text.visible = True
            show_snackbar(self.page, result["message"])

        self.page.update()
