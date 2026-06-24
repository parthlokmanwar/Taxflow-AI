import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import Transaction
from app.models.receipt import Receipt
from app.models.match import Match
from app.models.user import User
from app.utils.auth import get_current_user
from app.utils.db import get_db

router = APIRouter(prefix="/matches")

MATCH_WINDOW_DAYS = 3  # receipts within +/- 3 days of a transaction


class ConfirmMatchIn(BaseModel):
    transaction_id: str
    receipt_id: str


def _f(v) -> float:
    if v is None:
        return 0.0
    return float(v) if isinstance(v, Decimal) else float(v)


def _amounts_close(a: float, b: float, tolerance: float = 0.02) -> bool:
    """Returns True if amounts are within 2% of each other."""
    if a == 0 and b == 0:
        return True
    larger = max(abs(a), abs(b))
    return abs(a - b) / larger <= tolerance


@router.get("/auto")
async def auto_match(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Automatically matches receipts to transactions by:
    1. Amount proximity (within 2%)
    2. Date proximity (within ±3 days)
    Returns matched pairs and unmatched receipts.
    """
    # Load all transactions and receipts for the user
    txn_result = await db.execute(
        select(Transaction).where(Transaction.user_id == current_user.id)
    )
    txns = txn_result.scalars().all()

    rec_result = await db.execute(
        select(Receipt).where(Receipt.user_id == current_user.id)
    )
    receipts = rec_result.scalars().all()

    matched_pairs = []
    unmatched_receipts = []
    used_txn_ids = set()

    for receipt in receipts:
        receipt_date = receipt.date
        receipt_amount = _f(receipt.amount)
        if not receipt_date or receipt_amount == 0:
            unmatched_receipts.append(_receipt_mini(receipt))
            continue

        best_match = None
        best_score = float("inf")

        for txn in txns:
            if str(txn.id) in used_txn_ids:
                continue
            if txn.direction != "out":  # receipts are expenses (out)
                continue
            txn_amount = abs(_f(txn.amount_inr))
            if not _amounts_close(receipt_amount, txn_amount):
                continue
            date_diff = abs((txn.txn_date - receipt_date).days)
            if date_diff > MATCH_WINDOW_DAYS:
                continue
            score = date_diff + abs(receipt_amount - txn_amount)
            if score < best_score:
                best_score = score
                best_match = txn

        if best_match:
            used_txn_ids.add(str(best_match.id))
            matched_pairs.append({
                "receipt": _receipt_mini(receipt),
                "transaction": _txn_mini(best_match),
                "match_confidence": "high" if best_score < 1 else "medium",
                "amount_diff": round(abs(_f(receipt.amount) - abs(_f(best_match.amount_inr))), 2),
                "date_diff_days": abs((best_match.txn_date - receipt_date).days),
            })
        else:
            unmatched_receipts.append(_receipt_mini(receipt))

    return {
        "total_receipts": len(receipts),
        "matched": len(matched_pairs),
        "unmatched": len(unmatched_receipts),
        "matched_pairs": matched_pairs,
        "unmatched_receipts": unmatched_receipts,
        "tip": f"{len(unmatched_receipts)} receipt(s) could not be matched — check dates and amounts."
               if unmatched_receipts else "All receipts matched! ✅",
    }


@router.post("/confirm")
async def confirm_match(
    payload: ConfirmMatchIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Persist a confirmed receipt↔transaction match to the matches table."""
    # Verify ownership of both records
    txn = await db.scalar(
        select(Transaction).where(
            Transaction.id == payload.transaction_id,
            Transaction.user_id == current_user.id,
        )
    )
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found or not owned by user")

    receipt = await db.scalar(
        select(Receipt).where(
            Receipt.id == payload.receipt_id,
            Receipt.user_id == current_user.id,
        )
    )
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found or not owned by user")

    # Check if match already exists
    existing = await db.scalar(
        select(Match).where(
            Match.transaction_id == uuid.UUID(payload.transaction_id),
            Match.receipt_id == uuid.UUID(payload.receipt_id),
            Match.user_id == current_user.id,
        )
    )
    if existing:
        existing.status = "confirmed"
        await db.commit()
        return {"ok": True, "match_id": str(existing.id), "status": "confirmed", "updated": True}

    # Compute score
    date_diff = abs((txn.txn_date - receipt.date).days) if receipt.date else 0
    amount_diff = abs(_f(txn.amount_inr) - _f(receipt.amount))
    score = max(0.0, 1.0 - (date_diff * 0.1 + amount_diff * 0.001))

    match = Match(
        user_id=current_user.id,
        transaction_id=uuid.UUID(payload.transaction_id),
        receipt_id=uuid.UUID(payload.receipt_id),
        match_score=round(score, 4),
        status="confirmed",
    )
    db.add(match)
    await db.commit()
    await db.refresh(match)
    return {"ok": True, "match_id": str(match.id), "status": "confirmed", "score": float(match.match_score)}


def _receipt_mini(r: Receipt) -> dict:
    return {
        "id": str(r.id),
        "merchant": r.merchant,
        "amount": _f(r.amount),
        "date": str(r.date) if r.date else None,
        "category": r.category,
    }


def _txn_mini(t: Transaction) -> dict:
    return {
        "id": str(t.id),
        "date": str(t.txn_date),
        "narration": t.description,
        "amount": abs(_f(t.amount_inr)),
        "category": t.category,
    }
