import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./portfolio.db")
GRPC_PORT = os.environ.get("GRPC_PORT", "50051")
INITIAL_CASH = float(os.environ.get("INITIAL_CASH", "10000.0"))
