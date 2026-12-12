import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./market_data.db")
REPLY_DELAY = float(os.environ.get("REPLY_DELAY", "0"))
FETCH_INTERVAL_SECONDS = int(os.environ.get("FETCH_INTERVAL_SECONDS", "30"))
USERS_SERVICE_URL = os.environ.get("USERS_SERVICE_URL", "http://localhost:8001")
USER_LOOKUP_TIMEOUT = float(os.environ.get("USER_LOOKUP_TIMEOUT", "5")) 
