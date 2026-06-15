import flet as ft

from controller.customer_controller import CustomerController
from controller.product_controller import ProductController
from controller.purchase_controller import PurchaseController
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
from view.theme import ACCENT_GREEN, PRIMARY_BLUE


class PurchaseView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.purchases: list[dict] = []
        self.customers: list[dict] = []
        self.products: list[dict] = []
        self.table_container = ft.Container(expand=True)
        self.search_field = ft.TextField(
            hint_text="Search purchases by invoice, customer, or product...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=8,
            filled=True,
            expand=True,
            on_change=self._handle_search,
        )

    def build(self) -> ft.Control:
        try:
            self._load_purchases()
            body = ft.Column(
                controls=[
                    build_toolbar(self.search_field, "Add Purchase", self._open_add_dialog),
                    build_data_card(self.table_container),
                ],
                expand=True,
            )
            return AppPageLayout(
                title="Purchase Management",
                username=self.display_name,
                active_route="purchases",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )
        except Exception as exc:
            return build_view_error_page(
                title="Purchase Management",
                username=self.display_name,
                active_route="purchases",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _load_purchases(self) -> None:
        result = PurchaseController.get_all_purchases()
        if result["success"]:
            self.purchases = result.get("data", [])
        else:
            self.purchases = []
            show_snackbar(self.page, result["message"])
        self._render_table()

    def _handle_search(self, _e) -> None:
        keyword = self.search_field.value or ""
        result = PurchaseController.search_purchases(keyword)
        if result["success"]:
            self.purchases = result.get("data", [])
            self._render_table()
        else:
            show_snackbar(self.page, result["message"])

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("purchases")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _render_table(self) -> None:
        if not self.purchases:
            self.table_container.content = build_no_records_panel(
                "Record purchases manually or generate demo data to get started.",
                on_generate_demo=self._generate_demo_data,
            )
            self.page.update()
            return

        rows = []
        for purchase in self.purchases:
            purchase_date = purchase.get("purchase_date")
            date_text = (
                purchase_date.strftime("%Y-%m-%d %H:%M")
                if hasattr(purchase_date, "strftime")
                else str(purchase_date or "—")
            )
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(purchase.get("invoice_no", ""))),
                        ft.DataCell(ft.Text(purchase.get("customer_name") or "—")),
                        ft.DataCell(ft.Text(purchase.get("product_name") or "—")),
                        ft.DataCell(ft.Text(str(purchase.get("quantity", 0)))),
                        ft.DataCell(ft.Text(f"${purchase.get('unit_price', 0):.2f}")),
                        ft.DataCell(ft.Text(f"${purchase.get('total_price', 0):.2f}")),
                        ft.DataCell(ft.Text(date_text)),
                        ft.DataCell(
                            action_icon_button(
                                ft.Icons.DELETE_OUTLINE,
                                "Delete",
                                ft.Colors.RED_400,
                                lambda e, p=purchase: self._confirm_delete(p),
                            )
                        ),
                    ]
                )
            )

        self.table_container.content = ft.Column(
            controls=[
                ft.DataTable(
                    columns=[
                        ft.DataColumn(ft.Text("Invoice")),
                        ft.DataColumn(ft.Text("Customer")),
                        ft.DataColumn(ft.Text("Product")),
                        ft.DataColumn(ft.Text("Qty")),
                        ft.DataColumn(ft.Text("Unit Price")),
                        ft.DataColumn(ft.Text("Total")),
                        ft.DataColumn(ft.Text("Date")),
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

    def _load_form_options(self) -> tuple[list[dict], list[dict]]:
        customers_result = CustomerController.get_all_customers()
        products_result = ProductController.get_all_products()
        customers = customers_result.get("data", []) if customers_result["success"] else []
        products = products_result.get("data", []) if products_result["success"] else []
        return customers, products

    def _open_add_dialog(self, _e=None) -> None:
        customers, products = self._load_form_options()

        if not customers:
            show_snackbar(
                self.page,
                "Please add at least one customer before recording a purchase.",
            )
            return
        if not products:
            show_snackbar(
                self.page,
                "Please add at least one product before recording a purchase.",
            )
            return

        invoice_field = styled_text_field("Invoice Number")
        quantity_field = styled_text_field("Quantity", "1")
        unit_price_field = styled_text_field("Unit Price", read_only=True)
        total_price_field = styled_text_field("Total Price", read_only=True)
        error_text = ft.Text("", color=ft.Colors.RED_400, size=13, visible=False)
        product_lookup = {str(product["id"]): product for product in products}

        customer_dropdown = ft.Dropdown(
            label="Customer",
            options=[
                ft.DropdownOption(
                    key=str(customer["id"]),
                    text=f"{customer['customer_code']} — {customer['full_name']}",
                )
                for customer in customers
            ],
            border_radius=8,
            filled=True,
        )
        product_dropdown = ft.Dropdown(
            label="Product",
            options=[
                ft.DropdownOption(
                    key=str(product["id"]),
                    text=f"{product['product_code']} — {product['product_name']} (Stock: {product['stock_quantity']})",
                )
                for product in products
            ],
            border_radius=8,
            filled=True,
        )

        def update_prices(_e=None):
            product_id = product_dropdown.value
            quantity_raw = quantity_field.value or "0"
            product = product_lookup.get(product_id or "")

            if product:
                unit_price_field.value = f"{product['unit_price']:.2f}"
            else:
                unit_price_field.value = ""

            try:
                quantity = int(quantity_raw)
                unit_price = float(unit_price_field.value or 0)
                total_price_field.value = f"{quantity * unit_price:.2f}"
            except (TypeError, ValueError):
                total_price_field.value = ""

            self.page.update()

        product_dropdown.on_select = update_prices
        quantity_field.on_change = update_prices

        def close_dialog():
            self.page.pop_dialog()
            self.page.update()

        def save_purchase(_e):
            data = {
                "invoice_no": invoice_field.value,
                "customer_id": customer_dropdown.value,
                "product_id": product_dropdown.value,
                "quantity": quantity_field.value,
            }
            result = PurchaseController.add_purchase(data)

            if result["success"]:
                close_dialog()
                show_snackbar(self.page, result["message"], success=True)
                self.search_field.value = ""
                self._load_purchases()
            else:
                error_text.value = result["message"]
                error_text.visible = True
                self.page.update()

        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Record Purchase"),
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            invoice_field,
                            customer_dropdown,
                            product_dropdown,
                            quantity_field,
                            unit_price_field,
                            total_price_field,
                            error_text,
                        ],
                        spacing=12,
                        tight=True,
                    ),
                    width=420,
                ),
                actions=[
                    ft.TextButton(content="Cancel", on_click=lambda _e: close_dialog()),
                    ft.ElevatedButton(
                        content="Save",
                        bgcolor=ACCENT_GREEN,
                        color=ft.Colors.WHITE,
                        on_click=save_purchase,
                    ),
                ],
            )
        )
        self.page.update()

    def _confirm_delete(self, purchase: dict) -> None:
        def delete_purchase():
            result = PurchaseController.delete_purchase(purchase["id"])
            if result["success"]:
                show_snackbar(self.page, result["message"], success=True)
                self._load_purchases()
            else:
                show_snackbar(self.page, result["message"])

        show_confirm_dialog(
            self.page,
            "Delete Purchase",
            f"Are you sure you want to delete invoice '{purchase.get('invoice_no')}'?",
            delete_purchase,
        )
