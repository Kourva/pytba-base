from __future__ import annotations

from .model import Model
from .models import MODELS, KeyValue, User
from .sqlite import Database


async def _upgrade(db: Database) -> None:
    """Adds columns that are missing in an older database file."""
    for model in MODELS:
        info = await db.fetchall(f"PRAGMA table_info({model.table})")
        existing = {row["name"] for row in info}
        for name, definition in model.fields.items():
            if name in existing or "PRIMARY KEY" in definition.upper():
                continue
            safe = definition.replace("NOT NULL", "").strip()
            await db.execute(f"ALTER TABLE {model.table} ADD COLUMN {name} {safe}")


async def setup(path: str) -> Database:
    """Connect, bind models and create every table."""
    db = Database(path)
    await db.connect()
    Model.bind(db)
    for model in MODELS:
        await model.migrate(db)
    await _upgrade(db)
    return db


__all__ = [
    "Database",
    "KeyValue",
    "Model",
    "User",
    "setup",
]
