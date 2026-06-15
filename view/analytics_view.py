import flet as ft

from controller.analytics_controller import AnalyticsController
from model.demo_data_generator import DemoDataGenerator
from view.components.cards import StatCard
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import (
    build_data_card,
    build_empty_state,
    build_no_records_panel,
    build_simple_table,
    build_view_error_page,
    format_currency,
    section_title,
    secondary_button,
    show_snackbar,
)
from view.theme import ACCENT_GREEN, PRIMARY_BLUE, TEXT_MUTED


class AnalyticsView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.content_area = ft.Column(spacing=20, expand=True, scroll=ft.ScrollMode.AUTO)
        self.loading = ft.ProgressRing(visible=False, width=28, height=28)

    def build(self) -> ft.Control:
        try:
            self._load_analytics()

            body = ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "Sales, customer, and recommendation insights",
                                size=13,
                                color=TEXT_MUTED,
                                expand=True,
                            ),
                            self.loading,
                            secondary_button("Refresh", ft.Icons.REFRESH, self._load_analytics),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    self.content_area,
                ],
                spacing=16,
                expand=True,
            )

            return AppPageLayout(
                title="Analytics",
                username=self.display_name,
                active_route="analytics",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )
        except Exception as exc:
            return build_view_error_page(
                title="Analytics",
                username=self.display_name,
                active_route="analytics",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("analytics")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _load_analytics(self, _e=None):
        self.loading.visible = True
        self.page.update()

        result = AnalyticsController.get_dashboard_analytics()
        self.loading.visible = False

        if not result["success"]:
            self.content_area.controls = [
                build_no_records_panel(result["message"], on_generate_demo=self._generate_demo_data)
            ]
            show_snackbar(self.page, result["message"])
            self.page.update()
            return

        data = result["data"]
        if data.get("total_purchases", 0) == 0:
            self.content_area.controls = [
                build_no_records_panel(
                    "No analytics data available yet.",
                    on_generate_demo=self._generate_demo_data,
                )
            ]
            self.page.update()
            return
        self.content_area.controls = [
            ft.Row(
                controls=[
                    StatCard("Total Sales", format_currency(data["total_sales"]), ft.Icons.PAYMENTS, PRIMARY_BLUE, expand=True),
                    StatCard("Total Purchases", f"{data['total_purchases']:,}", ft.Icons.SHOPPING_CART, ACCENT_GREEN, expand=True),
                    StatCard("Avg Order Value", format_currency(data["average_order_value"]), ft.Icons.ANALYTICS, PRIMARY_BLUE, expand=True),
                    StatCard("Recommendations", f"{data['total_recommendations']:,}", ft.Icons.RECOMMEND, ACCENT_GREEN, expand=True),
                ],
                spacing=16,
            ),
            self._table_section("Top Products", self._product_rows(data.get("top_products", []))),
            self._table_section("Top Customers", self._customer_rows(data.get("top_customers", []))),
            self._table_section("Category Summary", self._category_rows(data.get("category_summary", []))),
            self._table_section("Monthly Sales", self._monthly_rows(data.get("monthly_sales", []))),
            self._table_section("Recommendation Summary", self._recommendation_rows(data.get("recommendation_summary", {}))),
        ]
        self.page.update()

    def _table_section(self, title: str, table: ft.Control) -> ft.Control:
        return build_data_card(
            ft.Column(controls=[section_title(title), table], spacing=12, expand=True)
        )

    def _product_rows(self, items: list) -> ft.Control:
        if not items:
            return build_empty_state("No product sales data available.")
        return build_simple_table(
            ["Product", "Code", "Category", "Qty Sold", "Sales"],
            [
                [
                    item["product_name"],
                    item["product_code"],
                    item["category"],
                    str(item["total_quantity"]),
                    format_currency(item["total_sales"]),
                ]
                for item in items
            ],
        )

    def _customer_rows(self, items: list) -> ft.Control:
        if not items:
            return build_empty_state("No customer activity data available.")
        return build_simple_table(
            ["Customer", "Code", "Purchases", "Total Spent"],
            [
                [
                    item["full_name"],
                    item["customer_code"],
                    str(item["purchase_count"]),
                    format_currency(item["total_spent"]),
                ]
                for item in items
            ],
        )

    def _category_rows(self, items: list) -> ft.Control:
        if not items:
            return build_empty_state("No category data available.")
        return build_simple_table(
            ["Category", "Purchases", "Sales"],
            [
                [item["category"], str(item["purchase_count"]), format_currency(item["total_sales"])]
                for item in items
            ],
        )

    def _monthly_rows(self, items: list) -> ft.Control:
        if not items:
            return build_empty_state("No monthly sales data available.")
        return build_simple_table(
            ["Month", "Total Sales"],
            [[item["month"], format_currency(item["total_sales"])] for item in items],
        )

    def _recommendation_rows(self, summary: dict) -> ft.Control:
        items = summary.get("by_algorithm", [])
        if not items:
            return build_empty_state("No recommendations generated yet.")
        return build_simple_table(
            ["Algorithm", "Count", "Avg Score"],
            [
                [item["algorithm_type"], str(item["count"]), f"{item['average_score']:.4f}"]
                for item in items
            ],
        )
