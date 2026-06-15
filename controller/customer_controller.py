import re

from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from model.customer_model import Customer
from model.database import get_engine, get_session
from model.logger import get_logger

logger = get_logger("customer_controller")

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class CustomerController:
    """Handles customer CRUD operations."""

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
                "message": "Customer code already exists. Please use a unique customer code.",
            }
        return {
            "success": False,
            "message": "A database error occurred. Please try again later.",
        }

    @staticmethod
    def _validate_customer_data(data: dict, customer_id: int | None = None) -> dict | None:
        customer_code = (data.get("customer_code") or "").strip()
        full_name = (data.get("full_name") or "").strip()
        email = (data.get("email") or "").strip()
        phone = (data.get("phone") or "").strip() or None
        address = (data.get("address") or "").strip() or None

        if not customer_code:
            return {"success": False, "message": "Customer code is required."}
        if not full_name:
            return {"success": False, "message": "Full name is required."}
        if email and not EMAIL_PATTERN.match(email):
            return {"success": False, "message": "Please enter a valid email address."}

        db = None
        try:
            get_engine()
            db = get_session()
            query = db.query(Customer).filter(Customer.customer_code == customer_code)
            if customer_id is not None:
                query = query.filter(Customer.id != customer_id)
            if query.first():
                return {
                    "success": False,
                    "message": "Customer code already exists. Please use a unique code.",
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
    def get_all_customers() -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            customers = db.query(Customer).order_by(Customer.id.desc()).all()
            data = [customer.to_dict() for customer in customers]
            logger.info("Loaded %s customers.", len(data))
            return {"success": True, "message": "Customers loaded.", "data": data}
        except (OperationalError, SQLAlchemyError) as exc:
            logger.exception("Failed to load customers.")
            return CustomerController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def search_customers(keyword: str) -> dict:
        keyword = (keyword or "").strip().lower()
        result = CustomerController.get_all_customers()
        if not result["success"]:
            return result

        if not keyword:
            return result

        filtered = [
            customer
            for customer in result["data"]
            if keyword in (customer.get("customer_code") or "").lower()
            or keyword in (customer.get("full_name") or "").lower()
            or keyword in (customer.get("email") or "").lower()
            or keyword in (customer.get("phone") or "").lower()
            or keyword in (customer.get("address") or "").lower()
        ]
        return {"success": True, "message": "Search completed.", "data": filtered}

    @staticmethod
    def add_customer(customer_data: dict) -> dict:
        validation_error = CustomerController._validate_customer_data(customer_data)
        if validation_error:
            return validation_error

        db = None
        try:
            get_engine()
            db = get_session()
            customer = Customer(
                customer_code=customer_data["customer_code"].strip(),
                full_name=customer_data["full_name"].strip(),
                email=(customer_data.get("email") or "").strip() or None,
                phone=(customer_data.get("phone") or "").strip() or None,
                address=(customer_data.get("address") or "").strip() or None,
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
            return {
                "success": True,
                "message": "Customer added successfully",
                "data": customer.to_dict(),
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            return CustomerController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def update_customer(customer_id: int, customer_data: dict) -> dict:
        validation_error = CustomerController._validate_customer_data(customer_data, customer_id)
        if validation_error:
            return validation_error

        db = None
        try:
            get_engine()
            db = get_session()
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return {"success": False, "message": "Customer not found."}

            customer.customer_code = customer_data["customer_code"].strip()
            customer.full_name = customer_data["full_name"].strip()
            customer.email = (customer_data.get("email") or "").strip() or None
            customer.phone = (customer_data.get("phone") or "").strip() or None
            customer.address = (customer_data.get("address") or "").strip() or None
            db.commit()
            db.refresh(customer)
            return {
                "success": True,
                "message": "Customer updated successfully",
                "data": customer.to_dict(),
            }
        except (IntegrityError, OperationalError, SQLAlchemyError) as exc:
            return CustomerController._db_error_response(exc)
        finally:
            if db:
                db.close()

    @staticmethod
    def delete_customer(customer_id: int) -> dict:
        db = None
        try:
            get_engine()
            db = get_session()
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return {"success": False, "message": "Customer not found."}

            db.delete(customer)
            db.commit()
            return {"success": True, "message": "Customer deleted successfully"}
        except IntegrityError:
            return {
                "success": False,
                "message": "Cannot delete customer because they have existing purchases.",
            }
        except (OperationalError, SQLAlchemyError) as exc:
            return CustomerController._db_error_response(exc)
        finally:
            if db:
                db.close()
