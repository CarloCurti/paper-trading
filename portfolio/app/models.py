from sqlalchemy import String, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class Portfolio(Base):
    __tablename__ = "portfolios"
    user_email: Mapped[str] = mapped_column(String, primary_key=True)
    cash: Mapped[float] = mapped_column(Float, default=10000.0)

class Position(Base):
    __tablename__ = "positions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_email: Mapped[str] = mapped_column(String, index=True)
    symbol: Mapped[str] = mapped_column(String, index=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)

class ProcessedOrder(Base):
    __tablename__ = "processed_orders"
    order_id: Mapped[str] = mapped_column(String, primary_key=True)
    user_email: Mapped[str] = mapped_column(String)
