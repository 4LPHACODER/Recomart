import threading
from datetime import datetime, timezone

from model.database import test_connection
from model.demo_data_generator import DemoDataGenerator
from model.logger import get_logger

_lock = threading.Lock()
_startup_result: dict | None = None
logger = get_logger("startup_service")


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _empty_counts() -> dict:
    return {
        "products_in_db": 0,
        "customers_in_db": 0,
        "purchases_in_db": 0,
        "total_sales": 0.0,
    }


def _base_result() -> dict:
    return {
        "success": False,
        "status": "pending",
        "message": "System not initialized.",
        "products_in_db": 0,
        "customers_in_db": 0,
        "purchases_in_db": 0,
        "total_sales": 0.0,
        "last_refresh": None,
        "error": None,
    }


def _set_result(result: dict) -> None:
    global _startup_result
    with _lock:
        _startup_result = result


def _print_startup_counts(counts: dict) -> None:
    print("Database Connected")
    print(f"Products Loaded: {counts.get('products_in_db', 0)}")
    print(f"Customers Loaded: {counts.get('customers_in_db', 0)}")
    print(f"Purchases Loaded: {counts.get('purchases_in_db', 0)}")
    logger.info(
        "Startup counts: products=%s customers=%s purchases=%s sales=%s",
        counts.get("products_in_db", 0),
        counts.get("customers_in_db", 0),
        counts.get("purchases_in_db", 0),
        counts.get("total_sales", 0),
    )


class StartupService:
    """Handles startup database checks and optional demo data seeding."""

    @staticmethod
    def get_status() -> dict:
        with _lock:
            if _startup_result is None:
                return _base_result()
            return dict(_startup_result)

    @staticmethod
    def is_purchase_sync_running() -> bool:
        return False

    @staticmethod
    def initialize_system() -> dict:
        now = _utc_now()

        try:
            test_connection()
            logger.info("Database connection successful at startup.")
        except Exception as exc:
            logger.exception("Database connection failed at startup.")
            result = {
                **_base_result(),
                "success": False,
                "status": "error",
                "message": f"Database connection failed: {exc}",
                "last_refresh": now,
                "error": str(exc),
            }
            _set_result(result)
            return result

        if DemoDataGenerator.get_product_count() == 0:
            logger.info("Product table empty — seeding demo data.")
            seed_result = DemoDataGenerator.seed_all(force=True)
            if not seed_result["success"]:
                logger.error("Demo seed failed at startup: %s", seed_result["message"])
                result = {
                    **_base_result(),
                    "success": False,
                    "status": "error",
                    "message": seed_result["message"],
                    "last_refresh": now,
                    "error": seed_result["message"],
                }
                _set_result(result)
                return result

        counts = DemoDataGenerator.get_db_counts()
        _print_startup_counts(counts)
        has_data = counts["products_in_db"] > 0

        result = {
            "success": True,
            "status": "loaded" if has_data else "empty",
            "message": (
                f"Demo data ready ({counts['products_in_db']} products, "
                f"{counts['customers_in_db']} customers, "
                f"{counts['purchases_in_db']} purchases)."
                if has_data
                else "Database is empty. Use Generate Demo Data to populate records."
            ),
            "last_refresh": now,
            "error": None,
            **counts,
        }
        _set_result(result)
        return result

    @staticmethod
    def refresh_dataset() -> dict:
        counts = DemoDataGenerator.get_db_counts()
        result = {
            "success": True,
            "status": "loaded" if counts["products_in_db"] > 0 else "empty",
            "message": "Database counts refreshed.",
            "last_refresh": _utc_now(),
            "error": None,
            **counts,
        }
        _set_result(result)
        return result
