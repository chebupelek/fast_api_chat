from sqlalchemy import create_engine, literal, select

from .config import DATABASE_URL


engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def check_connection() -> int:
    with engine.connect() as connection:
        statement = select(literal(1))
        result = connection.execute(statement)
        return result.scalar_one()


if __name__ == "__main__":
    print(check_connection())