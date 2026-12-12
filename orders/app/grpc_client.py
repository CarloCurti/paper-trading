import grpc
import time
from app.config import PORTFOLIO_GRPC_URL, PORTFOLIO_TIMEOUT, PORTFOLIO_ATTEMPTS, PAUSE

import portfolio_pb2
import portfolio_pb2_grpc

def apply_order_via_grpc(order_id: str, email: str, symbol: str, side: str, quantity: int, price: float, order_date: str) -> tuple[bool, str, float, int]:
    """Chiama il servizio gRPC del portafoglio per applicare un ordine. Restituisce (esito, messaggio, nuovo saldo, nuova quantità)."""
    for attempt in range(1, PORTFOLIO_ATTEMPTS + 1):
        try:
            channel = grpc.insecure_channel(PORTFOLIO_GRPC_URL)
            stub = portfolio_pb2_grpc.PortfolioServiceStub(channel)
            
            request = portfolio_pb2.ApplyOrderRequest(
                order_id=order_id,
                email=email,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                order_date=order_date
            )
            
            response = stub.ApplyOrder(request, timeout=PORTFOLIO_TIMEOUT)
            return response.success, response.message, response.new_cash, response.new_quantity
            
        except grpc.RpcError as e:
            if attempt == PORTFOLIO_ATTEMPTS:
                return False, f"Errore gRPC dopo {PORTFOLIO_ATTEMPTS} tentativi: {e.details()}", 0.0, 0
            time.sleep(PAUSE * attempt)
        finally:
            channel.close()
    
    return False, "Impossibile connettersi al servizio portfolio", 0.0, 0
