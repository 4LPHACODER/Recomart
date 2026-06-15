import flet as ft

from view.theme import ACCENT_GREEN, BG_LIGHT, CARD_WHITE, PRIMARY_BLUE, TEXT_DARK, TEXT_MUTED


def format_currency(amount: float | int) -> str:
    return f"₱{float(amount):,.2f}"


def section_title(text: str) -> ft.Text:
    return ft.Text(text, size=16, weight=ft.FontWeight.W_600, color=PRIMARY_BLUE)


def primary_button(label: str, icon: ft.Icons, on_click, width: int | None = None) -> ft.ElevatedButton:
    return ft.ElevatedButton(
        content=label,
        icon=icon,
        bgcolor=ACCENT_GREEN,
        color=ft.Colors.WHITE,
        width=width,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
        on_click=on_click,
    )


def secondary_button(label: str, icon: ft.Icons, on_click) -> ft.ElevatedButton:
    return ft.ElevatedButton(
        content=label,
        icon=icon,
        bgcolor=PRIMARY_BLUE,
        color=ft.Colors.WHITE,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
        on_click=on_click,
    )


def build_simple_table(columns: list[str], rows: list[list[str]]) -> ft.Control:
    if not rows:
        return build_empty_state("No data available yet.")

    return ft.Column(
        controls=[
            ft.DataTable(
                columns=[ft.DataColumn(ft.Text(col)) for col in columns],
                rows=[
                    ft.DataRow(cells=[ft.DataCell(ft.Text(str(cell))) for cell in row])
                    for row in rows
                ],
                border=ft.Border.all(1, ft.Colors.with_opacity(0.1, ft.Colors.BLACK)),
                heading_row_color=ft.Colors.with_opacity(0.05, PRIMARY_BLUE),
            )
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def show_snackbar(page: ft.Page, message: str, success: bool = False) -> None:
    page.show_dialog(
        ft.SnackBar(
            content=ft.Text(message),
            bgcolor=ACCENT_GREEN if success else ft.Colors.RED_400,
            duration=3000,
        )
    )
    page.update()


def show_confirm_dialog(
    page: ft.Page,
    title: str,
    message: str,
    on_confirm,
) -> None:
    def handle_confirm(_e):
        page.pop_dialog()
        on_confirm()

    def handle_cancel(_e):
        page.pop_dialog()
        page.update()

    page.show_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton(content="Cancel", on_click=handle_cancel),
                ft.TextButton(
                    content="Confirm",
                    on_click=handle_confirm,
                    style=ft.ButtonStyle(color=ft.Colors.RED_400),
                ),
            ],
        )
    )
    page.update()


def build_toolbar(
    search_field: ft.TextField,
    add_label: str,
    on_add,
) -> ft.Container:
    return ft.Container(
        content=ft.Row(
            controls=[
                search_field,
                ft.ElevatedButton(
                    content=add_label,
                    icon=ft.Icons.ADD,
                    bgcolor=ACCENT_GREEN,
                    color=ft.Colors.WHITE,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                    on_click=on_add,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.only(bottom=16),
    )


def build_data_card(content: ft.Control) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=CARD_WHITE,
        border_radius=12,
        padding=20,
        expand=True,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
            offset=ft.Offset(0, 4),
        ),
    )


def build_empty_state(message: str) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.Icons.INBOX_OUTLINED, size=48, color=TEXT_MUTED),
                ft.Text(message, size=14, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        alignment=ft.Alignment.CENTER,
        padding=40,
        expand=True,
    )


def build_error_card(message: str = "Unable to load data", detail: str = "") -> ft.Container:
    controls = [
        ft.Icon(ft.Icons.ERROR_OUTLINE, size=48, color=ft.Colors.RED_400),
        ft.Text(message, size=16, weight=ft.FontWeight.W_600, color=TEXT_DARK, text_align=ft.TextAlign.CENTER),
    ]
    if detail:
        controls.append(
            ft.Text(detail, size=12, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER)
        )
    return build_data_card(
        ft.Container(
            content=ft.Column(
                controls=controls,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            alignment=ft.Alignment.CENTER,
            padding=40,
            expand=True,
        )
    )


def build_view_error_page(
    title: str,
    username: str,
    active_route: str,
    on_navigate,
    on_logout,
    exc: Exception,
) -> ft.Control:
    from model.logger import get_logger
    from view.components.page_layout import AppPageLayout

    get_logger("view").exception("Failed to build route '%s'", active_route)
    return AppPageLayout(
        title=title,
        username=username,
        active_route=active_route,
        on_navigate=on_navigate,
        on_logout=on_logout,
        content=build_error_card("Unable to load data", str(exc)),
    )


def build_no_records_panel(message: str = "No Records Available", on_generate_demo=None) -> ft.Container:
    controls = [
        ft.Icon(ft.Icons.INBOX_OUTLINED, size=48, color=TEXT_MUTED),
        ft.Text("No Records Available", size=16, weight=ft.FontWeight.W_600, color=TEXT_DARK),
        ft.Text(message, size=14, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
    ]
    if on_generate_demo is not None:
        controls.append(
            ft.ElevatedButton(
                content="Generate Demo Data",
                icon=ft.Icons.AUTO_AWESOME,
                bgcolor=ACCENT_GREEN,
                color=ft.Colors.WHITE,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                on_click=on_generate_demo,
            )
        )
    return ft.Container(
        content=ft.Column(
            controls=controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        alignment=ft.Alignment.CENTER,
        padding=40,
        expand=True,
    )


def styled_text_field(label: str, value: str = "", read_only: bool = False) -> ft.TextField:
    return ft.TextField(
        label=label,
        value=value,
        read_only=read_only,
        border_radius=8,
        filled=True,
        bgcolor=BG_LIGHT,
    )


def action_icon_button(icon: ft.Icons, tooltip: str, color: str, on_click) -> ft.IconButton:
    return ft.IconButton(
        icon=icon,
        tooltip=tooltip,
        icon_color=color,
        on_click=on_click,
    )
