import random
from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.product_model import Product
from model.purchase_model import Purchase
from model.recommendation_model import Recommendation  # noqa: F401 — register mapper

PRODUCT_NAMES = [
    "Wireless Mouse",
    "Mechanical Keyboard",
    "Gaming Headset",
    "Bluetooth Speaker",
    "USB-C Hub",
    "Laptop Stand",
    "Webcam",
    "Power Bank",
    "Smart Watch",
    "Portable SSD",
    "Wireless Earbuds",
    "Monitor Light Bar",
    "Office Chair",
    "Desk Lamp",
    "HDMI Adapter",
    "Router",
    "Graphic Tablet",
    "External HDD",
    "Microphone",
    "Cooling Pad",
]

CATEGORIES = [
    "Electronics",
    "Accessories",
    "Office Equipment",
    "Networking",
    "Audio Devices",
]

BRANDS = [
    "Logitech",
    "Razer",
    "Dell",
    "TP-Link",
    "Samsung",
    "Kingston",
    "JBL",
    "Sony",
]

ADDRESSES = [
    "Manila, Philippines",
    "Quezon City, Philippines",
    "Makati, Philippines",
    "Cebu City, Philippines",
    "Davao City, Philippines",
    "Pasig, Philippines",
    "Taguig, Philippines",
    "Iloilo City, Philippines",
    "Baguio, Philippines",
    "Cagayan de Oro, Philippines",
    "Bacolod, Philippines",
    "Angeles City, Philippines",
    "Zamboanga City, Philippines",
    "Antipolo, Philippines",
    "Caloocan, Philippines",
    "Mandaluyong, Philippines",
    "Parañaque, Philippines",
    "Las Piñas, Philippines",
    "General Santos, Philippines",
    "Tarlac City, Philippines",
]

POPULAR_PRODUCT_INDEXES = [0, 1, 8, 10, 3]
POPULAR_CUSTOMER_INDEXES = [3, 11, 16, 0, 7]


