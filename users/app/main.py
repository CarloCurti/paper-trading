import time
import httpx
from typing import List
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import REPLY_DELAY, PORTFOLIO_SERVICE_URL, PORTFOLIO_TIMEOUT
from app.db import Base, engine, get_session
from app.models import User
from app.schemas import UserIn, UserOut

Base.metadata.create_all(engine)

app = FastAPI(title="users")


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(data: UserIn, session: Session = Depends(get_session)):
    user = session.get(User, data.email)
    if user:
        raise HTTPException(status_code=400, detail="Utente gia' esistente")

    user = User(**data.model_dump())
    session.add(user)
    session.commit()

    # Creazione automatica del portafoglio collegato al nuovo utente
    try:
        with httpx.Client(timeout=PORTFOLIO_TIMEOUT) as client:
            client.post(
                f"{PORTFOLIO_SERVICE_URL}/portfolio",
                json={"user_email": data.email},
            )
    except httpx.HTTPError:
        # L'utente resta valido anche se il portafoglio non viene creato subito
        pass

    time.sleep(REPLY_DELAY)
    return user


@app.get("/users", response_model=List[UserOut])
def list_users(session: Session = Depends(get_session)):
    return session.scalars(select(User)).all()


@app.get("/users/{email}", response_model=UserOut)
def get_user(email: str, session: Session = Depends(get_session)):
    user = session.get(User, email)
    if user is None:
        raise HTTPException(status_code=404, detail="Utente non trovato")
    return user


@app.delete("/users/{email}", status_code=204)
def delete_user(email: str, session: Session = Depends(get_session)):
    user = session.get(User, email)
    if user is None:
        raise HTTPException(status_code=404, detail="Utente non trovato")
    session.delete(user)
    session.commit()
