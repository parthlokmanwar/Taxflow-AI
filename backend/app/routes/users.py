from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.utils.auth import get_current_user
from app.utils.db import get_db

router = APIRouter(prefix="/users")


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    user_type: Optional[Literal["freelancer", "director", "salaried"]] = None


def _itr_form_for(user_type: str) -> str:
    if user_type == "director":
        return "ITR-3"
    if user_type == "freelancer":
        return "ITR-3 or ITR-4"
    return "ITR-1"


def _user_out(u: User) -> dict:
    return {
        "id": str(u.id),
        "name": u.full_name,
        "email": u.email,
        "phone": u.phone,
        "user_type": u.user_type,
        "itr_form": u.itr_form,
        "is_active": u.is_active,
        "created_at": u.created_at.isoformat() if u.created_at else None,
    }


@router.get("/me")
async def get_me(
    current_user: User = Depends(get_current_user),
):
    return _user_out(current_user)


@router.put("/me")
async def update_me(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if payload.name is not None:
        current_user.full_name = payload.name
    if payload.phone is not None:
        current_user.phone = payload.phone
    if payload.user_type is not None:
        current_user.user_type = payload.user_type
        current_user.itr_form = _itr_form_for(payload.user_type)

    await db.commit()
    await db.refresh(current_user)
    return _user_out(current_user)
