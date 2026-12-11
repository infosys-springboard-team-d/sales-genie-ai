FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements-load.txt ./requirements-load.txt
RUN python -m pip install --no-cache-dir -r requirements-load.txt

COPY tests/load/locustfile.py ./locustfile.py

ENTRYPOINT ["locust", "-f", "/app/locustfile.py"]
