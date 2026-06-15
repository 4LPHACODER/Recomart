import flet as ft

from controller.algorithm_comparison_controller import AlgorithmComparisonController
from view.components.page_layout import AppPageLayout
from view.components.ui_helpers import (
    build_data_card,
    build_empty_state,
    build_simple_table,
    build_view_error_page,
    section_title,
    secondary_button,
    show_snackbar,
)
from view.theme import ACCENT_GREEN, PRIMARY_BLUE, TEXT_DARK, TEXT_MUTED


class AlgorithmComparisonView:
    def __init__(self, page: ft.Page, admin: dict, on_navigate, on_logout):
        self.page = page
        self.admin = admin
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.display_name = admin.get("full_name", admin.get("username", "Admin"))
        self.content_area = ft.Column(spacing=20, expand=True, scroll=ft.ScrollMode.AUTO)

    def build(self) -> ft.Control:
        try:
            self._load_comparison()

            body = ft.Column(
                controls=[
                    ft.Text(
                        "Compare Content-Based and Collaborative Filtering approaches",
                        size=13,
                        color=TEXT_MUTED,
                    ),
                    secondary_button("Refresh Comparison", ft.Icons.REFRESH, self._load_comparison),
                    self.content_area,
                ],
                spacing=16,
                expand=True,
            )

            return AppPageLayout(
                title="Algorithm Comparison",
                username=self.display_name,
                active_route="algorithm-comparison",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                content=body,
            )
        except Exception as exc:
            return build_view_error_page(
                title="Algorithm Comparison",
                username=self.display_name,
                active_route="algorithm-comparison",
                on_navigate=self.on_navigate,
                on_logout=self.on_logout,
                exc=exc,
            )

    def _load_comparison(self, _e=None):
        result = AlgorithmComparisonController.compare_algorithms()

        if not result["success"]:
            self.content_area.controls = [build_empty_state(result["message"])]
            show_snackbar(self.page, result["message"])
            self.page.update()
            return

        data = result["data"]
        content = data["content_based"]
        collab = data["collaborative"]

        if not data["has_recommendation_data"]:
            empty_note = build_empty_state(
                "No recommendation data yet. Generate recommendations from the "
                "Recommendation Dashboard to see live comparison metrics."
            )
        else:
            empty_note = ft.Container()

        self.content_area.controls = [
            ft.Row(
                controls=[
                    self._algorithm_card(content, PRIMARY_BLUE),
                    self._algorithm_card(collab, ACCENT_GREEN),
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            build_data_card(
                ft.Column(
                    controls=[
                        section_title("Side-by-Side Comparison"),
                        build_simple_table(
                            ["Metric", "Content-Based", "Collaborative"],
                            [
                                [row["metric"], str(row["content_based"]), str(row["collaborative"])]
                                for row in data["comparison_table"]
                            ],
                        ),
                    ],
                    spacing=12,
                )
            ),
            build_data_card(
                ft.Column(
                    controls=[
                        section_title("Recommended Use"),
                        ft.Text(data["recommended_use"], size=14, color=TEXT_DARK),
                    ],
                    spacing=8,
                )
            ),
            empty_note,
        ]
        self.page.update()

    def _algorithm_card(self, metrics: dict, accent: str) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(metrics["name"], size=18, weight=ft.FontWeight.BOLD, color=accent),
                    self._metric_line("Total Recommendations", metrics["total_recommendations"]),
                    self._metric_line("Average Score", f"{metrics['average_score']:.4f}"),
                    self._metric_line("Unique Products", metrics["unique_products_recommended"]),
                    self._metric_line("Coverage", metrics["coverage"]),
                    self._metric_line("Data Requirement", metrics["data_requirement"]),
                    ft.Text("Strengths", size=13, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                    ft.Text(metrics["strengths"], size=13, color=TEXT_MUTED),
                    ft.Text("Limitations", size=13, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                    ft.Text(metrics["limitations"], size=13, color=TEXT_MUTED),
                    ft.Text("Best Use Case", size=13, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                    ft.Text(metrics["best_use_case"], size=13, color=TEXT_MUTED),
                ],
                spacing=8,
            ),
            bgcolor=ft.Colors.WHITE,
            border_radius=12,
            padding=24,
            expand=True,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=12,
                color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
                offset=ft.Offset(0, 4),
            ),
        )

    def _metric_line(self, label: str, value) -> ft.Row:
        return ft.Row(
            controls=[
                ft.Text(f"{label}:", size=13, color=TEXT_MUTED, width=160),
                ft.Text(str(value), size=13, weight=ft.FontWeight.W_500, color=TEXT_DARK),
            ],
        )
