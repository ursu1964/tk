from logging.config import fileConfig

from alembic.operations import Operations
from sqlalchemy import inspect
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from sqlalchemy import text

from alembic import context

from app.core.database import Base
from app.core.config import settings
from app.models import *

config = context.config

config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

_original_create_table = Operations.create_table
_original_create_index = Operations.create_index
_original_add_column = Operations.add_column


def _table_exists(bind, table_name: str) -> bool:
    return inspect(bind).has_table(table_name)


def _column_exists(bind, table_name: str, column_name: str) -> bool:
    return any(column["name"] == column_name for column in inspect(bind).get_columns(table_name))


def _index_exists(bind, table_name: str, index_name: str) -> bool:
    return any(index["name"] == index_name for index in inspect(bind).get_indexes(table_name))


def _safe_create_table(self, table_name, *columns, **kw):
    bind = self.get_bind()
    if _table_exists(bind, table_name):
        return None
    return _original_create_table(self, table_name, *columns, **kw)


def _safe_create_index(self, index_name, table_name, columns, *args, **kw):
    bind = self.get_bind()
    if _table_exists(bind, table_name) and _index_exists(bind, table_name, index_name):
        return None
    return _original_create_index(self, index_name, table_name, columns, *args, **kw)


def _safe_add_column(self, table_name, column, *args, **kw):
    bind = self.get_bind()
    if _table_exists(bind, table_name) and _column_exists(bind, table_name, column.name):
        return None
    return _original_add_column(self, table_name, column, *args, **kw)


Operations.create_table = _safe_create_table  # type: ignore[assignment]
Operations.create_index = _safe_create_index  # type: ignore[assignment]
Operations.add_column = _safe_add_column  # type: ignore[assignment]


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        connection.execute(text("ALTER TABLE IF EXISTS alembic_version ALTER COLUMN version_num TYPE VARCHAR(255)"))
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
