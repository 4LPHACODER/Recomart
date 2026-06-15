from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.dataset_loader import DatasetLoader
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation  # noqa: F401 — register mapper

_loader = DatasetLoader()


class DatasetController:
    """Handles dataset loading, preview, and database import."""

    @staticmethod
    def _db_error_response(exc: Exception) -> dict:
        if isinstance(exc, OperationalError):
            return {
                "success": False,
                "message": "Database connection failed. Please check MySQL and your .env settings.",
            }
        return {
            "success": False,
            "message": f"A database error occurred: {exc}",
        }

    @staticmethod
    def load_dataset_summary() -> dict:
        return _loader.get_dataset_summary()

    @staticmethod
    def reload_dataset() -> dict:
        _loader.reset()
        return _loader.get_dataset_summary()

    @staticmethod
    def import_online_retail_dataset() -> dict:
        from model.config import PRODUCTION_DATASET_PATH

        if not PRODUCTION_DATASET_PATH.exists():
            return {
                "success": False,
                "message": "Online Retail.xlsx not found in model/datasets/.",
            }

        _loader.use_dataset_path(PRODUCTION_DATASET_PATH)
        summary = _loader.get_dataset_summary()
        if not summary["success"]:
            return summary

        sync_result = DatasetController.sync_missing_records(import_purchases=True)
        if not sync_result["success"]:
            return sync_result

        counts = DatasetController.get_db_import_counts()
        imported = sync_result["data"]
        products_added = imported["products_imported"]
        customers_added = imported["customers_imported"]
        purchases_added = imported["purchases_imported"]
        total_skipped = (
            imported["products_skipped"]
            + imported["customers_skipped"]
            + imported["purchases_skipped"]
        )
        db = counts["data"] if counts["success"] else {}

        if products_added == 0 and customers_added == 0 and purchases_added == 0:
            message = (
                "No new records imported from Online Retail "
                f"({total_skipped} duplicates skipped). "
                "Existing data may already include these rows."
            )
            success = False
        else:
            message = (
                f"Imported {products_added:,} products, {customers_added:,} customers, "
                f"{purchases_added:,} purchases from Online Retail "
                f"({total_skipped:,} duplicates skipped)."
            )
            if db:
                message += (
                    f" DB now has {db.get('products_in_db', 0):,} products, "
                    f"{db.get('customers_in_db', 0):,} customers, "
                    f"{db.get('purchases_in_db', 0):,} purchases."
                )
            success = True

        return {
            "success": success,
            "message": message,
            "data": {
                **imported,
                **db,
            },
        }

    @staticmethod
    def get_db_import_counts() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            products_in_db = db.query(func.count(Product.id)).scalar() or 0
            customers_in_db = db.query(func.count(Customer.id)).scalar() or 0
            purchases_in_db = db.query(func.count(Purchase.id)).scalar() or 0
            total_sales = db.query(func.coalesce(func.sum(Purchase.total_price), 0)).scalar() or 0

            return {
                "success": True,
                "message": "Database import counts loaded.",
                "data": {
                    "products_in_db": int(products_in_db),
                    "customers_in_db": int(customers_in_db),
                    "purchases_in_db": int(purchases_in_db),
                    "total_sales": round(float(total_sales), 2),
                },
            }
        except (OperationalError, SQLAlchemyError) as exc:
            return DatasetController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def sync_missing_records(
        import_products: bool = True,
        import_customers: bool = True,
        import_purchases: bool = True,
    ) -> dict:
        counts = {
            "products_imported": 0,
            "products_skipped": 0,
            "customers_imported": 0,
            "customers_skipped": 0,
            "purchases_imported": 0,
            "purchases_skipped": 0,
        }

        if import_products:
            products_result = DatasetController.import_products_from_dataset()
            if not products_result["success"]:
                return products_result
            counts["products_imported"] = products_result["data"]["imported"]
            counts["products_skipped"] = products_result["data"]["skipped"]

        if import_customers:
            customers_result = DatasetController.import_customers_from_dataset()
            if not customers_result["success"]:
                return customers_result
            counts["customers_imported"] = customers_result["data"]["imported"]
            counts["customers_skipped"] = customers_result["data"]["skipped"]

        if import_purchases:
            purchases_result = DatasetController.import_purchases_from_dataset()
            if not purchases_result["success"]:
                return purchases_result
            counts["purchases_imported"] = purchases_result["data"]["imported"]
            counts["purchases_skipped"] = purchases_result["data"]["skipped"]

        return {
            "success": True,
            "message": "Missing dataset records synced.",
            "data": counts,
        }

    @staticmethod
    def preview_dataset(limit: int = 20) -> dict:
        clean_result = _loader.get_clean_data()
        if not clean_result["success"]:
            return clean_result

        df = clean_result["data"]
        preview = df.head(limit).copy()
        preview["InvoiceDate"] = preview["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
        records = preview.to_dict(orient="records")

        return {
            "success": True,
            "message": f"Showing first {min(limit, len(records))} rows",
            "data": records,
        }

    @staticmethod
    def import_products_from_dataset() -> dict:
        products_result = _loader.get_products_from_dataset()
        if not products_result["success"]:
            return products_result

        db = None
        try:
            get_engine()
            db = get_session()
            imported = 0
            skipped = 0
            seen_codes: set[str] = set()

            for item in products_result["data"]:
                product_code = str(item["product_code"])
                if product_code in seen_codes:
                    skipped += 1
                    continue

                existing = (
                    db.query(Product)
                    .filter(Product.product_code == product_code)
                    .first()
                )
                if existing:
                    seen_codes.add(product_code)
                    skipped += 1
                    continue

                product = Product(
                    product_code=product_code,
                    product_name=str(item["product_name"])[:200],
                    category=item.get("category", "General"),
                    brand=item.get("brand", "Unknown"),
                    unit_price=float(item["unit_price"]),
                    rating=float(item.get("rating", 4.0)),
                    stock_quantity=int(item["stock_quantity"]),
                )
                db.add(product)
                seen_codes.add(product_code)
                imported += 1

            db.commit()
            return {
                "success": True,
                "message": f"Imported {imported} products ({skipped} duplicates skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return DatasetController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def import_customers_from_dataset() -> dict:
        customers_result = _loader.get_customers_from_dataset()
        if not customers_result["success"]:
            return customers_result

        db = None
        try:
            get_engine()
            db = get_session()
            imported = 0
            skipped = 0
            seen_codes: set[str] = set()

            for item in customers_result["data"]:
                customer_code = str(item["customer_code"])
                if customer_code in seen_codes:
                    skipped += 1
                    continue

                existing = (
                    db.query(Customer)
                    .filter(Customer.customer_code == customer_code)
                    .first()
                )
                if existing:
                    seen_codes.add(customer_code)
                    skipped += 1
                    continue

                customer = Customer(
                    customer_code=customer_code,
                    full_name=str(item["full_name"]),
                    email=item.get("email") or None,
                    phone=item.get("phone") or None,
                    address=str(item.get("address") or "Unknown"),
                )
                db.add(customer)
                seen_codes.add(customer_code)
                imported += 1

            db.commit()
            return {
                "success": True,
                "message": f"Imported {imported} customers ({skipped} duplicates skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return DatasetController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def import_purchases_from_dataset() -> dict:
        purchases_result = _loader.get_purchases_from_dataset()
        if not purchases_result["success"]:
            return purchases_result

        db = None
        try:
            get_engine()
            db = get_session()

            customers = {
                customer.customer_code: customer.id
                for customer in db.query(Customer).all()
            }
            products = {
                product.product_code: product.id
                for product in db.query(Product).all()
            }

            if not customers:
                return {
                    "success": False,
                    "message": "No customers found in database. Import customers first.",
                }
            if not products:
                return {
                    "success": False,
                    "message": "No products found in database. Import products first.",
                }

            existing_keys = set()
            for purchase in db.query(Purchase).all():
                customer = db.query(Customer).filter(Customer.id == purchase.customer_id).first()
                product = db.query(Product).filter(Product.id == purchase.product_id).first()
                if customer and product:
                    existing_keys.add(
                        (purchase.invoice_no, customer.customer_code, product.product_code)
                    )

            imported = 0
            skipped = 0
            batch_size = 1000

            for index, item in enumerate(purchases_result["data"], start=1):
                customer_code = str(item["customer_code"])
                product_code = str(item["product_code"])
                invoice_no = str(item["invoice_no"])
                key = (invoice_no, customer_code, product_code)

                if key in existing_keys:
                    skipped += 1
                    continue

                customer_id = customers.get(customer_code)
                product_id = products.get(product_code)
                if not customer_id or not product_id:
                    skipped += 1
                    continue

                purchase = Purchase(
                    invoice_no=invoice_no,
                    customer_id=customer_id,
                    product_id=product_id,
                    quantity=int(item["quantity"]),
                    unit_price=float(item["unit_price"]),
                    total_price=float(item["total_price"]),
                    purchase_date=item["purchase_date"],
                )
                db.add(purchase)
                existing_keys.add(key)
                imported += 1

                if index % batch_size == 0:
                    db.commit()

            db.commit()
            return {
                "success": True,
                "message": f"Imported {imported} purchases ({skipped} duplicates skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return DatasetController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def import_all_dataset_records() -> dict:
        summary = DatasetController.load_dataset_summary()
        if not summary["success"]:
            return summary

        products_result = DatasetController.import_products_from_dataset()
        if not products_result["success"]:
            return products_result

        customers_result = DatasetController.import_customers_from_dataset()
        if not customers_result["success"]:
            return customers_result

        purchases_result = DatasetController.import_purchases_from_dataset()
        if not purchases_result["success"]:
            return purchases_result

        return {
            "success": True,
            "message": (
                "All dataset records imported successfully. "
                f"Products: {products_result['data']['imported']}, "
                f"Customers: {customers_result['data']['imported']}, "
                f"Purchases: {purchases_result['data']['imported']}."
            ),
            "data": {
                "products": products_result["data"],
                "customers": customers_result["data"],
                "purchases": purchases_result["data"],
            },
        }
