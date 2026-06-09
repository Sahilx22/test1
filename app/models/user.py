from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))

    assigned_tasks: Mapped[list["Task"]] = relationship(  # type: ignore[name-defined]
        "Task", foreign_keys="[Task.assigned_to_id]", back_populates="assigned_to"
    )
    created_tasks: Mapped[list["Task"]] = relationship(  # type: ignore[name-defined]
        "Task", foreign_keys="[Task.created_by_id]", back_populates="created_by"
    )
