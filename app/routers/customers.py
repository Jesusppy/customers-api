from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, CustomerStatus
from app.schemas import CustomerCreate, CustomerResponse, CustomerStatusUpdate
from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, db: DatabaseSession) -> Customer:
    return customer_service.create_customer(db, data)


@router.get("", response_model=list[CustomerResponse])
def list_customers(
    db: DatabaseSession, status: CustomerStatus | None = None
) -> Sequence[Customer]:
    return customer_service.list_customers(db, status)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: DatabaseSession) -> Customer:
    return customer_service.get_customer(db, customer_id)


@router.patch("/{customer_id}/status", response_model=CustomerResponse)
def update_status(
    customer_id: int, data: CustomerStatusUpdate, db: DatabaseSession
) -> Customer:
    return customer_service.update_status(db, customer_id, data.status)
