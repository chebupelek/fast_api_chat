import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
backend = os.environ["COMPOSE_PROFILES"]
host = os.getenv("DB_HOST", "localhost")
redis_host = os.getenv("REDIS_HOST", "localhost")
credentials = dict(username="messenger", password=os.environ["DB_PASSWORD"], host=host)

if backend == "postgres":
    database_url = URL.create("postgresql+psycopg", port=5432, database="messenger", **credentials)
elif backend == "oracle":
    database_url = URL.create("oracle+oracledb", port=1521, query={"service_name": "FREEPDB1"}, **credentials)
else:
    raise ValueError("COMPOSE_PROFILES должен быть postgres или oracle")