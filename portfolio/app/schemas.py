from typing import List
from pydantic import BaseModel

class CreatePortfolioIn(BaseModel):
    user_email: str

class PositionOut(BaseModel):
    symbol: str
    quantity: int

class PortfolioOut(BaseModel):
    user_email: str
    cash: float
    positions: List[PositionOut]
