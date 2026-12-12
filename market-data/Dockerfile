FROM python:3.11-slim

WORKDIR /app

COPY market-data/requirements.txt .
RUN pip install -r requirements.txt

COPY market-data/app/ app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
