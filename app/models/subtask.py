from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, func
from app.database.connection import Base

class Subtask(Base):
    __tablename__ = "subtasks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(100), nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    task_id = Column(
        Integer,
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False
    )
    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )