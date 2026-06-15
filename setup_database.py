"""Initialize the RecoMart database and seed the default administrator."""

from model.database import init_db, test_connection
from model.seed_admin import seed_default_admin


def main() -> None:
    print("RecoMart — Database Setup")
    print("-" * 40)

    try:
        print("Testing database connection...")
        test_connection()
        print("Database connection successful.")
    except Exception as exc:
        print("ERROR: Could not connect to the database.")
        print(f"Details: {exc}")
        print("\nPlease check:")
        print("  1. MySQL server is running")
        print("  2. Database 'recomart_db' exists")
        print("  3. .env credentials are correct")
        return

    try:
        print("\nCreating database tables...")
        init_db()
        print("All tables created successfully.")
    except Exception as exc:
        print("ERROR: Failed to create database tables.")
        print(f"Details: {exc}")
        return

    try:
        print("\nSeeding default administrator...")
        seed_default_admin()
    except Exception as exc:
        print("ERROR: Failed to seed default admin account.")
        print(f"Details: {exc}")
        return

    print("\nDatabase setup completed successfully.")
    print("You can now run the application with: python main.py")
    print("Optional demo data: python seed_demo_data.py")


if __name__ == "__main__":
    main()
