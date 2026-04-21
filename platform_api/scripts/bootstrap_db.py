from __future__ import annotations

import os

import psycopg2
from psycopg2 import sql


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


def main() -> None:
    user = _env("POSTGRES_USER", "postgres")
    password = _env("POSTGRES_PASSWORD", "cornel64")
    host = _env("POSTGRES_HOST", "localhost")
    port = _env("POSTGRES_PORT", "5432")
    dbname = _env("POSTGRES_DB", "ticket_db")
    admin_db = _env("POSTGRES_ADMIN_DB", "postgres")

    conn = psycopg2.connect(
        dbname=admin_db,
        user=user,
        password=password,
        host=host,
        port=port,
    )
    conn.autocommit = True

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (dbname,),
            )
            exists = cur.fetchone() is not None
            if not exists:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
                print(f"created database {dbname}")
            else:
                print(f"database {dbname} already exists")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
