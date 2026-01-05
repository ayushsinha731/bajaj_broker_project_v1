from fastapi import APIRouter, Depends, HTTPException
from ..models import Order, OrderCreate
from ..service import TradeService
from ..db import db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/api/v1/orders",
    tags=["orders"]
)

@router.post("/", response_model=Order, status_code=201)
async def place_order(order_data: OrderCreate, current_user: str = Depends(get_current_user)):
    # Check if instrument exists
    instrument = await db.get_instrument(order_data.symbol)
    if not instrument:
        raise HTTPException(status_code=404, detail=f"Instrument {order_data.symbol} not found")
        
    order = await TradeService.place_order(order_data, current_user)
    return order

@router.get("/{order_id}", response_model=Order)
async def get_order(order_id: str, current_user: str = Depends(get_current_user)):
    order = await db.get_order(order_id)
    if not order:
         raise HTTPException(status_code=404, detail="Order not found")
    return order
