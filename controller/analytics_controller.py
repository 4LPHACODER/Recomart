from sqlalchemy import func
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import joinedload

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation


class AnalyticsController:
    """Provides analytics data for the Analytics dashboard."""

    @staticmethod
    def _empty_response(message: str) -> dict:
        return {"success": False, "message": message, "data": {}}

    @staticmethod
    def _db_error() -> dict:
        return AnalyticsController._empty_response(
            "Database connection failed. Please check MySQL and your .env settings."
        )

    @staticmethod
    def get_sales_summary() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            total_sales = db.query(func.coalesce(func.sum(Purchase.total_price), 0)).scalar() or 0
            total_purchases = db.query(func.count(Purchase.id)).scalar() or 0
            avg_order_value = (
                float(total_sales) / total_purchases if total_purchases > 0 else 0
            )

            return {
                "success": True,
                "message": "Sales summary loaded successfully",
                "data": {
                    "total_sales": round(float(total_sales), 2),
                    "total_purchases": total_purchases,
                    "average_order_value": round(avg_order_value, 2),
                },
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load sales summary: {exc}")
        finally:
            if db:
                db.close()

    @staticmethod
    def get_top_products(limit: int = 10) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            rows = (
                db.query(
                    Product.product_name,
                    Product.product_code,
                    Product.category,
                    func.sum(Purchase.quantity).label("total_quantity"),
                    func.sum(Purchase.total_price).label("total_sales"),
                )
                .join(Purchase, Purchase.product_id == Product.id)
                .group_by(Product.id, Product.product_name, Product.product_code, Product.category)
                .order_by(func.sum(Purchase.total_price).desc())
                .limit(limit)
                .all()
            )

            data = [
                {
                    "product_name": row.product_name,
                    "product_code": row.product_code,
                    "category": row.category or "General",
                    "total_quantity": int(row.total_quantity or 0),
                    "total_sales": round(float(row.total_sales or 0), 2),
                }
                for row in rows
            ]

            return {
                "success": True,
                "message": "Top products loaded successfully",
                "data": data,
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load top products: {exc}")
        finally:
            if db:
                db.close()

    @staticmethod
    def get_top_customers(limit: int = 10) -> dict:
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

            return {
                "success": True,
                "message": "Top customers loaded successfully",
                "data": data,
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load top customers: {exc}")
        finally:
            if db:
                db.close()

    @staticmethod
    def get_category_summary() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            rows = (
                db.query(
                    Product.category,
                    func.count(Purchase.id).label("purchase_count"),
                    func.sum(Purchase.total_price).label("total_sales"),
                )
                .join(Purchase, Purchase.product_id == Product.id)
                .group_by(Product.category)
                .order_by(func.sum(Purchase.total_price).desc())
                .all()
            )

            data = [
                {
                    "category": row.category or "General",
                    "purchase_count": int(row.purchase_count or 0),
                    "total_sales": round(float(row.total_sales or 0), 2),
                }
                for row in rows
            ]

            return {
                "success": True,
                "message": "Category summary loaded successfully",
                "data": data,
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load category summary: {exc}")
        finally:
            if db:
                db.close()

    @staticmethod
    def get_monthly_sales() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            purchases = (
                db.query(Purchase.purchase_date, Purchase.total_price)
                .filter(Purchase.purchase_date.isnot(None))
                .all()
            )

            monthly: dict[str, float] = {}
            for purchase in purchases:
                if purchase.purchase_date:
                    month_key = purchase.purchase_date.strftime("%Y-%m")
                    monthly[month_key] = monthly.get(month_key, 0) + float(purchase.total_price or 0)

            data = [
                {"month": month, "total_sales": round(amount, 2)}
                for month, amount in sorted(monthly.items())
            ]

            return {
                "success": True,
                "message": "Monthly sales loaded successfully",
                "data": data,
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load monthly sales: {exc}")
        finally:
            if db:
                db.close()

    @staticmethod
    def get_recommendation_summary() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            total = db.query(func.count(Recommendation.id)).scalar() or 0
            rows = (
                db.query(
                    Recommendation.algorithm_type,
                    func.count(Recommendation.id).label("count"),
                    func.avg(Recommendation.recommendation_score).label("avg_score"),
                )
                .group_by(Recommendation.algorithm_type)
                .all()
            )

            by_algorithm = [
                {
                    "algorithm_type": row.algorithm_type,
                    "count": int(row.count or 0),
                    "average_score": round(float(row.avg_score or 0), 4),
                }
                for row in rows
            ]

            return {
                "success": True,
                "message": "Recommendation summary loaded successfully",
                "data": {
                    "total_recommendations": total,
                    "by_algorithm": by_algorithm,
                },
            }
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(
                f"Could not load recommendation summary: {exc}"
            )
        finally:
            if db:
                db.close()

    @staticmethod
    def get_dashboard_analytics() -> dict:
        sales = AnalyticsController.get_sales_summary()
        if not sales["success"]:
            return sales

        db = None
        try:
            get_engine()
            db = get_session()
            total_products = db.query(func.count(Product.id)).scalar() or 0
            total_customers = db.query(func.count(Customer.id)).scalar() or 0
        except OperationalError:
            return AnalyticsController._db_error()
        except SQLAlchemyError as exc:
            return AnalyticsController._empty_response(f"Could not load analytics: {exc}")
        finally:
            if db:
                db.close()

        recommendations = AnalyticsController.get_recommendation_summary()
        top_products = AnalyticsController.get_top_products(10)
        top_customers = AnalyticsController.get_top_customers(10)
        categories = AnalyticsController.get_category_summary()
        monthly = AnalyticsController.get_monthly_sales()

        return {
            "success": True,
            "message": "Analytics loaded successfully",
            "data": {
                "total_sales": sales["data"]["total_sales"],
                "total_purchases": sales["data"]["total_purchases"],
                "average_order_value": sales["data"]["average_order_value"],
                "total_products": total_products,
                "total_customers": total_customers,
                "total_recommendations": recommendations["data"].get("total_recommendations", 0)
                if recommendations["success"]
                else 0,
                "top_products": top_products.get("data", []) if top_products["success"] else [],
                "top_customers": top_customers.get("data", []) if top_customers["success"] else [],
                "category_summary": categories.get("data", []) if categories["success"] else [],
                "monthly_sales": monthly.get("data", []) if monthly["success"] else [],
                "recommendation_summary": recommendations.get("data", {})
                if recommendations["success"]
                else {},
            },
        }
