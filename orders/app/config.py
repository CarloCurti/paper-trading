import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./orders.db")
USERS_SERVICE_URL = os.environ.get("USERS_SERVICE_URL", "http://localhost:8001")
PORTFOLIO_SERVICE_URL = os.environ.get("PORTFOLIO_SERVICE_URL", "http://localhost:8004")
USER_LOOKUP_TIMEOUT = float(os.environ.get("USER_LOOKUP_TIMEOUT", "5"))
MARKET_DATA_URL = os.environ.get("MARKET_DATA_URL", "http://localhost:8002")
PORTFOLIO_GRPC_URL = os.environ.get("PORTFOLIO_GRPC_URL", "localhost:50051")
MARKET_DATA_TIMEOUT = float(os.environ.get("MARKET_DATA_TIMEOUT", "5"))
MARKET_DATA_ATTEMPTS = int(os.environ.get("MARKET_DATA_ATTEMPTS", "3"))
PORTFOLIO_TIMEOUT = float(os.environ.get("PORTFOLIO_TIMEOUT", "5"))
PORTFOLIO_ATTEMPTS = int(os.environ.get("PORTFOLIO_ATTEMPTS", "3"))
PAUSE = float(os.environ.get("PAUSE", "0.5"))
