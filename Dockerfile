FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_HOST=0.0.0.0 \
    APP_PORT=8080 \
    DB_BACKEND=sqlite \
    SQLITE_PATH=/data/todo.db

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir flet==0.27.4 python-dotenv==1.0.1 bcrypt==4.2.1 mysql-connector-python==9.2.0

COPY src ./src
COPY .env.example ./.env.example
RUN mkdir -p /data

EXPOSE 8080
VOLUME ["/data"]

CMD ["python", "src/main.py"]
