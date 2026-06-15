import flet as ft

from model.demo_data_generator import DemoDataGenerator
from model.logger import get_logger
from model.startup_service import StartupService
from view.algorithm_comparison_view import AlgorithmComparisonView
from view.analytics_view import AnalyticsView
from view.customer_view import CustomerView
from view.dashboard_view import DashboardView
from view.dataset_view import DatasetView
from view.login_view import LoginView
from view.product_view import ProductView
from view.purchase_view import PurchaseView
from view.recommendation_view import RecommendationView
from view.components.ui_helpers import build_view_error_page
from view.theme import ACCENT_GREEN, BG_LIGHT, PRIMARY_BLUE, TEXT_MUTED

logger = get_logger("app")

ROUTES = {
    "dashboard": (DashboardView, "Dashboard"),
    "dataset": (DatasetView, "Dataset Management"),
    "products": (ProductView, "Product Management"),
    "customers": (CustomerView, "Customer Management"),
    "purchases": (PurchaseView, "Purchase Management"),
    "recommendations": (RecommendationView, "Recommendation Dashboard"),
    "analytics": (AnalyticsView, "Analytics"),
    "algorithm-comparison": (AlgorithmComparisonView, "Algorithm Comparison"),
}


def run_app(page: ft.Page):
    page.title = "RecoMart"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BG_LIGHT
    page.padding = 0
    page.window.width = 1280
    page.window.height = 800
    page.window.min_width = 960
    page.window.min_height = 640

    current_admin: dict | None = None
    current_route = "splash"

    def navigate_to_login():
        nonlocal current_admin, current_route
        current_admin = None
        current_route = "login"
        page.controls.clear()
        login_view = LoginView(page, on_login_success=navigate_after_login)
        page.add(login_view.build())
        page.update()

    def navigate_after_login(admin: dict):
        nonlocal current_admin
        current_admin = admin
        logger.info("Login successful for user '%s'", admin.get("username", "unknown"))
        navigate_to("dashboard")

    def navigate_to(route: str):
        nonlocal current_route
        if current_admin is None:
            navigate_to_login()
            return

        if route not in ROUTES:
            logger.warning("Unknown route requested: %s", route)
            return

        current_route = route
        page.controls.clear()
        view_class, page_title = ROUTES[route]
        try:
            view = view_class(
                page=page,
                admin=current_admin,
                on_navigate=navigate_to,
                on_logout=navigate_to_login,
            )
            page.add(view.build())
            logger.info("Route loaded: %s", route)
        except Exception as exc:
            logger.exception("Route build failed: %s", route)
            page.add(
                build_view_error_page(
                    title=page_title,
                    username=current_admin.get("full_name", current_admin.get("username", "Admin")),
                    active_route=route,
                    on_navigate=navigate_to,
                    on_logout=navigate_to_login,
                    exc=exc,
                )
            )
        page.update()

    def show_startup_splash():
        nonlocal current_route
        current_route = "splash"
        status_text = ft.Text("Initializing RecoMart...", size=14, color=TEXT_MUTED)
        progress = ft.ProgressRing(width=48, height=48, stroke_width=4, color=ACCENT_GREEN)

        splash = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Image(src="RecoMart.png", width=180),
                    ft.Row(
                        controls=[
                            ft.Text("Reco", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_BLUE),
                            ft.Text("Mart", size=32, weight=ft.FontWeight.BOLD, color=ACCENT_GREEN),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Container(height=24),
                    progress,
                    status_text,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=12,
            ),
            expand=True,
            alignment=ft.Alignment(0, 0),
            bgcolor=BG_LIGHT,
        )

        page.controls.clear()
        page.add(splash)
        page.update()

        def update_status(message: str) -> None:
            status_text.value = message
            page.update()

        def run_startup():
            will_seed = DemoDataGenerator.get_product_count() == 0
            update_status("Seeding demo data..." if will_seed else "Checking database...")
            result = StartupService.initialize_system()
            if result["success"]:
                update_status("Ready.")
            else:
                update_status(result.get("message", "Startup completed with warnings."))
            navigate_to_login()

        page.run_thread(run_startup)

    show_startup_splash()
