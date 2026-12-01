from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionRead, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["transactions"])
Database = Annotated[Session, Depends(get_db)]


def get_local_user(db: Database) -> User:
    if settings.app_env != "development":
        raise HTTPException(status_code=503, detail="Transactions require authentication.")
    user = db.scalar(select(User).where(User.email == "transactions-dev@finme.invalid"))
    if user is None:
        user = User(email="transactions-dev@finme.invalid", password_hash="!login-disabled")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


LocalUser = Annotated[User, Depends(get_local_user)]


def find_transaction(transaction_id: int, db: Session, user: User) -> Transaction:
    transaction = db.scalar(
        select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id)
    )
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return transaction


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: Database, user: LocalUser):
    transaction = Transaction(**payload.model_dump(), user_id=user.id)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.get("", response_model=list[TransactionRead])
def list_transactions(
    db: Database,
    user: LocalUser,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    statement = (
        select(Transaction)
        .where(Transaction.user_id == user.id)
        .order_by(Transaction.occurred_at.desc(), Transaction.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return db.scalars(statement).all()


@router.get("/{transaction_id}", response_model=TransactionRead)
def read_transaction(transaction_id: int, db: Database, user: LocalUser):
    return find_transaction(transaction_id, db, user)


@router.put("/{transaction_id}", response_model=TransactionRead)
def replace_transaction(
    transaction_id: int, payload: TransactionCreate, db: Database, user: LocalUser
):
    transaction = find_transaction(transaction_id, db, user)
    for field, value in payload.model_dump().items():
        setattr(transaction, field, value)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, db: Database, user: LocalUser):
    transaction = find_transaction(transaction_id, db, user)
    db.delete(transaction)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    transaction_id: int, payload: TransactionUpdate, db: Database, user: LocalUser
):
    transaction = find_transaction(transaction_id, db, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(transaction, field, value)
    db.commit()
    db.refresh(transaction)
    return transaction
