
from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    ForeignKey, DateTime, func
)
from app.database.connection import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)

    title = Column(String(100), nullable=False)

    description = Column(Text, nullable=True)

    completed = Column(Boolean, default=False)

    priority = Column(
        String(10),
        nullable=False,
        default="medium",
        server_default="medium"
   )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )
