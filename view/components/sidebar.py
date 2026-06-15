import flet as ft

from view.theme import ACCENT_GREEN, SIDEBAR_BLUE, TEXT_MUTED

ROUTE_MAP = {
    "Dashboard": "dashboard",
    "Dataset": "dataset",
    "Products": "products",
    "Customers": "customers",
    "Purchases": "purchases",
    "Recommendations": "recommendations",
    "Analytics": "analytics",
    "Algorithm Comparison": "algorithm-comparison",
}


def _nav_item(
    label: str,
    icon: ft.Icons,
    route: str,
    active_route: str,
    disabled: bool = False,
    on_navigate=None,
) -> ft.Container:
    active = route == active_route
    text_color = ft.Colors.WHITE if active else ft.Colors.with_opacity(0.7, ft.Colors.WHITE)
    bg_color = ft.Colors.with_opacity(0.15, ft.Colors.WHITE) if active else None

    def handle_click(_e):
        if not disabled and on_navigate:
            on_navigate(route)

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(
                    icon,
                    size=20,
                    color=ACCENT_GREEN if active else text_color,
                ),
                ft.Text(
                    label,
                    size=14,
                    weight=ft.FontWeight.W_500 if active else ft.FontWeight.NORMAL,
                    color=text_color,
                ),
            ],
            spacing=12,
        ),
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        border_radius=8,
        bgcolor=bg_color,
        opacity=0.5 if disabled else 1.0,
        on_click=None if disabled else handle_click,
        ink=not disabled,
    )


def Sidebar(
    active_route: str = "dashboard",
    on_navigate=None,
    on_logout=None,
) -> ft.Container:
    nav_items = [
        ("Dashboard", ft.Icons.DASHBOARD, "dashboard", False),
        ("Dataset", ft.Icons.TABLE_CHART, "dataset", False),
        ("Products", ft.Icons.INVENTORY_2, "products", False),
        ("Customers", ft.Icons.PEOPLE, "customers", False),
        ("Purchases", ft.Icons.SHOPPING_CART, "purchases", False),
        ("Recommendations", ft.Icons.RECOMMEND, "recommendations", False),
        ("Analytics", ft.Icons.ANALYTICS, "analytics", False),
        ("Algorithm Comparison", ft.Icons.SCIENCE, "algorithm-comparison", False),
    ]

    logout_item = _nav_item(
        label="Logout",
        icon=ft.Icons.LOGOUT,
        route="logout",
        active_route="",
        disabled=False,
        on_navigate=lambda _route: on_logout() if on_logout else None,
    )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Image(src="RecoMart.png", width=140),
                            ft.Text(
                                "Navigation",
                                size=11,
                                weight=ft.FontWeight.W_600,
                                color=TEXT_MUTED,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=ft.Padding.only(top=24, bottom=16),
                ),
                ft.Column(
                    controls=[
                        _nav_item(label, icon, route, active_route, disabled, on_navigate)
                        for label, icon, route, disabled in nav_items
                    ],
                    spacing=4,
                ),
                ft.Container(expand=True),
                logout_item,
                ft.Container(
                    content=ft.Text(
                        "v1.0 — Complete",
                        size=11,
                        color=ft.Colors.with_opacity(0.5, ft.Colors.WHITE),
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=ft.Padding.only(bottom=16),
                ),
            ],
            expand=True,
        ),
        width=240,
        bgcolor=SIDEBAR_BLUE,
        padding=ft.Padding.symmetric(horizontal=16),
    )
