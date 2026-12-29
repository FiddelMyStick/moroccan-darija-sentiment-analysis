FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt
COPY darija_sentiment ./darija_sentiment
COPY dashboard ./dashboard
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
CMD ["uvicorn", "darija_sentiment.api:app", "--host", "0.0.0.0", "--port", "8000"]
