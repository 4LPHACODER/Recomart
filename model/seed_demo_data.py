from model.demo_data_generator import DemoDataGenerator


def is_database_empty() -> bool:
    return DemoDataGenerator.is_database_empty()


def seed_demo_data() -> dict:
    """Seed demo products, customers, and purchases when the database is empty."""
    return DemoDataGenerator.seed_all()
