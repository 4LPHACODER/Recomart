from datetime import datetime

from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from sqlalchemy.orm import joinedload

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.logger import get_logger
from model.product_model import Product
from model.purchase_model import Purchase

logger = get_logger("purchase_controller")


class PurchaseController:
    """Handles purchase operations and stock updates."""

    @staticmethod
    def _db_error_response(exc: Exception) -> dict:
        if isinstance(exc, OperationalError):
            return {
                "success": False,
                "message": "Database connection failed. Please check MySQL and your .env settings.",
            }
        return {
            "success": False,
            "message": "A database error occurred. Please try again later.",
        }

    @staticmethod
    def get_all_purchases() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            purchases = (
                db.query(Purchase)
                .options(joinedload(Purchase.customer), joinedload(Purchase.product))
                .order_by(Purchase.id.desc())
                .all()
            )
            data = [purchase.to_dict() for purchase in purchases]
            logger.info("Loaded %s purchases.", len(data))
            return {"success": True, "message": "Purchases loaded.", "data": data}
        except (OperationalError, SQLAlchemyError) as exc:
            logger.exception("Failed to load purchases.")
            return PurchaseController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def search_purchases(keyword: str) -> dict:
        keyword = (keyword or "").strip().lower()
        result = PurchaseController.get_all_purchases()
        if not result["success"]:
            return result

        if not keyword:
            return result

        filtered = [
            purchase
            for purchase in result["data"]
            if keyword in (purchase.get("invoice_no") or "").lower()
            or keyword in (purchase.get("customer_name") or "").lower()
            or keyword in (purchase.get("product_name") or "").lower()
        ]
        return {"success": True, "message": "Search completed.", "data": filtered}

    @staticmethod
    def add_purchase(purchase_data: dict) -> dict:
        invoice_no = (purchase_data.get("invoice_no") or "").strip()
        customer_id = purchase_data.get("customer_id")
        product_id = purchase_data.get("product_id")

        if not invoice_no:
            return {"success": False, "message": "Invoice number is required."}
        if not customer_id:
            return {"success": False, "message": "Customer is required."}
        if not product_id:
            return {"success": False, "message": "Product is required."}

        try:
            customer_id = int(customer_id)
            product_id = int(product_id)
            quantity = int(purchase_data.get("quantity", ""))
            if quantity <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Quantity must be a valid positive integer.",
            }

        db = None
        try:
            get_engine()
            db = get_session()

            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return {"success": False, "message": "Selected customer was not found."}

            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                return {"success": False, "message": "Selected product was not found."}

            if product.stock_quantity <= 0:
                return {
                    "success": False,
                    "message": "Cannot record purchase because product stock is zero.",
                }

            if product.stock_quantity < quantity:
                return {
                    "success": False,
                    "message": (
                        f"Insufficient stock. Only {product.stock_quantity} unit(s) available."
                    ),
                }

            unit_price = float(product.unit_price)
            total_price = round(quantity * unit_price, 2)

            purchase = Purchase(
                invoice_no=invoice_no,
                customer_id=customer_id,
                product_id=product_id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price,
                purchase_date=datetime.utcnow(),
            )
            product.stock_quantity -= quantity

            db.add(purchase)
            db.commit()
            db.refresh(purchase)

            purchase = (
                db.query(Purchase)
                .options(joinedload(Purchase.customer), joinedload(Purchase.product))
                .filter(Purchase.id == purchase.id)
                .first()
            )
            return {
                "success": True,
                "message": "Purchase recorded successfully",
                "data": purchase.to_dict(),
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return PurchaseController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def delete_purchase(purchase_id: int) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
            if not purchase:
                return {"success": False, "message": "Purchase not found."}

            db.delete(purchase)
            db.commit()
            return {"success": True, "message": "Purchase deleted successfully"}
        except (OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return PurchaseController._db_error_response(exc)
        finally:
            if db:
                db.close()
