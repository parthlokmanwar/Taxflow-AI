from datetime import date as date_type
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import Transaction
from app.models.user import User
from app.utils.auth import get_current_user
from app.utils.db import get_db

router = APIRouter(prefix="/transactions")


class TransactionIn(BaseModel):
    date: date_type
    narration: str
    amount: float          # positive = income, negative = expense
    direction: str         # "in" | "out"
    category: Optional[str] = None
    deductible: bool = False
    section: Optional[str] = None
    financial_year: str = "FY2025-26"
    merchant: Optional[str] = None


class TransactionUpdate(BaseModel):
    date: Optional[date_type] = None
    narration: Optional[str] = None
    amount: Optional[float] = None
    direction: Optional[str] = None
    category: Optional[str] = None
    deductible: Optional[bool] = None
    section: Optional[str] = None
    financial_year: Optional[str] = None
    merchant: Optional[str] = None


class BulkDeleteIn(BaseModel):
    ids: List[str]


def _txn_out(t: Transaction) -> dict:
    return {
        "id": str(t.id),
        "date": str(t.txn_date),
        "narration": t.description,
        "amount": float(t.amount_inr),
        "direction": t.direction,
        "category": t.category,
        "deductible": t.deductible,
        "section": t.section,
        "financial_year": t.financial_year,
        "merchant": t.merchant,
    }


# POST /api/transactions — create a single manual transaction
@router.post("", status_code=status.HTTP_201_CREATED)
async def create_transaction(
    payload: TransactionIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    direction = payload.direction
    if direction not in ("in", "out"):
        raise HTTPException(status_code=400, detail="direction must be 'in' or 'out'")

    txn = Transaction(
        user_id=current_user.id,
        txn_date=payload.date,
        description=payload.narration,
        amount_inr=payload.amount,
        direction=direction,
        category=payload.category or "Uncategorized",
        deductible=payload.deductible,
        section=payload.section,
        financial_year=payload.financial_year,
        merchant=payload.merchant,
    )
    db.add(txn)
    await db.commit()
    await db.refresh(txn)
    return _txn_out(txn)


# GET /api/transactions — list user's transactions with optional filters
@router.get("")
async def get_transactions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    financial_year: Optional[str] = Query(None),
    direction: Optional[str] = Query(None),
    limit: int = Query(200, le=500),
    offset: int = Query(0, ge=0),
):
    q = select(Transaction).where(Transaction.user_id == current_user.id)
    if financial_year:
        q = q.where(Transaction.financial_year == financial_year)
    if direction and direction in ("in", "out"):
        q = q.where(Transaction.direction == direction)
    q = q.order_by(Transaction.txn_date.desc()).limit(limit).offset(offset)

    result = await db.execute(q)
    transactions = result.scalars().all()
    return {
        "ok": True,
        "user_id": str(current_user.id),
        "items": [_txn_out(t) for t in transactions],
        "count": len(transactions),
        "currency": "INR",
    }


# PATCH /api/transactions/{txn_id} — partial update
@router.patch("/{txn_id}")
async def update_transaction(
    txn_id: str,
    payload: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == txn_id,
            Transaction.user_id == current_user.id,
        )
    )
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if payload.date is not None:
        txn.txn_date = payload.date
    if payload.narration is not None:
        txn.description = payload.narration
    if payload.amount is not None:
        txn.amount_inr = payload.amount
    if payload.direction is not None:
        if payload.direction not in ("in", "out"):
            raise HTTPException(status_code=400, detail="direction must be 'in' or 'out'")
        txn.direction = payload.direction
    if payload.category is not None:
        txn.category = payload.category
    if payload.deductible is not None:
        txn.deductible = payload.deductible
    if payload.section is not None:
        txn.section = payload.section
    if payload.financial_year is not None:
        txn.financial_year = payload.financial_year
    if payload.merchant is not None:
        txn.merchant = payload.merchant

    await db.commit()
    await db.refresh(txn)
    return _txn_out(txn)


# DELETE /api/transactions/{txn_id} — delete a single transaction
@router.delete("/{txn_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    txn_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == txn_id,
            Transaction.user_id == current_user.id,
        )
    )
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    await db.delete(txn)
    await db.commit()


# DELETE /api/transactions/bulk — bulk delete by list of IDs
@router.delete("/bulk", status_code=status.HTTP_200_OK)
async def bulk_delete_transactions(
    payload: BulkDeleteIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not payload.ids:
        return {"ok": True, "deleted": 0}
    import uuid as _uuid
    ids = []
    for raw_id in payload.ids:
        try:
            ids.append(_uuid.UUID(raw_id))
        except ValueError:
            pass
    if not ids:
        return {"ok": True, "deleted": 0}
    result = await db.execute(
        delete(Transaction).where(
            Transaction.id.in_(ids),
            Transaction.user_id == current_user.id,
        )
    )
    await db.commit()
    return {"ok": True, "deleted": result.rowcount}
