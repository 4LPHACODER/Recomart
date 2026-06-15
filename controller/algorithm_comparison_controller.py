from sqlalchemy import func
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation


CONTENT_BASED_INFO = {
    "name": "Content-Based Filtering",
    "data_requirement": "Low — works with product attributes",
    "strengths": (
        "Works even with little purchase history. Uses product attributes such as "
        "category, brand, price, and rating. Good for similar product discovery."
    ),
    "limitations": (
        "Less personalized than collaborative filtering. Recommendations depend on "
        "product similarity rather than individual customer behavior."
    ),
    "best_use_case": (
        "Use when product similarity is needed or when customer purchase history is limited."
    ),
}

COLLABORATIVE_INFO = {
    "name": "Collaborative Filtering",
    "data_requirement": "High — requires sufficient purchase history",
    "strengths": (
        "Uses customer purchase behavior. More personalized when there is enough "
        "transaction data. Discovers products based on similar customers."
    ),
    "limitations": (
        "Requires purchase history. May not perform well with limited data or new customers."
    ),
    "best_use_case": (
        "Use when there is enough purchase data and personalized customer-based "
        "recommendations are required."
    ),
}


class AlgorithmComparisonController:
    """Compares content-based and collaborative recommendation approaches."""

    @staticmethod
    def _compute_metrics(algorithm_type: str) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            recommendations = (
                db.query(Recommendation)
                .filter(Recommendation.algorithm_type == algorithm_type)
                .all()
            )

            total_count = len(recommendations)
            avg_score = (
                sum(r.recommendation_score for r in recommendations) / total_count
                if total_count > 0
                else 0
            )
            unique_products = len({r.product_id for r in recommendations})
            unique_customers = len({r.customer_id for r in recommendations})

            total_purchases = db.query(func.count(Purchase.id)).scalar() or 0
            total_products = db.query(func.count(Product.id)).scalar() or 0
            total_customers = db.query(func.count(Customer.id)).scalar() or 0

            if algorithm_type == "content-based":
                coverage = (
                    f"{unique_products} products"
                    if unique_products
                    else "No coverage yet"
                )
            else:
                coverage = (
                    f"{unique_customers} customers, {unique_products} products"
                    if unique_customers
                    else "No coverage yet"
                )

            return {
                "algorithm_type": algorithm_type,
                "total_recommendations": total_count,
                "average_score": round(avg_score, 4),
                "unique_products_recommended": unique_products,
                "unique_customers_covered": unique_customers,
                "coverage": coverage,
                "total_purchases_available": total_purchases,
                "total_products_available": total_products,
                "total_customers_available": total_customers,
            }
        except (OperationalError, SQLAlchemyError):
            return {
                "algorithm_type": algorithm_type,
                "total_recommendations": 0,
                "average_score": 0,
                "unique_products_recommended": 0,
                "unique_customers_covered": 0,
                "coverage": "No data",
                "total_purchases_available": 0,
                "total_products_available": 0,
                "total_customers_available": 0,
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_content_based_metrics() -> dict:
        metrics = AlgorithmComparisonController._compute_metrics("content-based")
        data = {**CONTENT_BASED_INFO, **metrics}
        return {
            "success": True,
            "message": "Content-based metrics loaded successfully",
            "data": data,
        }

    @staticmethod
    def get_collaborative_metrics() -> dict:
        metrics = AlgorithmComparisonController._compute_metrics("collaborative")
        data = {**COLLABORATIVE_INFO, **metrics}
        return {
            "success": True,
            "message": "Collaborative metrics loaded successfully",
            "data": data,
        }

    @staticmethod
    def get_algorithm_summary() -> dict:
        content = AlgorithmComparisonController.get_content_based_metrics()
        collaborative = AlgorithmComparisonController.get_collaborative_metrics()

        return {
            "success": True,
            "message": "Algorithm summary loaded successfully",
            "data": {
                "content_based": content["data"],
                "collaborative": collaborative["data"],
            },
        }

    @staticmethod
    def compare_algorithms() -> dict:
        summary = AlgorithmComparisonController.get_algorithm_summary()
        if not summary["success"]:
            return summary

        content = summary["data"]["content_based"]
        collaborative = summary["data"]["collaborative"]

        comparison_table = [
            {
                "metric": "Total Recommendations",
                "content_based": content["total_recommendations"],
                "collaborative": collaborative["total_recommendations"],
            },
            {
                "metric": "Average Score",
                "content_based": content["average_score"],
                "collaborative": collaborative["average_score"],
            },
            {
                "metric": "Unique Products Recommended",
                "content_based": content["unique_products_recommended"],
                "collaborative": collaborative["unique_products_recommended"],
            },
            {
                "metric": "Coverage",
                "content_based": content["coverage"],
                "collaborative": collaborative["coverage"],
            },
            {
                "metric": "Data Requirement",
                "content_based": content["data_requirement"],
                "collaborative": collaborative["data_requirement"],
            },
            {
                "metric": "Best Use Case",
                "content_based": content["best_use_case"],
                "collaborative": collaborative["best_use_case"],
            },
        ]

        has_data = (
            content["total_recommendations"] > 0
            or collaborative["total_recommendations"] > 0
        )

        return {
            "success": True,
            "message": "Algorithm comparison completed successfully",
            "data": {
                "content_based": content,
                "collaborative": collaborative,
                "comparison_table": comparison_table,
                "has_recommendation_data": has_data,
                "recommended_use": (
                    "Use Content-Based Filtering when product similarity is needed or when "
                    "customer purchase history is limited. Use Collaborative Filtering when "
                    "there is enough purchase data and personalized customer-based "
                    "recommendations are required."
                ),
            },
        }
