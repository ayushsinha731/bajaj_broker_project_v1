from fastapi import APIRouter, Depends
from typing import List
from ..models import Instrument
from ..db import db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/api/v1/instruments",
    tags=["instruments"]
)

@router.get("/", response_model=List[Instrument])
async def get_instruments(current_user: str = Depends(get_current_user)):
    return await db.get_instruments()
