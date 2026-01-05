from fastapi import APIRouter, Depends
from typing import List
from ..models import Trade
from ..db import db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/api/v1/trades",
    tags=["trades"]
)

@router.get("/", response_model=List[Trade])
async def get_trades(current_user: str = Depends(get_current_user)):
    return await db.get_trades(current_user)
