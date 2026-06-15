"""Drop all tables, recreate schema, seed admin account, and load demo data."""

from model.database import reset_db, test_connection
from model.demo_data_generator import DemoDataGenerator
from model.logger import get_logger
from model.seed_admin import seed_default_admin

logger = get_logger("reset_database")


def main() -> None:
    print("RecoMart — Database Reset")
    print("-" * 40)

    try:
        print("Connecting to MySQL...")
        test_connection()
        print("Database connection successful.")
        logger.info("Database connection successful.")
    except Exception as exc:
        print("ERROR: Could not connect to the database.")
        print(f"Details: {exc}")
        logger.exception("Database connection failed during reset.")
        return

    try:
        print("\nDropping and recreating all tables...")
        reset_db()
        print("All tables recreated.")
        logger.info("Database tables dropped and recreated.")
    except Exception as exc:
        print("ERROR: Failed to reset database schema.")
        print(f"Details: {exc}")
        logger.exception("Failed to reset database schema.")
        return

    try:
        print("\nSeeding default administrator...")
        seed_default_admin()
        logger.info("Default admin account seeded.")
    except Exception as exc:
        print("ERROR: Failed to seed default admin account.")
        print(f"Details: {exc}")
        logger.exception("Failed to seed default admin.")
        return

    try:
        print("\nSeeding demo data (20 products, 20 customers, 100 purchases)...")
        seed_result = DemoDataGenerator.seed_all(force=True)
        if not seed_result["success"]:
            print("ERROR:", seed_result["message"])
            logger.error("Demo data seed failed: %s", seed_result["message"])
            return
    except Exception as exc:
        print("ERROR: Failed to seed demo data.")
        print(f"Details: {exc}")
        logger.exception("Failed to seed demo data.")
        return

    counts = DemoDataGenerator.get_db_counts()
    print("\nDemo data loaded:")
    print(f"  Products in DB: {counts['products_in_db']}")
    print(f"  Customers in DB: {counts['customers_in_db']}")
    print(f"  Purchases in DB: {counts['purchases_in_db']}")
    print(f"  Total sales: {counts['total_sales']:,.2f}")
    print("\nDatabase reset completed successfully.")
    logger.info(
        "Database reset completed. products=%s customers=%s purchases=%s",
        counts["products_in_db"],
        counts["customers_in_db"],
        counts["purchases_in_db"],
    )


if __name__ == "__main__":
    main()
