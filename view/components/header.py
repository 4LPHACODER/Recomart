import flet as ft

from view.theme import ACCENT_GREEN, BORDER_LIGHT, CARD_WHITE, TEXT_DARK, TEXT_MUTED


def Header(title: str = "Dashboard", username: str = "Admin") -> ft.Container:
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=24,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT_DARK,
                        ),
                        ft.Text(
                            "Retail Product Recommendation System",
                            size=13,
                            color=TEXT_MUTED,
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        ft.Text(
                            f"Welcome, {username}",
                            size=14,
                            color=TEXT_MUTED,
                        ),
                        ft.Container(
                            content=ft.Icon(ft.Icons.PERSON, color=ACCENT_GREEN, size=20),
                            width=40,
                            height=40,
                            border_radius=20,
                            bgcolor=f"{ACCENT_GREEN}20",
                            alignment=ft.Alignment.CENTER,
                        ),
                    ],
                    spacing=12,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=CARD_WHITE,
        padding=ft.Padding.symmetric(horizontal=32, vertical=20),
        border=ft.Border.only(bottom=ft.BorderSide(1, BORDER_LIGHT)),
    )
