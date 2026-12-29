from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .model import Model, utcnow


def cutoff(ttl: int) -> str:
    """Returns the oldest timestamp that still counts as fresh. A TTL of 0 or less expires everything."""
    if ttl <= 0:
        return "9999-12-31T23:59:59+00:00"
    moment = datetime.now(timezone.utc) - timedelta(seconds=ttl)
    return moment.isoformat(timespec="seconds")


class User(Model):
    table = "users"
    fields = {
        "id": "INTEGER PRIMARY KEY",
        "username": "TEXT",
        "first_name": "TEXT",
        "last_name": "TEXT",
        "language": "TEXT DEFAULT 'en'",
        "is_banned": "INTEGER DEFAULT 0",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    }

    @property
    def display_name(self) -> str:
        return self.first_name or self.username or str(self.id)


class KeyValue(Model):
    """Small key/value cache with an optional TTL in seconds."""

    table = "keyvalue"
    fields = {
        "name": "TEXT PRIMARY KEY",
        "value": "TEXT",
        "expires_at": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    }
    primary_key = "name"

    @classmethod
    async def read(cls, name: str, default: str | None = None) -> str | None:
        row = await cls.get(name=name)
        if row is None:
            return default
        if row.expires_at and str(row.expires_at) < utcnow():
            await row.delete_row()
            return default
        return row.value

    @classmethod
    async def write(cls, name: str, value: str, ttl: int | None = None) -> None:
        expires_at = None
        if ttl is not None:
            if ttl <= 0:
                expires_at = "1970-01-01T00:00:00+00:00"
            else:
                moment = datetime.now(timezone.utc) + timedelta(seconds=ttl)
                expires_at = moment.isoformat(timespec="seconds")

        row = await cls.get(name=name)
        if row is None:
            await cls.create(name=name, value=value, expires_at=expires_at)
        else:
            row.value = value
            row.expires_at = expires_at
            await row.save()

    @classmethod
    async def bump(cls, name: str, amount: int = 1) -> int:
        current = await cls.read(name, "0")
        try:
            total = int(current) + amount
        except ValueError:
            total = amount
        await cls.write(name, str(total))
        return total

    @classmethod
    async def forget(cls, name: str) -> None:
        await cls.delete(name=name)


MODELS = (User, KeyValue)
