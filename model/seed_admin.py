from model.admin_model import Admin
from model.database import get_engine, get_session


def seed_default_admin() -> None:
    """Create the default administrator account if none exists."""
    get_engine()
    db = get_session()

    try:
        existing_admin = db.query(Admin).first()
        if existing_admin:
            print("Default admin already exists — skipping seed.")
            return

        # Password stored as plain text for development only.
        # Password hashing should be added before production.
        default_admin = Admin(
            username="admin",
            password="admin123",
            full_name="RecoMart Administrator",
        )
        db.add(default_admin)
        db.commit()
        print("Default admin account created successfully.")
        print("  Username: admin")
        print("  Password: admin123")
    except Exception as exc:
        db.rollback()
        raise exc
    finally:
        db.close()
