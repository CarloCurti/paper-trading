import asyncio
import logging
import yfinance as yf
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Watchlist, Price
from app.config import FETCH_INTERVAL_SECONDS

logger = logging.getLogger(__name__)

async def collect_prices():
    logger.info("Attività di raccolta dei prezzi avviata")
    while True:
        try:
            logger.info(f"Avvio della raccolta dei prezzi, intervallo di {FETCH_INTERVAL_SECONDS} secondi")
            with SessionLocal() as session:
                symbols = session.scalars(select(Watchlist.symbol).distinct()).all()
                logger.info(f"Simboli trovati nelle liste dei titoli monitorati: {symbols}")
                
                for symbol in symbols:
                    logger.info(f"Recupero dei dati per {symbol}")
                    ticker = yf.Ticker(symbol)
                    history = ticker.history(period="30d")
                    logger.info(f"Recuperate {len(history)} righe di dati per {symbol}")
                    
                    for index, row in history.iterrows():
                        d = index.date()
                        existing = session.scalar(
                            select(Price).where(Price.symbol == symbol, Price.date == d)
                        )
                        if not existing:
                            price = Price(
                                symbol=symbol,
                                date=d,
                                open=row['Open'],
                                high=row['High'],
                                low=row['Low'],
                                close=row['Close'],
                                volume=int(row['Volume'])
                            )
                            session.add(price)
                    session.commit()
                    logger.info(f"Prezzi di {symbol} salvati nel database")
        except Exception as e:
            logger.error(f"Errore durante la raccolta dei prezzi: {e}")
            import traceback
            traceback.print_exc()
        
        logger.info(f"Attesa di {FETCH_INTERVAL_SECONDS} secondi")
        await asyncio.sleep(FETCH_INTERVAL_SECONDS)
