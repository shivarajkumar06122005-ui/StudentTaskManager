from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint

from app.database.connection import Base

class Category(Base):
    __tablename__ = "categories"

    __table_args__ = (
        UniqueConstraint("name", "user_id", name="uq_category_name_user"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)

    name = Column(String(50), nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )