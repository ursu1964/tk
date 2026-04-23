from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parents[1]
ALEMBIC_INI = ROOT / "alembic.ini"


def main() -> None:
    config = Config(str(ALEMBIC_INI))
    command.upgrade(config, "head")


if __name__ == "__main__":
    main()
