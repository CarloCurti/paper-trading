import uuid
import time
from datetime import datetime
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.orm import Session
import httpx

from app.db import Base, engine, get_session
from app.models import Order, OrderSide, OrderStatus
from app.schemas import OrderIn, OrderOut
from app.config import MARKET_DATA_URL, MARKET_DATA_TIMEOUT, MARKET_DATA_ATTEMPTS, PAUSE, USERS_SERVICE_URL, USER_LOOKUP_TIMEOUT, PORTFOLIO_SERVICE_URL
from app.grpc_client import apply_order_via_grpc

Base.metadata.create_all(engine)

app = FastAPI(title="orders")

def ensure_portfolio_exists(email: str) -> None:
    """Verifica che il portafoglio dell'utente esista nel servizio portfolio prima di accettare un ordine."""
    try:
        with httpx.Client(timeout=USER_LOOKUP_TIMEOUT) as client:
            response = client.get(f"{PORTFOLIO_SERVICE_URL}/portfolio/{email}")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Portafoglio non trovato")
            response.raise_for_status()
    except HTTPException:
        raise
    except httpx.HTTPError as e:
        raise HTTPException(status_code=503, detail=f"Servizio portfolio non disponibile {e}")


def ensure_user_exists(email: str) -> None:
    """Verifica che l'utente esista nel servizio users prima di accettare un ordine."""
    try:
        with httpx.Client(timeout=USER_LOOKUP_TIMEOUT) as client:
            response = client.get(f"{USERS_SERVICE_URL}/users/{email}")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Utente non trovato")
            response.raise_for_status()
    except HTTPException:
        raise
    except httpx.HTTPError as e:
        raise HTTPException(status_code=503, detail=f"Servizio users non disponibile {e}")

def get_latest_price(symbol: str) -> tuple[float, str]:
    """Recupera l'ultimo prezzo dal servizio market-data. Restituisce (prezzo, data)."""
    for attempt in range(1, MARKET_DATA_ATTEMPTS + 1):
        try:
            with httpx.Client(timeout=MARKET_DATA_TIMEOUT) as client:
                response = client.get(f"{MARKET_DATA_URL}/prices/{symbol}/latest")
                if response.status_code == 404:
                    raise HTTPException(status_code=404, detail=f"Nessun dato sui prezzi disponibile per il simbolo {symbol}")
                response.raise_for_status()
                data = response.json()
                return data["price"], data["date"]
        except httpx.TransportError as e:
            if attempt == MARKET_DATA_ATTEMPTS:
                raise HTTPException(status_code=503, detail=f"Servizio market-data non disponibile: {e}")
            time.sleep(PAUSE * attempt)
    raise HTTPException(status_code=503, detail="Servizio market-data non disponibile:")

@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(data: OrderIn, session: Session = Depends(get_session)):
    ensure_portfolio_exists(data.user_email)
    ensure_user_exists(data.user_email)
    order_id = str(uuid.uuid4())
    
    existing = session.scalar(select(Order).where(
        Order.user_email == data.user_email,
        Order.symbol == data.symbol,
        Order.side == data.side,
        Order.quantity == data.quantity,
        Order.status == OrderStatus.EXECUTED
    ))
    if existing:
        return OrderOut.model_validate(existing)
    
    try:
        price, price_date = get_latest_price(data.symbol)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Impossibile recuperare il prezzo: {e}")
    
    success, message, new_cash, new_quantity = apply_order_via_grpc(
        order_id=order_id,
        email=data.user_email,
        symbol=data.symbol,
        side=data.side,
        quantity=data.quantity,
        price=price,
        order_date=price_date
    )
    
    status = OrderStatus.EXECUTED if success else OrderStatus.REJECTED
    
    order = Order(
        id=order_id,
        user_email=data.user_email,
        symbol=data.symbol,
        side=data.side,
        quantity=data.quantity,
        price=price,
        order_date=datetime.fromisoformat(price_date),
        status=status,
        error_message=None if success else message
    )
    session.add(order)
    session.commit()
    
    return OrderOut.model_validate(order)

@app.get("/orders/all", response_model=List[OrderOut])
def list_all_orders(session: Session = Depends(get_session)):
    """Elenca tutti gli ordini di tutti gli utenti."""
    return [OrderOut.model_validate(o) for o in session.scalars(select(Order)).all()]

@app.get("/orders", response_model=List[OrderOut])
def get_user_orders(user_email: str = Header(...), session: Session = Depends(get_session)):
    return [OrderOut.model_validate(o) for o in 
            session.scalars(select(Order).where(Order.user_email == user_email)).all()]

@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: str, session: Session = Depends(get_session)):
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Ordine non trovato")
    return OrderOut.model_validate(order)
