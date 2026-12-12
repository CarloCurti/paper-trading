FROM python:3.11-slim

WORKDIR /app

COPY orders/requirements.txt .
RUN pip install -r requirements.txt

COPY orders/app/ app/
COPY proto/portfolio_pb2.py .
COPY proto/portfolio_pb2_grpc.py .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
