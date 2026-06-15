import flet as ft

from controller.customer_controller import CustomerController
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


class CustomerView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.customers: list[dict] = []
        self.table_container = ft.Container(expand=True)
        self.search_field = ft.TextField(
            hint_text="Search customers by code, name, email, or phone...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=8,
            filled=True,
            expand=True,
            on_change=self._handle_search,
        )

    def build(self) -> ft.Control:
        try:
            self._load_customers()
            body = ft.Column(
                controls=[
                    build_toolbar(self.search_field, "Add Customer", self._open_add_dialog),
                    build_data_card(self.table_container),
                ],
                expand=True,
            )
            return AppPageLayout(
                title="Customer Management",
                username=self.display_name,
                active_route="customers",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )
        except Exception as exc:
            return build_view_error_page(
                title="Customer Management",
                username=self.display_name,
                active_route="customers",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _load_customers(self) -> None:
        result = CustomerController.get_all_customers()
        if result["success"]:
            self.customers = result.get("data", [])
        else:
            self.customers = []
            show_snackbar(self.page, result["message"])
        self._render_table()

    def _handle_search(self, _e) -> None:
        keyword = self.search_field.value or ""
        result = CustomerController.search_customers(keyword)
        if result["success"]:
            self.customers = result.get("data", [])
            self._render_table()
        else:
            show_snackbar(self.page, result["message"])

    def _generate_demo_data(self, _e=None):
        result = DemoDataGenerator.seed_all()
        if result["success"] and not result.get("skipped"):
            show_snackbar(self.page, result["message"], success=True)
            self.on_navigate("customers")
        elif result.get("skipped"):
            show_snackbar(self.page, result["message"])
        else:
            show_snackbar(self.page, result["message"])

    def _render_table(self) -> None:
        if not self.customers:
            self.table_container.content = build_no_records_panel(
                "Add customers manually or generate demo data to get started.",
                on_generate_demo=self._generate_demo_data,
            )
            self.page.update()
            return

        rows = []
        for customer in self.customers:
            rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(customer.get("customer_code", ""))),
                        ft.DataCell(ft.Text(customer.get("full_name", ""))),
                        ft.DataCell(ft.Text(customer.get("email") or "—")),
                        ft.DataCell(ft.Text(customer.get("phone") or "—")),
                        ft.DataCell(ft.Text(customer.get("address") or "—")),
                        ft.DataCell(
                            ft.Row(
                                controls=[
                                    action_icon_button(
                                        ft.Icons.EDIT,
                                        "Edit",
                                        PRIMARY_BLUE,
                                        lambda e, c=customer: self._open_edit_dialog(c),
                                    ),
                                    action_icon_button(
                                        ft.Icons.DELETE_OUTLINE,
                                        "Delete",
                                        ft.Colors.RED_400,
                                        lambda e, c=customer: self._confirm_delete(c),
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
                        ft.DataColumn(ft.Text("Full Name")),
                        ft.DataColumn(ft.Text("Email")),
                        ft.DataColumn(ft.Text("Phone")),
                        ft.DataColumn(ft.Text("Address")),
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

    def _open_edit_dialog(self, customer: dict) -> None:
        self._show_form_dialog(customer)

    def _show_form_dialog(self, customer: dict | None = None) -> None:
        is_edit = customer is not None
        fields = {
            "customer_code": styled_text_field(
                "Customer Code", customer.get("customer_code", "") if customer else ""
            ),
            "full_name": styled_text_field(
                "Full Name", customer.get("full_name", "") if customer else ""
            ),
            "email": styled_text_field("Email", customer.get("email", "") if customer else ""),
            "phone": styled_text_field("Phone", customer.get("phone", "") if customer else ""),
            "address": styled_text_field("Address", customer.get("address", "") if customer else ""),
        }
        error_text = ft.Text("", color=ft.Colors.RED_400, size=13, visible=False)

        def close_dialog():
            self.page.pop_dialog()
            self.page.update()

        def save_customer(_e):
            data = {key: field.value for key, field in fields.items()}
            if is_edit:
                result = CustomerController.update_customer(customer["id"], data)
            else:
                result = CustomerController.add_customer(data)

            if result["success"]:
                close_dialog()
                show_snackbar(self.page, result["message"], success=True)
                self.search_field.value = ""
                self._load_customers()
            else:
                error_text.value = result["message"]
                error_text.visible = True
                self.page.update()

        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Edit Customer" if is_edit else "Add Customer"),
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
                        on_click=save_customer,
                    ),
                ],
            )
        )
        self.page.update()

    def _confirm_delete(self, customer: dict) -> None:
        def delete_customer():
            result = CustomerController.delete_customer(customer["id"])
            if result["success"]:
                show_snackbar(self.page, result["message"], success=True)
                self._load_customers()
            else:
                show_snackbar(self.page, result["message"])

        show_confirm_dialog(
            self.page,
            "Delete Customer",
            f"Are you sure you want to delete '{customer.get('full_name')}'?",
            delete_customer,
        )
