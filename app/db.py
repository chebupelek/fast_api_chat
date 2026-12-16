from sqlalchemy import create_engine, literal, select
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import database_url

engine = create_engine(database_url, pool_pre_ping=True)
sessions = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def check_connection():
    with engine.connect() as connection:
        return connection.execute(select(literal(1))).scalar_one()


if __name__ == "__main__":
    print(check_connection())