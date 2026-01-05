from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from enum import Enum
from datetime import datetime

# --- Enums ---
class OrderType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderStyle(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"

class OrderStatus(str, Enum):
    NEW = "NEW"
    PLACED = "PLACED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED" # Bonus for validation failures

class InstrumentType(str, Enum):
    EQUITY = "EQUITY"
    FUTURE = "FUTURE"
    OPTION = "OPTION"

# --- Models ---

class Instrument(BaseModel):
    symbol: str
    exchange: str
    instrumentType: InstrumentType
    lastTradedPrice: float

class OrderCreate(BaseModel):
    symbol: str
    quantity: int = Field(..., gt=0, description="Quantity must be greater than 0")
    price: Optional[float] = Field(None, description="Mandatory for LIMIT orders")
    orderType: OrderType
    orderStyle: OrderStyle

    @field_validator('price')
    def validate_price(cls, v, values):
        if values.data.get('orderStyle') == OrderStyle.LIMIT and (v is None or v <= 0):
            raise ValueError('Price is mandatory and must be > 0 for LIMIT orders')
        return v

class Order(BaseModel):
    orderId: str
    symbol: str
    quantity: int
    price: Optional[float]
    orderType: OrderType
    orderStyle: OrderStyle
    status: OrderStatus
    timestamp: datetime

class Trade(BaseModel):
    tradeId: str
    orderId: str
    symbol: str
    quantity: int
    price: float
    timestamp: datetime
    buyer: str # User ID or "MARKET"
    seller: str

class PortfolioItem(BaseModel):
    symbol: str
    quantity: int
    averagePrice: float
    currentValue: float

# --- Auth Models ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
