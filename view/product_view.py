import flet as ft

from controller.product_controller import ProductController
from model.demo_data_generator import DemoDataGenerator
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import (
    action_icon_button,
    build_data_card,
    build_no_records_panel,
    build_toolbar,
    build_view_error_page,
    show_confirm_dialog,
    show_snackbar,
    styled_text_field,
)
from view.theme import ACCENT_GREEN, PRIMARY_BLUE, TEXT_MUTED


class ProductView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.products: list[dict] = []
        self.table_container = ft.Container(expand=True)
        self.search_field = ft.TextField(
            hint_text="Search products by code, name, category, or brand...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=8,
            filled=True,
            expand=True,
            on_change=self._handle_search,
        )

    def build(self) -> ft.Control:
        try:
            self._load_products()
            body = ft.Column(
                controls=[
                    build_toolbar(self.search_field, "Add Product", self._open_add_dialog),
                    build_data_card(self.table_container),
                ],
                expand=True,
            )
            return AppPageLayout(
                title="Product Management",
                username=self.display_name,
                active_route="products",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )
        except Exception as exc:
            return build_view_error_page(
                title="Product Management",
                username=self.display_name,
                active_route="products",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _load_products(self) -> None:
        result = ProductController.get_all_products()
        if result["success"]:
            self.products = result.get("data", [])
        else:
            self.products = []
            show_snackbar(self.page, result["message"])
        self._render_table()

    def _handle_search(self, _e) -> None:
        keyword = self.search_field.value or ""
        result = ProductController.search_products(keyword)
        if result["success"]:
            self.products = result.get("data", [])
            self._render_table()
        else:
            show_snackbar(self.page, result["message"])

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("products")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _render_table(self) -> None:
        if not self.products:
            self.table_container.content = build_no_records_panel(
                "Add products manually or generate demo data to get started.",
                on_generate_demo=self._generate_demo_data,
            )
            self.page.update()
            return

        rows = []
        for product in self.products:
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(product.get("product_code", ""))),
                        ft.DataCell(ft.Text(product.get("product_name", ""))),
                        ft.DataCell(ft.Text(product.get("category", ""))),
                        ft.DataCell(ft.Text(product.get("brand", ""))),
                        ft.DataCell(ft.Text(f"${product.get('unit_price', 0):.2f}")),
                        ft.DataCell(ft.Text(str(product.get("rating") or "N/A"))),
                        ft.DataCell(ft.Text(str(product.get("stock_quantity", 0)))),
                        ft.DataCell(
                            ft.Row(
                                controls=[
                                    action_icon_button(
                                        ft.Icons.EDIT,
                                        "Edit",
                                        PRIMARY_BLUE,
                                        lambda e, p=product: self._open_edit_dialog(p),
                                    ),
                                    action_icon_button(
                                        ft.Icons.DELETE_OUTLINE,
                                        "Delete",
                                        ft.Colors.RED_400,
                                        lambda e, p=product: self._confirm_delete(p),
                                    ),
                                ],
                                spacing=0,
                            )
                        ),
                    ]
                )
            )

        self.table_container.content = ft.Column(
            controls=[
                ft.DataTable(
                    columns=[
                        ft.DataColumn(ft.Text("Code")),
                        ft.DataColumn(ft.Text("Name")),
                        ft.DataColumn(ft.Text("Category")),
                        ft.DataColumn(ft.Text("Brand")),
                        ft.DataColumn(ft.Text("Price")),
                        ft.DataColumn(ft.Text("Rating")),
                        ft.DataColumn(ft.Text("Stock")),
                        ft.DataColumn(ft.Text("Actions")),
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

    def _open_add_dialog(self, _e=None) -> None:
        self._show_form_dialog()

    def _open_edit_dialog(self, product: dict) -> None:
        self._show_form_dialog(product)

    def _show_form_dialog(self, product: dict | None = None) -> None:
        is_edit = product is not None
        fields = {
            "product_code": styled_text_field("Product Code", product.get("product_code", "") if product else ""),
            "product_name": styled_text_field("Product Name", product.get("product_name", "") if product else ""),
            "category": styled_text_field("Category", product.get("category", "") if product else ""),
            "brand": styled_text_field("Brand", product.get("brand", "") if product else ""),
            "unit_price": styled_text_field(
                "Unit Price",
                str(product.get("unit_price", "")) if product else "",
            ),
            "rating": styled_text_field(
                "Rating (1-5)",
                str(product.get("rating", "")) if product and product.get("rating") is not None else "",
            ),
            "stock_quantity": styled_text_field(
                "Stock Quantity",
                str(product.get("stock_quantity", "")) if product else "",
            ),
        }
        error_text = ft.Text("", color=ft.Colors.RED_400, size=13, visible=False)

        def close_dialog():
            self.page.pop_dialog()
            self.page.update()

        def save_product(_e):
            data = {key: field.value for key, field in fields.items()}
            if is_edit:
                result = ProductController.update_product(product["id"], data)
            else:
                result = ProductController.add_product(data)

            if result["success"]:
                close_dialog()
                show_snackbar(self.page, result["message"], success=True)
                self.search_field.value = ""
                self._load_products()
            else:
                error_text.value = result["message"]
                error_text.visible = True
                self.page.update()

        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Edit Product" if is_edit else "Add Product"),
                content=ft.Container(
                    content=ft.Column(
                        controls=[*fields.values(), error_text],
                        spacing=12,
                        tight=True,
                    ),
                    width=400,
                ),
                actions=[
                    ft.TextButton(content="Cancel", on_click=lambda _e: close_dialog()),
                    ft.ElevatedButton(
                        content="Save",
                        bgcolor=ACCENT_GREEN,
                        color=ft.Colors.WHITE,
                        on_click=save_product,
                    ),
                ],
            )
        )
        self.page.update()

    def _confirm_delete(self, product: dict) -> None:
        def delete_product():
            result = ProductController.delete_product(product["id"])
            if result["success"]:
                show_snackbar(self.page, result["message"], success=True)
                self._load_products()
            else:
                show_snackbar(self.page, result["message"])

        show_confirm_dialog(
            self.page,
            "Delete Product",
            f"Are you sure you want to delete '{product.get('product_name')}'?",
            delete_product,
        )
