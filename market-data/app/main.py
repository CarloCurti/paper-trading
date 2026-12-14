import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from typing import List
from fastapi import Depends, FastAPI, HTTPException, Header
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.db import Base, engine, get_session
from app.models import Watchlist, Price
from app.schemas import WatchlistIn, WatchlistOut, QuoteOut, PriceOut
from app.collector import collect_prices
from app.config import USERS_SERVICE_URL, USER_LOOKUP_TIMEOUT
import httpx

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

Base.metadata.create_all(engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(collect_prices())
    app.state.collector_task = task
    logger.info("Servizio di raccolta automatica dei prezzi avviato")
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    logger.info("Servizio di raccolta automatica dei prezzi arrestato")

app = FastAPI(title="market-data", lifespan=lifespan)

def ensure_user_exists(email: str) -> None:
    """Verifica che l'utente esista nel servizio users prima di accettare i dati."""
    try:
        with httpx.Client(timeout=USER_LOOKUP_TIMEOUT) as client:
            response = client.get(f"{USERS_SERVICE_URL}/users/{email}")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Utente non trovato")
            response.raise_for_status()
    except HTTPException:
        raise
    except httpx.HTTPError as e:
        raise HTTPException(status_code=503, detail=f"Servizio users non disponibile: {e}")

@app.post("/watchlist", response_model=WatchlistOut, status_code=201)
def add_to_watchlist(data: WatchlistIn, user_email: str = Header(...), session: Session = Depends(get_session)):
    ensure_user_exists(user_email)
    existing = session.scalar(select(Watchlist).where(Watchlist.user_email == user_email, Watchlist.symbol == data.symbol))
    if existing:
        return existing
    
    item = Watchlist(user_email=user_email, symbol=data.symbol)
    session.add(item)
    session.commit()
    return item

@app.get("/watchlist", response_model=List[WatchlistOut])
def get_watchlist(user_email: str = Header(...), session: Session = Depends(get_session)):
    return session.scalars(select(Watchlist).where(Watchlist.user_email == user_email)).all()

@app.get("/prices/{symbol}/latest", response_model=QuoteOut)
def get_latest_price(symbol: str, session: Session = Depends(get_session)):
    price = session.scalar(select(Price).where(Price.symbol == symbol).order_by(Price.date.desc()).limit(1))
    if price is None:
        raise HTTPException(status_code=404, detail="Nessun dato sui prezzi disponibile per il simbolo")
    return QuoteOut(symbol=price.symbol, date=price.date, price=price.close)

@app.get("/prices/{symbol}/ohlcv", response_model=List[PriceOut])
def get_ohlcv(symbol: str, user_email: str = Header(...), session: Session = Depends(get_session)):
    """Restituisce lo storico OHLCV (open, high, low, close, volume) degli ultimi 30 giorni del simbolo.
    Il simbolo deve essere presente nella watchlist dell'utente indicato nell'header user_email."""
    ensure_user_exists(user_email)
    in_watchlist = session.scalar(
        select(Watchlist).where(Watchlist.user_email == user_email, Watchlist.symbol == symbol)
    )
    if in_watchlist is None:
        raise HTTPException(status_code=404, detail="Simbolo non presente nella watchlist dell'utente")

    history = session.scalars(
        select(Price)
        .where(Price.symbol == symbol)
        .order_by(Price.date.desc())
        .limit(30)
    ).all()

    if not history:
        raise HTTPException(status_code=404, detail="Nessun dato OHLCV disponibile per il simbolo")

    return [
        PriceOut(
            symbol=price.symbol,
            date=price.date,
            open=price.open,
            high=price.high,
            low=price.low,
            close=price.close,
            volume=price.volume
        ) for price in history
    ]

@app.get("/watchlist/all", response_model=List[WatchlistOut])
def list_all_watchlist(session: Session = Depends(get_session)):
    """\tElenca tutte le voci delle liste dei titoli monitorati di tutti gli utenti."""
    return session.scalars(select(Watchlist)).all()

@app.get("/prices/latest", response_model=List[QuoteOut])
def list_latest_prices(session: Session = Depends(get_session)):
    """\tElenca l'ultimo prezzo disponibile per ogni simbolo."""
    subq = select(Price.symbol, func.max(Price.date).label('max_date')).group_by(Price.symbol).subquery()
    prices = session.execute(
        select(Price.symbol, Price.date, Price.close)
        .join(subq, (Price.symbol == subq.c.symbol) & (Price.date == subq.c.max_date))
    ).all()
    return [QuoteOut(symbol=p.symbol, date=p.date, price=p.close) for p in prices]

@app.get("/symbols", response_model=List[str])
def list_symbols(session: Session = Depends(get_session)):
    """Elenca tutti i simboli per i quali sono disponibili dati sui prezzi."""
    return session.scalars(select(Price.symbol).distinct()).all()
