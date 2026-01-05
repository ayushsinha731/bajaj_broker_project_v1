from fastapi import APIRouter, Depends
from typing import List
from ..models import PortfolioItem
from ..db import db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/api/v1/portfolio",
    tags=["portfolio"]
)

@router.get("/", response_model=List[PortfolioItem])
async def get_portfolio(current_user: str = Depends(get_current_user)):
    return await db.get_portfolio(current_user)
