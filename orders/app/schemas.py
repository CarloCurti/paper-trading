from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class OrderSide(str):
    BUY = "BUY"
    SELL = "SELL"

class OrderIn(BaseModel):
    user_email: str
    symbol: str
    side: str  # BUY or SELL
    quantity: int = Field(gt=0)

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    user_email: str
    symbol: str
    side: str
    quantity: int
    price: float
    order_date: datetime
    status: str
    error_message: Optional[str] = None
