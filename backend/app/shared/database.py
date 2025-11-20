from prisma import Prisma
from typing import AsyncGenerator
import asyncio


class DatabaseManager:
    def __init__(self):
        self._prisma: Prisma = Prisma()
        self._connected = False

    async def connect(self) -> None:
        if not self._connected:
            await self._prisma.connect()
            self._connected = True

    async def disconnect(self) -> None:
        if self._connected:
            await self._prisma.disconnect()
            self._connected = False

    @property
    def client(self) -> Prisma:
        if not self._connected:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._prisma


# Global database manager instance
db_manager = DatabaseManager()


async def get_database() -> AsyncGenerator[Prisma, None]:
    """Dependency injection for FastAPI endpoints."""
    try:
        await db_manager.connect()
        yield db_manager.client
    finally:
        pass  # Keep connection alive for the application lifecycle


async def init_database() -> None:
    """Initialize database connection on startup."""
    await db_manager.connect()


async def close_database() -> None:
    """Close database connection on shutdown."""
    await db_manager.disconnect()