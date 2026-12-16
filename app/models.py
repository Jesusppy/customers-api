from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class CustomerStatus(StrEnum):
    ACTIVE = "ACTIVE"
    PENDING = "PENDING"
    BLOCKED = "BLOCKED"


class Customer(Base):
    __tablename__ = "customers"
    __table_args__ = (CheckConstraint("length(trim(name)) > 0", name="nonempty_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text(collation="NOCASE"), unique=True)
    status: Mapped[CustomerStatus] = mapped_column(
        Enum(CustomerStatus, create_constraint=True),
        server_default=CustomerStatus.PENDING.value,
    )
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC))
