from sqlalchemy.exc import OperationalError, SQLAlchemyError

from model.admin_model import Admin
from model.database import get_engine, get_session
from model.logger import get_logger

logger = get_logger("auth_controller")


class AuthController:
    """Handles authentication between views and the data layer."""

    @staticmethod
    def login(username: str, password: str) -> dict:
        username = (username or "").strip()
        password = (password or "").strip()

        if not username or not password:
            return {
                "success": False,
                "message": "Username and password are required.",
                "admin": None,
            }

        try:
            get_engine()
            db = get_session()
        except Exception:
            logger.exception("Database connection failed during login.")
            return {
                "success": False,
                "message": (
                    "Database connection failed. Please check MySQL and your .env settings."
                ),
                "admin": None,
            }

        try:
            admin = Admin.find_by_username(db, username)

            if admin is None:
                return {
                    "success": False,
                    "message": (
                        "Invalid username or password. "
                        "Run 'python setup_database.py' if no admin account exists."
                    ),
                    "admin": None,
                }

            if admin.password != password:
                return {
                    "success": False,
                    "message": "Invalid username or password.",
                    "admin": None,
                }

            logger.info("Login successful for user '%s'.", username)
            return {
                "success": True,
                "message": "Login successful",
                "admin": admin.to_dict(),
            }
        except OperationalError:
            logger.exception("Operational error during login.")
            return {
                "success": False,
                "message": (
                    "Database connection failed. Please check MySQL and your .env settings."
                ),
                "admin": None,
            }
        except SQLAlchemyError:
            logger.exception("SQLAlchemy error during login.")
            return {
                "success": False,
                "message": "Database error during login. Please try again later.",
                "admin": None,
            }
        finally:
            db.close()
