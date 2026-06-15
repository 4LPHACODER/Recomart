import flet as ft

from view.theme import ACCENT_GREEN, CARD_WHITE, PRIMARY_BLUE, TEXT_DARK, TEXT_MUTED


def StatCard(
    title: str,
    value: str,
    icon: ft.Icons,
    accent_color: str = PRIMARY_BLUE,
    subtitle: str = "",
    expand: bool = False,
) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, color=accent_color, size=24),
                    width=48,
                    height=48,
                    border_radius=12,
                    bgcolor=ft.Colors.with_opacity(0.09, accent_color),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(
                    value,
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT_DARK,
                ),
                ft.Text(
                    title,
                    size=13,
                    color=TEXT_MUTED,
                ),
                *(
                    [ft.Text(subtitle, size=11, color=TEXT_MUTED)]
                    if subtitle
                    else []
                ),
            ],
            spacing=12,
        ),
        bgcolor=CARD_WHITE,
        border_radius=12,
        padding=24,
        width=210 if not expand else None,
        expand=expand,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
            offset=ft.Offset(0, 4),
        ),
    )
