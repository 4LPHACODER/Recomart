from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String

from model.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_code = Column(String(50), unique=True, nullable=False, index=True)
    product_name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=True)
    brand = Column(String(100), nullable=True)
    unit_price = Column(Float, nullable=False, default=0.0)
    rating = Column(Float, nullable=True)
    stock_quantity = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "product_code": self.product_code,
            "product_name": self.product_name,
            "category": self.category,
            "brand": self.brand,
            "unit_price": self.unit_price,
            "rating": self.rating,
            "stock_quantity": self.stock_quantity,
            "created_at": self.created_at,
        }
