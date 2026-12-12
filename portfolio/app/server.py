import grpc
from concurrent import futures
import time
from sqlalchemy import select
from sqlalchemy.orm import Session

import portfolio_pb2
import portfolio_pb2_grpc

from app.db import Base, engine, get_session, SessionLocal
from app.models import Portfolio, Position, ProcessedOrder
from app.config import GRPC_PORT, INITIAL_CASH

class PortfolioServicer(portfolio_pb2_grpc.PortfolioServiceServicer):
    def ApplyOrder(self, request, context):
        with SessionLocal() as session:
            portfolio = session.get(Portfolio, request.email, with_for_update=True)
            if portfolio is None:
                return portfolio_pb2.ApplyOrderResponse(
                    success=False,
                    message="Portafoglio non trovato",
                    new_cash=0.0,
                    new_quantity=0
                )

            existing = session.get(ProcessedOrder, request.order_id)
            if existing:
                position = session.scalar(select(Position).where(
                    Position.user_email == request.email, Position.symbol == request.symbol))
                return portfolio_pb2.ApplyOrderResponse(
                    success=True,
                    message="Ordine gia' eseguito",
                    new_cash=portfolio.cash,
                    new_quantity=position.quantity if position else 0
                )

            position = session.scalar(select(Position).where(
                Position.user_email == request.email, Position.symbol == request.symbol).with_for_update())
            if position is None:
                position = Position(user_email=request.email, symbol=request.symbol, quantity=0)
                session.add(position)
            
            if request.side == "BUY":
                cost = request.quantity * request.price
                if portfolio.cash < cost:
                    return portfolio_pb2.ApplyOrderResponse(
                        success=False,
                        message="Soldi insufficienti",
                        new_cash=portfolio.cash,
                        new_quantity=position.quantity
                    )
                portfolio.cash -= cost
                position.quantity += request.quantity
            elif request.side == "SELL":
                if position.quantity < request.quantity:
                    return portfolio_pb2.ApplyOrderResponse(
                        success=False,
                        message="Simboli insufficienti",
                        new_cash=portfolio.cash,
                        new_quantity=position.quantity
                    )
                portfolio.cash += request.quantity * request.price
                position.quantity -= request.quantity
            else:
                return portfolio_pb2.ApplyOrderResponse(
                    success=False,
                    message="Operazione non valida",
                    new_cash=portfolio.cash,
                    new_quantity=position.quantity
                )
            
            processed = ProcessedOrder(order_id=request.order_id, user_email=request.email)
            session.add(processed)
            
            session.commit()
            
            return portfolio_pb2.ApplyOrderResponse(
                success=True,
                message="Ordine confermato con successo",
                new_cash=portfolio.cash,
                new_quantity=position.quantity
            )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    portfolio_pb2_grpc.add_PortfolioServiceServicer_to_server(PortfolioServicer(), server)
    server.add_insecure_port(f'[::]:{GRPC_PORT}')
    server.start()
    print(f"Server gRPC del portafoglio avviato sulla porta {GRPC_PORT}")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    serve()