class DemoDataGenerator:
    """Seeds realistic demo records directly into MySQL."""

    @staticmethod
    def get_product_count() -> int:
        db = None
        try:
            get_engine()
            db = get_session()
            return int(db.query(func.count(Product.id)).scalar() or 0)
        except (OperationalError, SQLAlchemyError):
            return 0
        finally:
            if db:
                db.close()

    @staticmethod
    def is_database_empty() -> bool:
        db = None
        try:
            get_engine()
            db = get_session()
            products = db.query(func.count(Product.id)).scalar() or 0
            customers = db.query(func.count(Customer.id)).scalar() or 0
            purchases = db.query(func.count(Purchase.id)).scalar() or 0
            return products == 0 and customers == 0 and purchases == 0
        except (OperationalError, SQLAlchemyError):
            return False
        finally:
            if db:
                db.close()

    @staticmethod
    def get_db_counts() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            return {
                "products_in_db": int(db.query(func.count(Product.id)).scalar() or 0),
                "customers_in_db": int(db.query(func.count(Customer.id)).scalar() or 0),
                "purchases_in_db": int(db.query(func.count(Purchase.id)).scalar() or 0),
                "total_sales": round(
                    float(db.query(func.coalesce(func.sum(Purchase.total_price), 0)).scalar() or 0),
                    2,
                ),
            }
        except (OperationalError, SQLAlchemyError):
            return {
                "products_in_db": 0,
                "customers_in_db": 0,
                "purchases_in_db": 0,
                "total_sales": 0.0,
            }
        finally:
            if db:
                db.close()

    @staticmethod
    def _build_product_records() -> list[dict]:
        rng = random.Random(42)
        records = []
        for index, name in enumerate(PRODUCT_NAMES):
            records.append(
                {
                    "product_code": f"PRD-{index + 1:03d}",
                    "product_name": name,
                    "category": CATEGORIES[index % len(CATEGORIES)],
                    "brand": BRANDS[index % len(BRANDS)],
                    "unit_price": round(rng.uniform(100, 5000), 2),
                    "rating": round(rng.uniform(3.5, 5.0), 1),
                    "stock_quantity": rng.randint(20, 500),
                }
            )
        return records

    @staticmethod
    def _build_customer_records() -> list[dict]:
        records = []
        for index in range(20):
            code = str(1001 + index)
            records.append(
                {
                    "customer_code": code,
                    "full_name": f"Customer {code}",
                    "email": f"customer{code}@demo.com",
                    "phone": f"0917{index:07d}",
                    "address": ADDRESSES[index],
                }
            )
        return records

    @staticmethod
    def seed_products() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            imported = 0
            skipped = 0

            for item in DemoDataGenerator._build_product_records():
                existing = (
                    db.query(Product)
                    .filter(Product.product_code == item["product_code"])
                    .first()
                )
                if existing:
                    skipped += 1
                    continue
                db.add(Product(**item))
                imported += 1

            db.commit()
            return {
                "success": True,
                "message": f"Seeded {imported} products ({skipped} skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return {"success": False, "message": f"Failed to seed products: {exc}"}
        finally:
            if db:
                db.close()

    @staticmethod
    def seed_customers() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            imported = 0
            skipped = 0

            for item in DemoDataGenerator._build_customer_records():
                existing = (
                    db.query(Customer)
                    .filter(Customer.customer_code == item["customer_code"])
                    .first()
                )
                if existing:
                    skipped += 1
                    continue
                db.add(Customer(**item))
                imported += 1

            db.commit()
            return {
                "success": True,
                "message": f"Seeded {imported} customers ({skipped} skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return {"success": False, "message": f"Failed to seed customers: {exc}"}
        finally:
            if db:
                db.close()

    @staticmethod
    def seed_purchases() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()

            products = db.query(Product).all()
            customers = db.query(Customer).all()
            if not products or not customers:
                return {
                    "success": False,
                    "message": "Products and customers must exist before seeding purchases.",
                }

            existing_keys = set()
            for purchase in db.query(Purchase).all():
                customer = db.query(Customer).filter(Customer.id == purchase.customer_id).first()
                product = db.query(Product).filter(Product.id == purchase.product_id).first()
                if customer and product:
                    existing_keys.add(
                        (purchase.invoice_no, customer.customer_code, product.product_code)
                    )

            rng = random.Random(99)
            product_pool = [products[i] for i in POPULAR_PRODUCT_INDEXES if i < len(products)] + products
            customer_pool = [customers[i] for i in POPULAR_CUSTOMER_INDEXES if i < len(customers)] + customers
            start_date = datetime.utcnow() - timedelta(days=180)

            imported = 0
            skipped = 0

            for index in range(100):
                invoice_no = f"INV{index + 1:04d}"
                product = rng.choice(product_pool)
                customer = rng.choice(customer_pool)
                key = (invoice_no, customer.customer_code, product.product_code)
                if key in existing_keys:
                    skipped += 1
                    continue

                quantity = rng.randint(1, 5)
                unit_price = float(product.unit_price)
                total_price = round(unit_price * quantity, 2)
                purchase_date = start_date + timedelta(days=rng.randint(0, 179))

                db.add(
                    Purchase(
                        invoice_no=invoice_no,
                        customer_id=customer.id,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=unit_price,
                        total_price=total_price,
                        purchase_date=purchase_date,
                    )
                )
                existing_keys.add(key)
                imported += 1

            db.commit()
            return {
                "success": True,
                "message": f"Seeded {imported} purchases ({skipped} skipped).",
                "data": {"imported": imported, "skipped": skipped},
            }
        except (OperationalError, SQLAlchemyError) as exc:
            if db:
                db.rollback()
            return {"success": False, "message": f"Failed to seed purchases: {exc}"}
        finally:
            if db:
                db.close()

    @staticmethod
    def seed_all(force: bool = False) -> dict:
        if not force and DemoDataGenerator.get_product_count() > 0:
            counts = DemoDataGenerator.get_db_counts()
            return {
                "success": True,
                "skipped": True,
                "message": "Database already has data — skipping seed.",
                "data": counts,
            }

        products_result = DemoDataGenerator.seed_products()
        if not products_result["success"]:
            return products_result

        customers_result = DemoDataGenerator.seed_customers()
        if not customers_result["success"]:
            return customers_result

        purchases_result = DemoDataGenerator.seed_purchases()
        if not purchases_result["success"]:
            return purchases_result

        counts = DemoDataGenerator.get_db_counts()
        return {
            "success": True,
            "skipped": False,
            "message": "Demo data seeded successfully.",
            "data": {
                "products_imported": products_result["data"]["imported"],
                "customers_imported": customers_result["data"]["imported"],
                "purchases_imported": purchases_result["data"]["imported"],
                **counts,
            },
        }
