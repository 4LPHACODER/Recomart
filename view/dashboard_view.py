import flet as ft

from controller.dashboard_controller import DashboardController
from model.demo_data_generator import DemoDataGenerator
from view.components.cards import StatCard
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import (
    build_error_card,
    build_no_records_panel,
    build_view_error_page,
    format_currency,
    primary_button,
    section_title,
    secondary_button,
    show_snackbar,
)
from view.theme import ACCENT_GREEN, CARD_WHITE, PRIMARY_BLUE, TEXT_MUTED


class DashboardView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))

    def build(self) -> ft.Control:
        try:
            return self._build_page()
        except Exception as exc:
            return build_view_error_page(
                title="Dashboard",
                username=self.display_name,
                active_route="dashboard",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _build_page(self) -> ft.Control:
        overview, load_error = self._load_overview()

        if load_error:
            return AppPageLayout(
                title="Dashboard",
                username=self.display_name,
                active_route="dashboard",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=build_error_card("Dashboard Error", load_error),
            )

        has_data = overview.get("total_products", 0) > 0
        sections: list[ft.Control] = [
            ft.Text(
                f"Welcome back, {self.display_name}",
                size=24,
                weight=ft.FontWeight.BOLD,
                color=PRIMARY_BLUE,
            ),
            ft.Text(
                "Your retail command center — live stats from the database.",
                size=14,
                color=TEXT_MUTED,
            ),
        ]

        if not has_data:
            sections.append(
                build_no_records_panel(
                    "No Data Available",
                    on_generate_demo=self._generate_demo_data,
                )
            )
        else:
            sections.extend(self._build_dashboard_sections(overview))

        content = ft.ListView(
            controls=sections,
            spacing=20,
            expand=True,
            padding=0,
        )

        return AppPageLayout(
            title="Dashboard",
            username=self.display_name,
            active_route="dashboard",
            on_navigate=self.on_navigate,
            on_logout=self.on_logout,
            content=content,
        )

    def _build_dashboard_sections(self, overview: dict) -> list[ft.Control]:
        quick_actions = ft.Row(
            controls=[
                secondary_button("Manage Products", ft.Icons.INVENTORY_2, lambda _: self.on_navigate("products")),
                secondary_button("Manage Customers", ft.Icons.PEOPLE, lambda _: self.on_navigate("customers")),
                primary_button("Record Purchase", ft.Icons.ADD_SHOPPING_CART, lambda _: self.on_navigate("purchases")),
                secondary_button("Recommendations", ft.Icons.RECOMMEND, lambda _: self.on_navigate("recommendations")),
                secondary_button("Analytics", ft.Icons.ANALYTICS, lambda _: self.on_navigate("analytics")),
            ],
            spacing=12,
            wrap=True,
            run_spacing=12,
        )

        return [
            ft.Row(
                controls=[
                    StatCard(
                        "Total Products",
                        f"{overview.get('total_products', 0):,}",
                        ft.Icons.INVENTORY_2,
                        PRIMARY_BLUE,
                    ),
                    StatCard(
                        "Total Customers",
                        f"{overview.get('total_customers', 0):,}",
                        ft.Icons.PEOPLE,
                        ACCENT_GREEN,
                    ),
                    StatCard(
                        "Total Purchases",
                        f"{overview.get('total_purchases', 0):,}",
                        ft.Icons.SHOPPING_CART,
                        PRIMARY_BLUE,
                    ),
                ],
                spacing=16,
            ),
            ft.Row(
                controls=[
                    StatCard(
                        "Total Sales",
                        format_currency(overview.get("total_sales", 0)),
                        ft.Icons.PAYMENTS,
                        ACCENT_GREEN,
                    ),
                    StatCard(
                        "Recommendations Generated",
                        f"{overview.get('total_recommendations', 0):,}",
                        ft.Icons.RECOMMEND,
                        PRIMARY_BLUE,
                    ),
                ],
                spacing=16,
            ),
            self._card(
                "Recent Purchases",
                self._purchase_table(overview.get("recent_purchases", [])),
            ),
            self._card(
                "Top Selling Products",
                self._product_table(overview.get("top_products", [])),
            ),
            self._card(
                "Top Customers",
                self._customer_table(overview.get("top_customers", [])),
            ),
            self._card("Quick Actions", quick_actions),
        ]

    def _card(self, title: str, body: ft.Control) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                controls=[section_title(title), body],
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

    def _table(self, columns: list[str], rows: list[list[str]]) -> ft.Control:
        if not rows:
            return ft.Text("No data available yet.", size=14, color=TEXT_MUTED)
        return ft.DataTable(
            columns=[ft.DataColumn(ft.Text(col)) for col in columns],
            rows=[
                ft.DataRow(cells=[ft.DataCell(ft.Text(str(cell))) for cell in row])
                for row in rows
            ],
            border=ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.BLACK)),
            heading_row_color=ft.Colors.with_opacity(0.05, PRIMARY_BLUE),
        )

    def _purchase_table(self, purchases: list) -> ft.Control:
        rows = []
        for purchase in purchases:
            date_val = purchase.get("purchase_date")
            date_text = (
                date_val.strftime("%Y-%m-%d")
                if hasattr(date_val, "strftime")
                else str(date_val or "—")
            )
            rows.append([
                purchase.get("invoice_no", ""),
                purchase.get("customer_name", "—"),
                purchase.get("product_name", "—"),
                str(purchase.get("quantity", 0)),
                format_currency(purchase.get("total_price", 0)),
                date_text,
            ])
        return self._table(
            ["Invoice", "Customer", "Product", "Quantity", "Total", "Date"],
            rows,
        )

    def _product_table(self, products: list) -> ft.Control:
        return self._table(
            ["Product", "Units Sold", "Revenue"],
            [
                [
                    item["product_name"],
                    str(item["total_quantity"]),
                    format_currency(item["total_sales"]),
                ]
                for item in products
            ],
        )

    def _customer_table(self, customers: list) -> ft.Control:
        return self._table(
            ["Customer", "Orders", "Amount Spent"],
            [
                [
                    item["full_name"],
                    str(item["purchase_count"]),
                    format_currency(item["total_spent"]),
                ]
                for item in customers
            ],
        )

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("dashboard")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _load_overview(self) -> tuple[dict, str | None]:
        try:
            result = DashboardController.get_dashboard_overview()
            if result["success"]:
                return result["data"], None
            return self._empty_overview(), result.get("message", "Could not load dashboard data.")
        except Exception as exc:
            return self._empty_overview(), str(exc)

    @staticmethod
    def _empty_overview() -> dict:
        return {
            "total_products": 0,
            "total_customers": 0,
            "total_purchases": 0,
            "total_recommendations": 0,
            "total_sales": 0,
            "recent_purchases": [],
            "top_products": [],
            "top_customers": [],
        }
