from sqlalchemy import func
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import joinedload

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.demo_data_generator import DemoDataGenerator
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation
from model.logger import get_logger
from model.startup_service import StartupService

logger = get_logger("dashboard_controller")


class DashboardController:
    """Provides dashboard summary statistics."""

    @staticmethod
    def get_dashboard_stats() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            total_products = db.query(func.count(Product.id)).scalar() or 0
            total_customers = db.query(func.count(Customer.id)).scalar() or 0
            total_purchases = db.query(func.count(Purchase.id)).scalar() or 0
            total_recommendations = db.query(func.count(Recommendation.id)).scalar() or 0
            total_sales = db.query(func.coalesce(func.sum(Purchase.total_price), 0)).scalar() or 0

            return {
                "success": True,
                "message": "Dashboard statistics loaded.",
                "data": {
                    "total_products": int(total_products),
                    "total_customers": int(total_customers),
                    "total_purchases": int(total_purchases),
                    "total_recommendations": int(total_recommendations),
                    "total_sales": round(float(total_sales), 2),
                },
            }
        except OperationalError:
            logger.exception("Database connection failed loading dashboard stats.")
            return {
                "success": False,
                "message": "Database connection failed. Please check MySQL and your .env settings.",
                "data": {
                    "total_products": 0,
                    "total_customers": 0,
                    "total_purchases": 0,
                    "total_recommendations": 0,
                    "total_sales": 0.0,
                },
            }
        except SQLAlchemyError:
            logger.exception("Failed to load dashboard statistics.")
            return {
                "success": False,
                "message": "Could not load dashboard statistics.",
                "data": {
                    "total_products": 0,
                    "total_customers": 0,
                    "total_purchases": 0,
                    "total_recommendations": 0,
                    "total_sales": 0.0,
                },
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_recent_purchases(limit: int = 10) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            recent = (
                db.query(Purchase)
                .options(joinedload(Purchase.customer), joinedload(Purchase.product))
                .order_by(Purchase.id.desc())
                .limit(limit)
                .all()
            )
            return {
                "success": True,
                "message": "Recent purchases loaded.",
                "data": [purchase.to_dict() for purchase in recent],
            }
        except (OperationalError, SQLAlchemyError) as exc:
            return {"success": False, "message": str(exc), "data": []}
        finally:
            if db:
                db.close()

    @staticmethod
    def get_top_products(limit: int = 5) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            top_rows = (
                db.query(
                    Product.product_name,
                    Product.product_code,
                    func.sum(Purchase.quantity).label("total_quantity"),
                    func.sum(Purchase.total_price).label("total_sales"),
                )
                .join(Purchase, Purchase.product_id == Product.id)
                .group_by(Product.id, Product.product_name, Product.product_code)
                .order_by(func.sum(Purchase.quantity).desc())
                .limit(limit)
                .all()
            )
            data = [
                {
                    "product_name": row.product_name,
                    "product_code": row.product_code,
                    "total_quantity": int(row.total_quantity or 0),
                    "total_sales": round(float(row.total_sales or 0), 2),
                }
                for row in top_rows
            ]
            return {"success": True, "message": "Top products loaded.", "data": data}
        except (OperationalError, SQLAlchemyError) as exc:
            return {"success": False, "message": str(exc), "data": []}
        finally:
            if db:
                db.close()

    @staticmethod
    def get_top_customers(limit: int = 5) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            rows = (
                db.query(
                    Customer.full_name,
                    Customer.customer_code,
                    func.count(Purchase.id).label("purchase_count"),
                    func.sum(Purchase.total_price).label("total_spent"),
                )
                .join(Purchase, Purchase.customer_id == Customer.id)
                .group_by(Customer.id, Customer.full_name, Customer.customer_code)
                .order_by(func.sum(Purchase.total_price).desc())
                .limit(limit)
                .all()
            )
            data = [
                {
                    "full_name": row.full_name,
                    "customer_code": row.customer_code,
                    "purchase_count": int(row.purchase_count or 0),
                    "total_spent": round(float(row.total_spent or 0), 2),
                }
                for row in rows
            ]
            return {"success": True, "message": "Top customers loaded.", "data": data}
        except (OperationalError, SQLAlchemyError) as exc:
            return {"success": False, "message": str(exc), "data": []}
        finally:
            if db:
                db.close()

    @staticmethod
    def get_demo_status() -> dict:
        startup_status = StartupService.get_status()
        counts = DemoDataGenerator.get_db_counts()
        return {
            "status": startup_status.get("status", "pending"),
            "message": startup_status.get("message", ""),
            "last_refresh": startup_status.get("last_refresh"),
            **counts,
        }

    @staticmethod
    def get_dashboard_overview() -> dict:
        stats = DashboardController.get_dashboard_stats()
        demo_status = DashboardController.get_demo_status()

        if not stats["success"]:
            return {
                **stats,
                "data": {
                    **stats["data"],
                    "average_order_value": 0,
                    "recent_purchases": [],
                    "top_products": [],
                    "top_customers": [],
                    "demo_status": demo_status,
                },
            }

        total_purchases = stats["data"]["total_purchases"]
        total_sales = stats["data"]["total_sales"]
        avg_order_value = float(total_sales) / total_purchases if total_purchases > 0 else 0

        recent_result = DashboardController.get_recent_purchases(10)
        top_products_result = DashboardController.get_top_products(5)
        top_customers_result = DashboardController.get_top_customers(5)

        data = {
            **stats["data"],
            "average_order_value": round(avg_order_value, 2),
            "recent_purchases": recent_result.get("data", []),
            "top_products": top_products_result.get("data", []),
            "top_customers": top_customers_result.get("data", []),
            "demo_status": demo_status,
        }
        logger.info(
            "Dashboard overview loaded: products=%s customers=%s purchases=%s",
            data["total_products"],
            data["total_customers"],
            data["total_purchases"],
        )
        return {
            "success": True,
            "message": "Dashboard overview loaded.",
            "data": data,
        }
