from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from model.database import Base


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "created_at": self.created_at,
        }

    @staticmethod
    def find_by_username(db, username: str) -> "Admin | None":
        return db.query(Admin).filter(Admin.username == username).first()
