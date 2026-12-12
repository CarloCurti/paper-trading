import asyncio
import threading
from typing import List
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Base, engine, get_session
from app.models import Portfolio, Position
from app.schemas import PortfolioOut, PositionOut, CreatePortfolioIn
from app.config import GRPC_PORT, INITIAL_CASH
from app.server import serve

Base.metadata.create_all(engine)

app = FastAPI(title="portfolio")

@app.on_event("startup")
async def startup_event():
    grpc_thread = threading.Thread(target=serve, daemon=True)
    grpc_thread.start()

@app.post("/portfolio", response_model=PortfolioOut, status_code=201, include_in_schema=False)
def create_portfolio(data: CreatePortfolioIn, session: Session = Depends(get_session)):
    portfolio = session.get(Portfolio, data.user_email)
    if portfolio is not None:
        positions = session.scalars(select(Position).where(Position.user_email == data.user_email)).all()
        return PortfolioOut(
            user_email=portfolio.user_email,
            cash=portfolio.cash,
            positions=[PositionOut(symbol=p.symbol, quantity=p.quantity) for p in positions]
        )
    
    portfolio = Portfolio(user_email=data.user_email, cash=INITIAL_CASH)
    session.add(portfolio)
    session.commit()
    return PortfolioOut(
        user_email=portfolio.user_email,
        cash=portfolio.cash,
        positions=[]
    )

@app.get("/portfolio/{email}", response_model=PortfolioOut)
def get_portfolio(email: str, session: Session = Depends(get_session)):
    portfolio = session.get(Portfolio, email)
    if portfolio is None:
        raise HTTPException(status_code=404, detail="Portafoglio non trovato")
    
    positions = session.scalars(select(Position).where(Position.user_email == email)).all()
    return PortfolioOut(
        user_email=portfolio.user_email,
        cash=portfolio.cash,
        positions=[PositionOut(symbol=p.symbol, quantity=p.quantity) for p in positions]
    )

@app.get("/portfolio", response_model=List[PortfolioOut])
def list_all_portfolios(session: Session = Depends(get_session)):
    """Lista di tutti i portafogli degli utenti"""
    portfolios = session.scalars(select(Portfolio)).all()
    result = []
    for portfolio in portfolios:
        positions = session.scalars(select(Position).where(Position.user_email == portfolio.user_email)).all()
        result.append(PortfolioOut(
            user_email=portfolio.user_email,
            cash=portfolio.cash,
            positions=[PositionOut(symbol=p.symbol, quantity=p.quantity) for p in positions]
        ))
    return result
