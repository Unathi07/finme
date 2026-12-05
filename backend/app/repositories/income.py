from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.income import Income
from app.schemas.income import IncomeCreate, IncomeUpdate


def list_income(db: Session, limit: int, offset: int) -> list[Income]:
    stmt = (
        select(Income)
        .order_by(Income.received_on.desc(), Income.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt))


def get_income(db: Session, income_id: int) -> Income | None:
    return db.get(Income, income_id)


def create_income(db: Session, payload: IncomeCreate) -> Income:
    income = Income(**payload.model_dump())
    db.add(income)
    db.commit()
    db.refresh(income)
    return income


def update_income(db: Session, income: Income, payload: IncomeUpdate) -> Income:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(income, field, value)
    db.commit()
    db.refresh(income)
    return income


def delete_income(db: Session, income: Income) -> None:
    db.delete(income)
    db.commit()
