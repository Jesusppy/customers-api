import sqlite3
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import CustomerNotFoundError, DuplicateEmailError
from app.models import Customer, CustomerStatus
from app.schemas import CustomerCreate


def create_customer(db: Session, data: CustomerCreate) -> Customer:
    email = data.email.lower()
    if db.scalar(select(Customer.id).where(Customer.email == email)) is not None:
        raise DuplicateEmailError()

    customer = Customer(name=data.name.strip(), email=email)
    db.add(customer)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # El email es la única columna con restricción UNIQUE en customers.
        if (
            isinstance(exc.orig, sqlite3.IntegrityError)
            and exc.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
        ):
            raise DuplicateEmailError() from exc
        raise
    return customer


def list_customers(db: Session, status: CustomerStatus | None) -> Sequence[Customer]:
    query = select(Customer).order_by(Customer.created_at.desc(), Customer.id.desc())
    if status is not None:
        query = query.where(Customer.status == status)
    return db.scalars(query).all()


def get_customer(db: Session, customer_id: int) -> Customer:
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise CustomerNotFoundError(customer_id)
    return customer


def update_status(db: Session, customer_id: int, status: CustomerStatus) -> Customer:
    customer = get_customer(db, customer_id)
    customer.status = status
    db.commit()
    return customer
