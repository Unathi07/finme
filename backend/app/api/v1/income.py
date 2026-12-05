"""Income API endpoints.

Unauthenticated and local-only until authentication and ownership are implemented.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.income import Income
from app.repositories import income as repo
from app.schemas.income import IncomeCreate, IncomeRead, IncomeUpdate


def require_development() -> None:
    if settings.app_env != "development":
        raise HTTPException(status_code=503, detail="Income requires authentication.")


router = APIRouter(prefix="/income", tags=["income"], dependencies=[Depends(require_development)])

DbSession = Annotated[Session, Depends(get_db)]
IncomeId = Annotated[int, Path(ge=1, le=2_147_483_647)]


def _get_or_404(db: Session, income_id: int) -> Income:
    income = repo.get_income(db, income_id)
    if income is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Income not found",
        )
    return income


@router.get("", response_model=list[IncomeRead])
def list_income(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Income]:
    return repo.list_income(db, limit, offset)


@router.post("", response_model=IncomeRead, status_code=status.HTTP_201_CREATED)
def create_income(payload: IncomeCreate, db: DbSession) -> Income:
    return repo.create_income(db, payload)


@router.get("/{income_id}", response_model=IncomeRead)
def get_income(income_id: IncomeId, db: DbSession) -> Income:
    return _get_or_404(db, income_id)


@router.patch("/{income_id}", response_model=IncomeRead)
def update_income(
    income_id: IncomeId,
    payload: IncomeUpdate,
    db: DbSession,
) -> Income:
    return repo.update_income(db, _get_or_404(db, income_id), payload)


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_income(income_id: IncomeId, db: DbSession) -> None:
    repo.delete_income(db, _get_or_404(db, income_id))
