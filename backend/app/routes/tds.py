from decimal import Decimal
from typing import Literal, Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tds_entry import TDSEntry
from app.models.user import User
from app.utils.auth import get_current_user
from app.utils.db import get_db

router = APIRouter(prefix="/tds")


class TDSEntryIn(BaseModel):
    deductor_name: str
    deductor_tan: str
    amount: float
    section: Literal["194J", "194C", "192"]
    quarter: Literal["Q1", "Q2", "Q3", "Q4"]
    financial_year: str = "FY2025-26"


def _amt(v) -> float:
    if v is None:
        return 0.0
    if isinstance(v, Decimal):
        return float(v)
    return float(v)


def _entry_out(e: TDSEntry) -> dict:
    return {
        "id": str(e.id),
        "deductor_name": e.deductor_name,
        "deductor_tan": e.tan,
        "amount": float(_amt(e.tds_amount_inr)),
        "section": e.section,
        "quarter": e.quarter,
        "financial_year": e.financial_year,
        "created_at": e.created_at.isoformat() if e.created_at else None,
    }


# POST /api/tds/entry — create a TDS entry
@router.post("/entry", status_code=status.HTTP_201_CREATED)
async def create_tds_entry(
    payload: TDSEntryIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    entry = TDSEntry(
        user_id=current_user.id,
        deductor_name=payload.deductor_name,
        tan=payload.deductor_tan,
        section=payload.section,
        quarter=payload.quarter,
        financial_year=payload.financial_year,
        credited_date=None,
        amount_credited_inr=0,
        tds_amount_inr=payload.amount,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return _entry_out(entry)


# GET /api/tds/summary — summary of all TDS entries for current user
@router.get("/summary")
async def tds_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(TDSEntry).where(TDSEntry.user_id == current_user.id))
    entries = result.scalars().all()

    total = sum(_amt(e.tds_amount_inr) for e in entries)

    by_section = {"194J": 0.0, "194C": 0.0, "192": 0.0}
    by_quarter = {"Q1": 0.0, "Q2": 0.0, "Q3": 0.0, "Q4": 0.0}
    by_deductor: dict[str, float] = {}

    for e in entries:
        amt = _amt(e.tds_amount_inr)
        if e.section in by_section:
            by_section[e.section] += amt
        if e.quarter in by_quarter:
            by_quarter[e.quarter] += amt
        key = (e.deductor_name or "Unknown").strip() or "Unknown"
        by_deductor[key] = by_deductor.get(key, 0.0) + amt

    return {
        "total_tds_deducted": float(total),
        "by_section": {k: float(v) for k, v in by_section.items()},
        "by_quarter": {k: float(v) for k, v in by_quarter.items()},
        "by_deductor": [{"deductor_name": k, "total_tds": float(v)} for k, v in by_deductor.items()],
        "entries": [_entry_out(e) for e in entries],
        "currency": "INR",
    }


# GET /api/tds — list all TDS entries for current user
@router.get("")
async def list_tds(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TDSEntry)
        .where(TDSEntry.user_id == current_user.id)
        .order_by(TDSEntry.created_at.desc())
    )
    entries = result.scalars().all()
    return {
        "ok": True,
        "items": [_entry_out(e) for e in entries],
        "count": len(entries),
        "currency": "INR",
    }


# DELETE /api/tds/{entry_id} — delete a TDS entry
@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tds_entry(
    entry_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TDSEntry).where(
            TDSEntry.id == entry_id,
            TDSEntry.user_id == current_user.id,
        )
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="TDS entry not found")
    await db.delete(entry)
    await db.commit()


# POST /api/tds/import — bulk import from Form 26AS / AIS CSV
@router.post("/import")
async def import_tds(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Bulk-import TDS entries from a Form 26AS CSV.
    Expected columns (case-insensitive, flexible order):
      deductor_name, tan (or deductor_tan), amount (or tds_amount),
      section (194J / 194C / 192), quarter (Q1-Q4), financial_year (optional)
    Returns count of rows imported and any row-level errors.
    """
    import io
    import pandas as pd

    contents = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(contents), dtype=str)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}")

    # Normalise column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    col = df.columns.tolist()

    def _find(candidates):
        for c in candidates:
            if c in col:
                return c
        return None

    col_name = _find(["deductor_name", "name", "deductor"])
    col_tan = _find(["tan", "deductor_tan", "tan_number"])
    col_amount = _find(["amount", "tds_amount", "tds_deducted", "tds"])
    col_section = _find(["section", "tds_section"])
    col_quarter = _find(["quarter", "q"])
    col_fy = _find(["financial_year", "fy", "year"])

    VALID_SECTIONS = {"194J", "194C", "192"}
    VALID_QUARTERS = {"Q1", "Q2", "Q3", "Q4"}

    imported = 0
    errors = []
    entries = []

    for i, row in df.iterrows():
        row_num = i + 2  # 1-indexed, header is row 1

        deductor_name = str(row[col_name]).strip() if col_name else "Unknown"
        tan = str(row[col_tan]).strip() if col_tan else None
        section = str(row[col_section]).strip().upper() if col_section else None
        quarter = str(row[col_quarter]).strip().upper() if col_quarter else None
        fy = str(row[col_fy]).strip() if col_fy else "FY2025-26"

        try:
            tds_amount = float(str(row[col_amount]).replace(",", "")) if col_amount else 0.0
        except (ValueError, TypeError):
            errors.append(f"Row {row_num}: invalid amount '{row.get(col_amount)}'")
            continue

        if section not in VALID_SECTIONS:
            errors.append(f"Row {row_num}: unknown section '{section}' — expected 194J/194C/192, defaulting to 194J")
            section = "194J"
        if quarter not in VALID_QUARTERS:
            errors.append(f"Row {row_num}: unknown quarter '{quarter}' — expected Q1-Q4, defaulting to Q1")
            quarter = "Q1"

        entries.append(TDSEntry(
            user_id=current_user.id,
            deductor_name=deductor_name,
            tan=tan,
            section=section,
            quarter=quarter,
            financial_year=fy,
            credited_date=None,
            amount_credited_inr=0,
            tds_amount_inr=tds_amount,
        ))
        imported += 1

    if entries:
        db.add_all(entries)
        await db.commit()

    return {
        "ok": True,
        "imported": imported,
        "errors": errors,
        "total_rows": len(df),
        "message": f"Imported {imported} TDS entries." + (f" {len(errors)} row(s) had issues." if errors else ""),
    }
