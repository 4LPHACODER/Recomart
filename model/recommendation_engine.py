from datetime import datetime

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import joinedload

from model.config import get_dev_purchase_limit
from model.customer_model import Customer
from model.database import get_engine, get_session
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation


class RecommendationEngine:
    """Content-based and collaborative filtering recommendation engine."""

    @staticmethod
    def get_available_products() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            products = db.query(Product).order_by(Product.product_name).all()
            if not products:
                return {
                    "success": False,
                    "message": "No products available. Import or add products first.",
                    "data": [],
                }
            return {
                "success": True,
                "message": "Products loaded for selection.",
                "data": [product.to_dict() for product in products],
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to load products: {exc}",
                "data": [],
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_available_customers() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            customers = db.query(Customer).order_by(Customer.full_name).all()
            if not customers:
                return {
                    "success": False,
                    "message": "No customers available. Import or add customers first.",
                    "data": [],
                }
            return {
                "success": True,
                "message": "Customers loaded for selection.",
                "data": [customer.to_dict() for customer in customers],
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to load customers: {exc}",
                "data": [],
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_content_based_recommendations(product_id: int, limit: int = 5) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            products = db.query(Product).all()

            if not products:
                return {
                    "success": False,
                    "message": "No products available for content-based recommendations.",
                    "data": [],
                }

            target = next((p for p in products if p.id == product_id), None)
            if not target:
                return {"success": False, "message": "Selected product not found.", "data": []}

            if len(products) < 2:
                return {
                    "success": False,
                    "message": "At least two products are required for content-based recommendations.",
                    "data": [],
                }

            feature_text = [
                f"{p.category or 'General'} {p.brand or 'Unknown'}"
                for p in products
            ]
            vectorizer = TfidfVectorizer(stop_words="english")
            text_matrix = vectorizer.fit_transform(feature_text).toarray()

            prices = np.array([p.unit_price or 0 for p in products]).reshape(-1, 1)
            ratings = np.array([p.rating or 4.0 for p in products]).reshape(-1, 1)

            price_norm = prices / (prices.max() + 1e-9)
            rating_norm = ratings / 5.0

            feature_matrix = np.hstack([text_matrix, price_norm, rating_norm])
            target_index = next(i for i, p in enumerate(products) if p.id == product_id)
            similarities = cosine_similarity(
                feature_matrix[target_index].reshape(1, -1),
                feature_matrix,
            ).flatten()

            ranked = sorted(
                [
                    (products[i], float(similarities[i]))
                    for i in range(len(products))
                    if products[i].id != product_id
                ],
                key=lambda item: item[1],
                reverse=True,
            )[:limit]

            recommendations = []
            for product, score in ranked:
                item = product.to_dict()
                item["recommendation_score"] = round(score, 4)
                recommendations.append(item)

            return {
                "success": True,
                "message": "Content-based recommendations generated successfully.",
                "data": recommendations,
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to generate content-based recommendations: {exc}",
                "data": [],
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_collaborative_recommendations(customer_id: int, limit: int = 5) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            purchases_query = (
                db.query(Purchase)
                .options(joinedload(Purchase.customer), joinedload(Purchase.product))
            )
            purchase_limit = get_dev_purchase_limit()
            if purchase_limit is not None:
                purchases_query = purchases_query.order_by(Purchase.id.desc()).limit(purchase_limit)
            purchases = purchases_query.all()

            if not purchases:
                return {
                    "success": False,
                    "message": "No purchase history available for collaborative filtering.",
                    "data": [],
                }

            target_customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not target_customer:
                return {"success": False, "message": "Selected customer not found.", "data": []}

            customers = db.query(Customer).all()
            products = db.query(Product).all()
            customer_ids = [c.id for c in customers]
            product_ids = [p.id for p in products]

            if len(customer_ids) < 2:
                return {
                    "success": False,
                    "message": "At least two customers are required for collaborative filtering.",
                    "data": [],
                }

            customer_index = {cid: idx for idx, cid in enumerate(customer_ids)}
            product_index = {pid: idx for idx, pid in enumerate(product_ids)}

            matrix = np.zeros((len(customer_ids), len(product_ids)))
            for purchase in purchases:
                if purchase.customer_id in customer_index and purchase.product_id in product_index:
                    c_idx = customer_index[purchase.customer_id]
                    p_idx = product_index[purchase.product_id]
                    matrix[c_idx, p_idx] += purchase.quantity

            if matrix.sum() == 0:
                return {
                    "success": False,
                    "message": "Not enough purchase data for collaborative filtering.",
                    "data": [],
                }

            target_idx = customer_index.get(customer_id)
            if target_idx is None:
                return {"success": False, "message": "Customer not found in purchase matrix.", "data": []}

            user_similarity = cosine_similarity(matrix[target_idx].reshape(1, -1), matrix).flatten()
            target_purchases = set(np.where(matrix[target_idx] > 0)[0])

            candidate_scores: dict[int, float] = {}
            for other_idx, similarity in enumerate(user_similarity):
                if other_idx == target_idx or similarity <= 0:
                    continue
                purchased_products = np.where(matrix[other_idx] > 0)[0]
                for product_pos in purchased_products:
                    if product_pos not in target_purchases:
                        product_id = product_ids[product_pos]
                        score = float(similarity * matrix[other_idx, product_pos])
                        candidate_scores[product_id] = candidate_scores.get(product_id, 0) + score

            if not candidate_scores:
                return {
                    "success": True,
                    "message": "No new collaborative recommendations found for this customer.",
                    "data": [],
                }

            ranked_product_ids = sorted(
                candidate_scores.items(),
                key=lambda item: item[1],
                reverse=True,
            )[:limit]

            product_lookup = {p.id: p for p in products}
            recommendations = []
            for pid, score in ranked_product_ids:
                product = product_lookup.get(pid)
                if product:
                    item = product.to_dict()
                    item["recommendation_score"] = round(score, 4)
                    recommendations.append(item)

            return {
                "success": True,
                "message": "Collaborative recommendations generated successfully.",
                "data": recommendations,
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to generate collaborative recommendations: {exc}",
                "data": [],
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def save_recommendations(
        customer_id: int,
        recommendations: list[dict],
        algorithm_type: str,
    ) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            for item in recommendations:
                db.add(
                    Recommendation(
                        customer_id=customer_id,
                        product_id=int(item["id"]),
                        algorithm_type=algorithm_type,
                        recommendation_score=float(item.get("recommendation_score", 0)),
                        created_at=datetime.utcnow(),
                    )
                )

            db.commit()
            return {
                "success": True,
                "message": f"Saved {len(recommendations)} recommendations.",
                "data": {"saved": len(recommendations)},
            }
        except Exception as exc:
            if db:
                db.rollback()
            return {
                "success": False,
                "message": f"Failed to save recommendations: {exc}",
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def clear_old_recommendations(customer_id: int | None = None, algorithm_type: str | None = None) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            query = db.query(Recommendation)

            if customer_id is not None:
                query = query.filter(Recommendation.customer_id == customer_id)
            if algorithm_type is not None:
                query = query.filter(Recommendation.algorithm_type == algorithm_type)

            deleted = query.delete()
            db.commit()
            return {
                "success": True,
                "message": f"Cleared {deleted} old recommendations.",
                "data": {"deleted": deleted},
            }
        except Exception as exc:
            if db:
                db.rollback()
            return {
                "success": False,
                "message": f"Failed to clear recommendations: {exc}",
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def get_saved_recommendations(customer_id: int | None = None) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            query = (
                db.query(Recommendation)
                .options(joinedload(Recommendation.customer), joinedload(Recommendation.product))
            )

            if customer_id is not None:
                query = query.filter(Recommendation.customer_id == customer_id)

            records = query.order_by(Recommendation.created_at.desc()).all()
            data = []
            for record in records:
                product = record.product.to_dict() if record.product else {}
                data.append(
                    {
                        "id": record.id,
                        "customer_id": record.customer_id,
                        "customer_name": record.customer.full_name if record.customer else None,
                        "algorithm_type": record.algorithm_type,
                        "recommendation_score": record.recommendation_score,
                        "created_at": record.created_at,
                        **product,
                    }
                )

            return {
                "success": True,
                "message": "Saved recommendations loaded.",
                "data": data,
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to load saved recommendations: {exc}",
                "data": [],
            }
        finally:
            if db:
                db.close()
