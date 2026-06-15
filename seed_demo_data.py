"""Seed demo products, customers, and purchases directly into the database."""

from model.database import test_connection
from model.seed_demo_data import seed_demo_data


def main() -> None:
    print("RecoMart — Demo Data Seeding")
    print("-" * 40)

    try:
        print("Testing database connection...")
        test_connection()
        print("Database connection successful.")
    except Exception as exc:
        print("ERROR: Could not connect to the database.")
        print(f"Details: {exc}")
        print("\nRun 'python setup_database.py' first.")
        return

    try:
        print("\nSeeding demo data into database (skips if records already exist)...")
        result = seed_demo_data()
    except Exception as exc:
        print("ERROR: Failed to seed demo data.")
        print(f"Details: {exc}")
        return

    if result.get("skipped"):
        print(result["message"])
        data = result.get("data", {})
        if data:
            print(f"  Products in DB: {data.get('products_in_db', 0)}")
            print(f"  Customers in DB: {data.get('customers_in_db', 0)}")
            print(f"  Purchases in DB: {data.get('purchases_in_db', 0)}")
        return

    if not result["success"]:
        print("ERROR:", result["message"])
        return

    data = result.get("data", {})
    print(result["message"])
    print(f"  Products imported: {data.get('products_imported', 0)}")
    print(f"  Customers imported: {data.get('customers_imported', 0)}")
    print(f"  Purchases imported: {data.get('purchases_imported', 0)}")
    print(f"  Products in DB: {data.get('products_in_db', 0)}")
    print(f"  Customers in DB: {data.get('customers_in_db', 0)}")
    print(f"  Purchases in DB: {data.get('purchases_in_db', 0)}")
    print(f"  Total sales: {data.get('total_sales', 0):,.2f}")
    print("\nDemo data ready. Run 'python main.py' to explore the application.")


if __name__ == "__main__":
    main()
