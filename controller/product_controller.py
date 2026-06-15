from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from model.database import get_engine, get_session
from model.logger import get_logger
from model.product_model import Product

logger = get_logger("product_controller")


class ProductController:
    """Handles product CRUD operations."""

    @staticmethod
    def _db_error_response(exc: Exception) -> dict:
        if isinstance(exc, OperationalError):
            return {
                "success": False,
                "message": "Database connection failed. Please check MySQL and your .env settings.",
            }
        if isinstance(exc, IntegrityError):
            return {
                "success": False,
                "message": "Product code already exists. Please use a unique product code.",
            }
        return {
            "success": False,
            "message": "A database error occurred. Please try again later.",
        }

    @staticmethod
    def _validate_product_data(data: dict, product_id: int | None = None) -> dict | None:
        product_code = (data.get("product_code") or "").strip()
        product_name = (data.get("product_name") or "").strip()
        category = (data.get("category") or "").strip()
        brand = (data.get("brand") or "").strip()

        if not product_code:
            return {"success": False, "message": "Product code is required."}
        if not product_name:
            return {"success": False, "message": "Product name is required."}
        if not category:
            return {"success": False, "message": "Category is required."}
        if not brand:
            return {"success": False, "message": "Brand is required."}

        try:
            unit_price = float(data.get("unit_price", ""))
            if unit_price < 0:
                raise ValueError
        except (TypeError, ValueError):
            return {"success": False, "message": "Unit price must be a valid number."}

        rating_raw = data.get("rating")
        rating = None
        if rating_raw not in (None, ""):
            try:
                rating = float(rating_raw)
                if rating < 1 or rating > 5:
                    raise ValueError
            except (TypeError, ValueError):
                return {
                    "success": False,
                    "message": "Rating must be a valid number between 1 and 5.",
                }

        try:
            stock_quantity = int(data.get("stock_quantity", ""))
            if stock_quantity < 0:
                raise ValueError
        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Stock quantity must be a valid non-negative integer.",
            }

        db = None
        try:
            get_engine()
            db = get_session()
            query = db.query(Product).filter(Product.product_code == product_code)
            if product_id is not None:
                query = query.filter(Product.id != product_id)
            if query.first():
                return {
                    "success": False,
                    "message": "Product code already exists. Please use a unique code.",
                }
        except (OperationalError, SQLAlchemyError):
            return {
                "success": False,
                "message": "Database connection failed. Please check MySQL and your .env settings.",
            }
        finally:
            if db:
                db.close()

        return None

    @staticmethod
    def get_all_products() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            products = db.query(Product).order_by(Product.id.desc()).all()
            data = [product.to_dict() for product in products]
            logger.info("Loaded %s products.", len(data))
            return {"success": True, "message": "Products loaded.", "data": data}
        except (OperationalError, SQLAlchemyError) as exc:
            logger.exception("Failed to load products.")
            return ProductController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def search_products(keyword: str) -> dict:
        keyword = (keyword or "").strip().lower()
        result = ProductController.get_all_products()
        if not result["success"]:
            return result

        if not keyword:
            return result

        filtered = [
            product
            for product in result["data"]
            if keyword in (product.get("product_code") or "").lower()
            or keyword in (product.get("product_name") or "").lower()
            or keyword in (product.get("category") or "").lower()
            or keyword in (product.get("brand") or "").lower()
        ]
        return {"success": True, "message": "Search completed.", "data": filtered}

    @staticmethod
    def add_product(product_data: dict) -> dict:
        validation_error = ProductController._validate_product_data(product_data)
        if validation_error:
            return validation_error

        db = None
        try:
            get_engine()
            db = get_session()
            product = Product(
                product_code=product_data["product_code"].strip(),
                product_name=product_data["product_name"].strip(),
                category=product_data["category"].strip(),
                brand=product_data["brand"].strip(),
                unit_price=float(product_data["unit_price"]),
                rating=float(product_data["rating"]) if product_data.get("rating") not in (None, "") else None,
                stock_quantity=int(product_data["stock_quantity"]),
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            return {
                "success": True,
                "message": "Product added successfully",
                "data": product.to_dict(),
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            return ProductController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def update_product(product_id: int, product_data: dict) -> dict:
        validation_error = ProductController._validate_product_data(product_data, product_id)
        if validation_error:
            return validation_error

        db = None
        try:
            get_engine()
            db = get_session()
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                return {"success": False, "message": "Product not found."}

            product.product_code = product_data["product_code"].strip()
            product.product_name = product_data["product_name"].strip()
            product.category = product_data["category"].strip()
            product.brand = product_data["brand"].strip()
            product.unit_price = float(product_data["unit_price"])
            product.rating = (
                float(product_data["rating"])
                if product_data.get("rating") not in (None, "")
                else None
            )
            product.stock_quantity = int(product_data["stock_quantity"])
            db.commit()
            db.refresh(product)
            return {
                "success": True,
                "message": "Product updated successfully",
                "data": product.to_dict(),
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            return ProductController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def delete_product(product_id: int) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                return {"success": False, "message": "Product not found."}

            db.delete(product)
            db.commit()
            return {"success": True, "message": "Product deleted successfully"}
        except IntegrityError:
            return {
                "success": False,
                "message": "Cannot delete product because it is linked to existing purchases.",
            }
        except (OperationalError, SQLAlchemyError) as exc:
            return ProductController._db_error_response(exc)
        finally:
            if db:
                db.close()
