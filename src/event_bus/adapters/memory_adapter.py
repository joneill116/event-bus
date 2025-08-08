import asyncio
from typing import Any, List, Tuple

class AsyncInMemoryEventStore:
    """
    Async in-memory event store for development and testing.
    Stores all events as (event_type, payload) tuples.
    """
    def __init__(self) -> None:
        self.events: List[Tuple[str, Any]] = []


    async def store(self, event_type: str, payload: Any) -> None:
        self.events.append((event_type, payload))

class InMemoryEventStore:
    """
    Simple in-memory event store for development and testing.
    Stores all events as (event_type, payload) tuples.
    """
    def __init__(self) -> None:
        self.events: List[Tuple[str, Any]] = []

    def store(self, event_type: str, payload: Any) -> None:
        self.events.append((event_type, payload))
