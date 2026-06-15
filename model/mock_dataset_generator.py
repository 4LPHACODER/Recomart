import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from model.config import MOCK_DATASET_PATH

PRODUCTS = [
    {"product_code": "PRD-001", "product_name": "Wireless Mouse", "category": "Electronics", "brand": "LogiTech", "unit_price": 29.99, "rating": 4.5, "stock_quantity": 120},
    {"product_code": "PRD-002", "product_name": "Mechanical Keyboard", "category": "Electronics", "brand": "KeyMaster", "unit_price": 89.99, "rating": 4.7, "stock_quantity": 85},
    {"product_code": "PRD-003", "product_name": "Gaming Headset", "category": "Audio", "brand": "SoundPro", "unit_price": 59.99, "rating": 4.4, "stock_quantity": 95},
    {"product_code": "PRD-004", "product_name": "Bluetooth Speaker", "category": "Audio", "brand": "BeatBox", "unit_price": 49.99, "rating": 4.3, "stock_quantity": 110},
    {"product_code": "PRD-005", "product_name": "USB-C Hub", "category": "Accessories", "brand": "ConnectPro", "unit_price": 39.99, "rating": 4.2, "stock_quantity": 150},
    {"product_code": "PRD-006", "product_name": "Laptop Stand", "category": "Accessories", "brand": "ErgoDesk", "unit_price": 34.99, "rating": 4.6, "stock_quantity": 75},
    {"product_code": "PRD-007", "product_name": "Webcam", "category": "Electronics", "brand": "ClearView", "unit_price": 45.99, "rating": 4.1, "stock_quantity": 60},
    {"product_code": "PRD-008", "product_name": "Power Bank", "category": "Electronics", "brand": "ChargeMax", "unit_price": 24.99, "rating": 4.0, "stock_quantity": 200},
    {"product_code": "PRD-009", "product_name": "Smart Watch", "category": "Wearables", "brand": "TimeTech", "unit_price": 199.99, "rating": 4.8, "stock_quantity": 45},
    {"product_code": "PRD-010", "product_name": "Portable SSD", "category": "Storage", "brand": "DataFast", "unit_price": 79.99, "rating": 4.7, "stock_quantity": 90},
    {"product_code": "PRD-011", "product_name": "Wireless Earbuds", "category": "Audio", "brand": "SoundPro", "unit_price": 69.99, "rating": 4.5, "stock_quantity": 130},
    {"product_code": "PRD-012", "product_name": "Monitor Light Bar", "category": "Accessories", "brand": "BrightDesk", "unit_price": 54.99, "rating": 4.3, "stock_quantity": 55},
    {"product_code": "PRD-013", "product_name": "Office Chair", "category": "Furniture", "brand": "ComfortSeat", "unit_price": 249.99, "rating": 4.6, "stock_quantity": 30},
    {"product_code": "PRD-014", "product_name": "Desk Lamp", "category": "Furniture", "brand": "BrightDesk", "unit_price": 32.99, "rating": 4.2, "stock_quantity": 80},
    {"product_code": "PRD-015", "product_name": "HDMI Adapter", "category": "Accessories", "brand": "ConnectPro", "unit_price": 14.99, "rating": 4.0, "stock_quantity": 175},
    {"product_code": "PRD-016", "product_name": "Router", "category": "Networking", "brand": "NetLink", "unit_price": 89.99, "rating": 4.4, "stock_quantity": 40},
    {"product_code": "PRD-017", "product_name": "Graphic Tablet", "category": "Electronics", "brand": "DrawPad", "unit_price": 129.99, "rating": 4.5, "stock_quantity": 35},
    {"product_code": "PRD-018", "product_name": "External HDD", "category": "Storage", "brand": "DataFast", "unit_price": 64.99, "rating": 4.3, "stock_quantity": 70},
    {"product_code": "PRD-019", "product_name": "Microphone", "category": "Audio", "brand": "SoundPro", "unit_price": 99.99, "rating": 4.6, "stock_quantity": 50},
    {"product_code": "PRD-020", "product_name": "Cooling Pad", "category": "Accessories", "brand": "CoolTech", "unit_price": 27.99, "rating": 4.1, "stock_quantity": 100},
]

CUSTOMER_ADDRESSES = [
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

# Skew toward popular products/customers for realistic dashboard top lists.
POPULAR_PRODUCT_CODES = ["PRD-001", "PRD-002", "PRD-009", "PRD-011", "PRD-004"]
POPULAR_CUSTOMER_CODES = ["1004", "1012", "1017", "1001", "1008"]


class MockDatasetGenerator:
    """Generates a lightweight mock retail dataset for development and demos."""

    @staticmethod
    def generate_mock_dataset(output_path: Path | None = None) -> Path:
        path = output_path or MOCK_DATASET_PATH
        path.parent.mkdir(parents=True, exist_ok=True)

        products_df = MockDatasetGenerator._build_products_df()
        customers_df = MockDatasetGenerator._build_customers_df()
        purchases_df = MockDatasetGenerator._build_purchases_df(products_df, customers_df)

        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            products_df.to_excel(writer, sheet_name="Products", index=False)
            customers_df.to_excel(writer, sheet_name="Customers", index=False)
            purchases_df.to_excel(writer, sheet_name="Purchases", index=False)

        return path

    @staticmethod
    def _build_products_df() -> pd.DataFrame:
        return pd.DataFrame(PRODUCTS)

    @staticmethod
    def _build_customers_df() -> pd.DataFrame:
        customers = []
        for index in range(20):
            code = str(1001 + index)
            customers.append(
                {
                    "customer_code": code,
                    "full_name": f"Customer {code}",
                    "email": f"customer{code}@demo.com",
                    "phone": f"0917{index:07d}",
                    "address": CUSTOMER_ADDRESSES[index],
                }
            )
        return pd.DataFrame(customers)

    @staticmethod
    def _build_purchases_df(products_df: pd.DataFrame, customers_df: pd.DataFrame) -> pd.DataFrame:
        rng = random.Random(42)
        product_lookup = products_df.set_index("product_code").to_dict("index")
        customer_codes = customers_df["customer_code"].tolist()
        address_lookup = customers_df.set_index("customer_code")["address"].to_dict()

        product_pool = POPULAR_PRODUCT_CODES * 4 + products_df["product_code"].tolist()
        customer_pool = POPULAR_CUSTOMER_CODES * 4 + customer_codes

        start_date = datetime.now() - timedelta(days=365)
        purchases = []

        for index in range(100):
            product_code = rng.choice(product_pool)
            customer_code = rng.choice(customer_pool)
            product = product_lookup[product_code]
            quantity = rng.randint(1, 5)
            unit_price = float(product["unit_price"])
            days_offset = rng.randint(0, 364)
            purchase_date = start_date + timedelta(days=days_offset)

            purchases.append(
                {
                    "InvoiceNo": f"INV-{1001 + index:04d}",
                    "StockCode": product_code,
                    "Description": product["product_name"],
                    "Quantity": quantity,
                    "InvoiceDate": purchase_date,
                    "UnitPrice": unit_price,
                    "CustomerID": int(customer_code),
                    "Country": address_lookup[customer_code],
                }
            )

        return pd.DataFrame(purchases)
