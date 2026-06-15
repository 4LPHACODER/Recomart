import flet as ft

from controller.recommendation_controller import RecommendationController
from model.demo_data_generator import DemoDataGenerator
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import build_data_card, build_empty_state, build_no_records_panel, build_view_error_page, show_snackbar
from view.theme import ACCENT_GREEN, PRIMARY_BLUE, TEXT_DARK, TEXT_MUTED


class RecommendationView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.content_results = ft.Container(expand=True)
        self.collab_results = ft.Container(expand=True)
        self.loading_indicator = ft.ProgressRing(visible=False, width=28, height=28)

    def build(self) -> ft.Control:
        try:
            return self._build_page()
        except Exception as exc:
            return build_view_error_page(
                title="Recommendation Dashboard",
                username=self.display_name,
                active_route="recommendations",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _build_page(self) -> ft.Control:
        products_result = RecommendationController.get_products_for_selection()
        customers_result = RecommendationController.get_customers_for_selection()

        product_options = [
            ft.DropdownOption(key=str(p["id"]), text=f"{p['product_code']} — {p['product_name']}")
            for p in products_result.get("data", [])
        ]
        customer_options = [
            ft.DropdownOption(key=str(c["id"]), text=f"{c['customer_code']} — {c['full_name']}")
            for c in customers_result.get("data", [])
        ]
        has_catalog = bool(product_options and customer_options)

        if not has_catalog:
            body = build_no_records_panel(
                "Products and customers are required before generating recommendations.",
                on_generate_demo=self._generate_demo_data,
            )
            return AppPageLayout(
                title="Recommendation Dashboard",
                username=self.display_name,
                active_route="recommendations",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )

        self.content_product_dropdown = ft.Dropdown(
            label="Select Product",
            options=product_options,
            width=320,
            border_radius=8,
            filled=True,
        )
        self.content_limit_field = ft.TextField(
            label="Limit",
            value="5",
            width=100,
            border_radius=8,
            filled=True,
        )
        self.collab_customer_dropdown = ft.Dropdown(
            label="Select Customer",
            options=customer_options,
            width=320,
            border_radius=8,
            filled=True,
        )
        self.collab_limit_field = ft.TextField(
            label="Limit",
            value="5",
            width=100,
            border_radius=8,
            filled=True,
        )

        self._render_results(self.content_results, [])
        self._render_results(self.collab_results, [])

        content_card = self._build_section_card(
            title="Content-Based Recommendation",
            subtitle="Find products similar to the selected item using category, brand, price, and rating.",
            controls_row=ft.Row(
                controls=[
                    self.content_product_dropdown,
                    self.content_limit_field,
                    ft.ElevatedButton(
                        content="Generate",
                        icon=ft.Icons.AUTO_AWESOME,
                        bgcolor=PRIMARY_BLUE,
                        color=ft.Colors.WHITE,
                        on_click=self._generate_content_based,
                    ),
                ],
                spacing=12,
                wrap=True,
            ),
            results_container=self.content_results,
        )

        collab_card = self._build_section_card(
            title="Collaborative Recommendation",
            subtitle="Recommend products based on similar customers' purchase history.",
            controls_row=ft.Row(
                controls=[
                    self.collab_customer_dropdown,
                    self.collab_limit_field,
                    ft.ElevatedButton(
                        content="Generate",
                        icon=ft.Icons.GROUPS,
                        bgcolor=ACCENT_GREEN,
                        color=ft.Colors.WHITE,
                        on_click=self._generate_collaborative,
                    ),
                ],
                spacing=12,
                wrap=True,
            ),
            results_container=self.collab_results,
        )

        body = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            "Generate product recommendations using machine learning techniques.",
                            size=13,
                            color=TEXT_MUTED,
                            expand=True,
                        ),
                        self.loading_indicator,
                    ],
                ),
                content_card,
                collab_card,
            ],
            spacing=20,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )

        return AppPageLayout(
            title="Recommendation Dashboard",
            username=self.display_name,
            active_route="recommendations",
            on_navigate=self.on_navigate,
            on_logout=self.on_logout,
            content=body,
        )

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("recommendations")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _build_section_card(self, title, subtitle, controls_row, results_container):
        return build_data_card(
            ft.Column(
                controls=[
                    ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color=PRIMARY_BLUE),
                    ft.Text(subtitle, size=13, color=TEXT_MUTED),
                    controls_row,
                    results_container,
                ],
                spacing=16,
                expand=True,
            )
        )

    def _set_loading(self, loading: bool) -> None:
        self.loading_indicator.visible = loading
        self.page.update()

    def _generate_content_based(self, _e):
        if not self.content_product_dropdown.value:
            show_snackbar(self.page, "Please select a product.")
            return

        self._set_loading(True)
        result = RecommendationController.generate_content_based(
            self.content_product_dropdown.value,
            self.content_limit_field.value or "5",
        )
        self._set_loading(False)

        if result["success"]:
            self._render_results(self.content_results, result.get("data", []))
            show_snackbar(self.page, result["message"], success=True)
        else:
            self._render_results(self.content_results, [])
            show_snackbar(self.page, result["message"])

    def _generate_collaborative(self, _e):
        if not self.collab_customer_dropdown.value:
            show_snackbar(self.page, "Please select a customer.")
            return

        self._set_loading(True)
        result = RecommendationController.generate_collaborative(
            self.collab_customer_dropdown.value,
            self.collab_limit_field.value or "5",
        )
        self._set_loading(False)

        if result["success"]:
            self._render_results(self.collab_results, result.get("data", []))
            show_snackbar(self.page, result["message"], success=True)
        else:
            self._render_results(self.collab_results, [])
            show_snackbar(self.page, result["message"])

    def _render_results(self, container: ft.Container, recommendations: list[dict]) -> None:
        if not recommendations:
            container.content = build_empty_state(
                "No recommendations yet. Select an item and click Generate."
            )
            self.page.update()
            return

        rows = []
        for item in recommendations:
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item.get("product_name", ""))),
                        ft.DataCell(ft.Text(item.get("category", ""))),
                        ft.DataCell(ft.Text(item.get("brand", ""))),
                        ft.DataCell(ft.Text(f"${item.get('unit_price', 0):.2f}")),
                        ft.DataCell(ft.Text(str(item.get("rating") or "N/A"))),
                        ft.DataCell(
                            ft.Text(f"{item.get('recommendation_score', 0):.4f}")
                        ),
                    ]
                )
            )

        container.content = ft.Column(
            controls=[
                ft.DataTable(
                    columns=[
                        ft.DataColumn(ft.Text("Product")),
                        ft.DataColumn(ft.Text("Category")),
                        ft.DataColumn(ft.Text("Brand")),
                        ft.DataColumn(ft.Text("Price")),
                        ft.DataColumn(ft.Text("Rating")),
                        ft.DataColumn(ft.Text("Score")),
                    ],
                    rows=rows,
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.BLACK)),
                    heading_row_color=ft.Colors.with_opacity(0.05, PRIMARY_BLUE),
                )
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        self.page.update()
