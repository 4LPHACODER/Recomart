import flet as ft

from controller.dataset_controller import DatasetController
from model.demo_data_generator import DemoDataGenerator
from model.startup_service import StartupService
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import build_view_error_page, format_currency, section_title, show_snackbar
from view.theme import ACCENT_GREEN, CARD_WHITE, PRIMARY_BLUE, TEXT_DARK, TEXT_MUTED


class DatasetView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.loading_indicator = ft.ProgressRing(visible=False, width=28, height=28)

    def build(self) -> ft.Control:
        try:
            return self._build_page()
        except Exception as exc:
            return build_view_error_page(
                title="Dataset Management",
                username=self.display_name,
                active_route="dataset",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _merged_status(self) -> dict:
        return {**StartupService.get_status(), **DemoDataGenerator.get_db_counts()}

    def _build_page(self) -> ft.Control:
        merged = self._merged_status()

        import_button = ft.ElevatedButton(
            content="Import Online Retail",
            icon=ft.Icons.UPLOAD_FILE,
            bgcolor=PRIMARY_BLUE,
            color=ft.Colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
            on_click=self._import_online_retail,
        )
        refresh_button = ft.ElevatedButton(
            content="Refresh DB Counts",
            icon=ft.Icons.REFRESH,
            bgcolor=ACCENT_GREEN,
            color=ft.Colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
            on_click=self._refresh_counts,
        )

        sections: list[ft.Control] = [
            ft.Row(
                controls=[
                    ft.Text(
                        "Dataset Management",
                        size=16,
                        weight=ft.FontWeight.W_600,
                        color=PRIMARY_BLUE,
                    ),
                    self.loading_indicator,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Text(
                "RecoMart uses database demo data by default (20 products, 20 customers, 100 purchases). "
                "Import Online Retail only when you need the full dataset.",
                size=13,
                color=TEXT_MUTED,
            ),
            self._status_banner(merged),
            self._summary_row(merged),
            ft.Row(
                controls=[import_button, refresh_button],
                spacing=12,
                wrap=True,
                run_spacing=12,
            ),
            self._info_card(
                "Demo data is stored in the database. "
                "Use Import Online Retail to optionally load the full Excel dataset."
            ),
        ]

        body = ft.ListView(
            controls=sections,
            spacing=16,
            expand=True,
            padding=0,
        )

        return AppPageLayout(
            title="Dataset Management",
            username=self.display_name,
            active_route="dataset",
            on_navigate=self.on_navigate,
            on_logout=self.on_logout,
            content=body,
        )

    def _status_banner(self, status: dict) -> ft.Container:
        has_data = status.get("products_in_db", 0) > 0
        if has_data:
            bgcolor = ft.Colors.with_opacity(0.12, ACCENT_GREEN)
            icon = ft.Icons.CHECK_CIRCLE
            icon_color = ACCENT_GREEN
            title = "Demo Data Available"
        else:
            bgcolor = ft.Colors.with_opacity(0.12, ft.Colors.ORANGE)
            icon = ft.Icons.INFO_OUTLINE
            icon_color = ft.Colors.ORANGE_700
            title = "No Demo Data Yet"

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(icon, color=icon_color, size=28),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=15, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                            ft.Text(status.get("message", ""), size=12, color=TEXT_MUTED),
                        ],
                        spacing=2,
                    ),
                ],
                spacing=12,
            ),
            bgcolor=bgcolor,
            border_radius=10,
            padding=16,
        )

    def _summary_row(self, status: dict) -> ft.Row:
        cards = [
            ("Products in DB", f"{status.get('products_in_db', 0):,}"),
            ("Customers in DB", f"{status.get('customers_in_db', 0):,}"),
            ("Purchases in DB", f"{status.get('purchases_in_db', 0):,}"),
            ("Total Sales", format_currency(status.get("total_sales", 0))),
        ]
        return ft.Row(
            controls=[
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(value, size=20, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                            ft.Text(label, size=12, color=TEXT_MUTED),
                        ],
                        spacing=4,
                    ),
                    bgcolor=CARD_WHITE,
                    border_radius=10,
                    padding=16,
                    width=200,
                    shadow=ft.BoxShadow(
                        spread_radius=0,
                        blur_radius=8,
                        color=ft.Colors.with_opacity(0.06, ft.Colors.BLACK),
                        offset=ft.Offset(0, 2),
                    ),
                )
                for label, value in cards
            ],
            spacing=12,
            wrap=True,
            run_spacing=12,
        )

    def _info_card(self, message: str) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                controls=[
                    section_title("Dataset Info"),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.INBOX_OUTLINED, size=32, color=TEXT_MUTED),
                            ft.Text(message, size=14, color=TEXT_MUTED),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                ],
                spacing=12,
            ),
            bgcolor=CARD_WHITE,
            border_radius=12,
            padding=20,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=12,
                color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
                offset=ft.Offset(0, 4),
            ),
        )

    def _set_loading(self, loading: bool) -> None:
        self.loading_indicator.visible = loading
        self.page.update()

    def _import_online_retail(self, _e=None):
        self._set_loading(True)

        def run_import():
            result = DatasetController.import_online_retail_dataset()
            self._set_loading(False)
            show_snackbar(
                self.page,
                result["message"],
                success=result.get("success", False),
            )
            self.on_navigate("dataset")

        self.page.run_thread(run_import)

    def _refresh_counts(self, _e=None):
        result = StartupService.refresh_dataset()
        show_snackbar(self.page, result["message"], success=result["success"])
        self.on_navigate("dataset")
