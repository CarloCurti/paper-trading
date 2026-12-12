import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./users.db")
REPLY_DELAY = float(os.environ.get("REPLY_DELAY", "0"))
PORTFOLIO_SERVICE_URL = os.environ.get("PORTFOLIO_SERVICE_URL", "http://localhost:8004")
PORTFOLIO_TIMEOUT = float(os.environ.get("PORTFOLIO_TIMEOUT", "5"))
