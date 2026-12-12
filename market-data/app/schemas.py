from datetime import date
from pydantic import BaseModel

class WatchlistIn(BaseModel):
    symbol: str

class WatchlistOut(WatchlistIn):
    id: int
    user_email: str

class PriceOut(BaseModel):
    symbol: str
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int

class QuoteOut(BaseModel):
    symbol: str
    date: date
    price: float

class StatsOut(BaseModel):
    symbol: str
    average_close: float
    days: int
