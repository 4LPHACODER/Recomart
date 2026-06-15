from model.database import get_engine, get_session
from model.logger import get_logger
from model.purchase_model import Purchase
from model.recommendation_engine import RecommendationEngine

logger = get_logger("recommendation_controller")


class RecommendationController:
    """Handles recommendation generation and persistence."""

    @staticmethod
    def get_products_for_selection() -> dict:
        return RecommendationEngine.get_available_products()

    @staticmethod
    def get_customers_for_selection() -> dict:
        return RecommendationEngine.get_available_customers()

    @staticmethod
    def _resolve_customer_for_product(product_id: int) -> int | None:
        """Find a customer linked to the product for saving content-based results."""
        db = None
        try:
            get_engine()
            db = get_session()
            purchase = (
                db.query(Purchase)
                .filter(Purchase.product_id == product_id)
                .order_by(Purchase.id.desc())
                .first()
            )
            if purchase:
                return purchase.customer_id

            first_customer = RecommendationEngine.get_available_customers()
            if first_customer["success"] and first_customer["data"]:
                return first_customer["data"][0]["id"]
            return None
        except Exception:
            logger.exception("Failed to resolve customer for product %s.", product_id)
            return None
        finally:
            if db:
                db.close()

    @staticmethod
    def generate_content_based(product_id: int, limit: int = 5) -> dict:
        try:
            product_id = int(product_id)
            limit = max(1, min(int(limit), 20))
        except (TypeError, ValueError):
            return {"success": False, "message": "Invalid product or limit value.", "data": []}

        result = RecommendationEngine.get_content_based_recommendations(product_id, limit)
        if not result["success"] or not result["data"]:
            return result

        logger.info("Generated content-based recommendations for product %s.", product_id)

        customer_id = RecommendationController._resolve_customer_for_product(product_id)
        if customer_id:
            RecommendationEngine.clear_old_recommendations(
                customer_id=customer_id,
                algorithm_type="content-based",
            )
            RecommendationEngine.save_recommendations(
                customer_id=customer_id,
                recommendations=result["data"],
                algorithm_type="content-based",
            )

        return result

    @staticmethod
    def generate_collaborative(customer_id: int, limit: int = 5) -> dict:
        try:
            customer_id = int(customer_id)
            limit = max(1, min(int(limit), 20))
        except (TypeError, ValueError):
            return {"success": False, "message": "Invalid customer or limit value.", "data": []}

        result = RecommendationEngine.get_collaborative_recommendations(customer_id, limit)
        if not result["success"]:
            return result

        logger.info("Generated collaborative recommendations for customer %s.", customer_id)

        if result["data"]:
            RecommendationEngine.clear_old_recommendations(
                customer_id=customer_id,
                algorithm_type="collaborative",
            )
            RecommendationEngine.save_recommendations(
                customer_id=customer_id,
                recommendations=result["data"],
                algorithm_type="collaborative",
            )

        return result

    @staticmethod
    def get_saved_recommendations(customer_id: int | None = None) -> dict:
        if customer_id is not None:
            try:
                customer_id = int(customer_id)
            except (TypeError, ValueError):
                return {"success": False, "message": "Invalid customer ID.", "data": []}

        return RecommendationEngine.get_saved_recommendations(customer_id)

    @staticmethod
    def clear_recommendations(customer_id: int | None = None) -> dict:
        if customer_id is not None:
            try:
                customer_id = int(customer_id)
            except (TypeError, ValueError):
                return {"success": False, "message": "Invalid customer ID."}

        return RecommendationEngine.clear_old_recommendations(customer_id=customer_id)
