
import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional, Protocol, TypeVar, Generic, Awaitable

THandler = TypeVar('THandler')

class _BaseEventBus(Generic[THandler]):
    """
    Base class for event buses, managing subscribers and logging.
    Not intended for direct use.
    """
    def __init__(self, logger_name: str) -> None:
        """
        Initialize the event bus with a logger name.
        """
        self._subscribers: Dict[str, List[THandler]] = {}
        self._logger = logging.getLogger(logger_name)

    def _add_handler(self, event_type: str, handler: THandler) -> None:
        """
        Add a handler to the subscriber list for the given event type.
        """
        self._subscribers.setdefault(event_type, []).append(handler)

    def _remove_handler(self, event_type: str, handler: THandler) -> None:
        """
        Remove a handler from the subscriber list for the given event type.
        Raises ValueError if the handler is not found.
        """
        handlers = self._subscribers.get(event_type, [])
        try:
            handlers.remove(handler)
        except ValueError:
            raise ValueError(f"Handler not found for event '{event_type}'")

class AsyncEventStore(Protocol):
    """
    Protocol for async event store adapters.
    Implementations must provide an async store method.
    """
    async def store(self, event_type: str, payload: Any) -> None:
        ...


# Synchronous Event Store Protocol
class EventStore(Protocol):
    """
    Protocol for sync event store adapters.
    Implementations must provide a store method.
    """
    def store(self, event_type: str, payload: Any) -> None:
        ...


# Synchronous EventBus
class EventBus(_BaseEventBus[Callable[[Any], None]]):
    """
    A synchronous event bus for Python microservices.
    Supports publish/subscribe and optional event store.

    Example:
        >>> from event_bus.core import EventBus
        >>> bus = EventBus()
        >>> results = []
        >>> def handler(payload):
        ...     results.append(payload)
        >>> bus.subscribe('my_event', handler)
        >>> bus.publish('my_event', {'foo': 'bar'})
        >>> assert results == [{'foo': 'bar'}]
    """
    def __init__(self, event_store: Optional['EventStore'] = None) -> None:
        super().__init__("event_bus.EventBus")
        self._event_store = event_store

    def subscribe(self, event_type: str, handler: Callable[[Any], None]) -> None:
        if not callable(handler):
            raise ValueError(f"Handler for event '{event_type}' must be callable.")
        self._add_handler(event_type, handler)
        self._logger.debug(f"Handler {handler} subscribed to event '{event_type}'")

    def unsubscribe(self, event_type: str, handler: Callable[[Any], None]) -> None:
        self._remove_handler(event_type, handler)
        self._logger.debug(f"Handler {handler} unsubscribed from event '{event_type}'")

    def publish(self, event_type: str, payload: Any) -> None:
        if self._event_store:
            try:
                self._event_store.store(event_type, payload)
                self._logger.debug(f"Event '{event_type}' stored in event store.")
            except Exception as e:
                self._logger.error(f"Failed to store event '{event_type}': {e}", exc_info=True)
        handlers = self._subscribers.get(event_type, [])
        if not handlers:
            self._logger.info(f"No subscribers for event '{event_type}'")
            return
        for handler in handlers:
            try:
                handler(payload)
                self._logger.debug(f"Event '{event_type}' delivered to {handler}")
            except Exception as e:
                self._logger.error(f"Error in handler {handler} for event '{event_type}': {e}", exc_info=True)

class AsyncEventBus(_BaseEventBus[Callable[[Any], Awaitable[None]]]):
    """
    An async event bus for Python microservices.
    Supports async publish/subscribe and optional async event store.

    Example:
        >>> import asyncio
        >>> from event_bus.core import AsyncEventBus
        >>> bus = AsyncEventBus()
        >>> results = []
        >>> async def handler(payload):
        ...     results.append(payload)
        >>> bus.subscribe('my_event', handler)
        >>> asyncio.run(bus.publish('my_event', {'foo': 'bar'}))
        >>> assert results == [{'foo': 'bar'}]
    """
    def __init__(self, event_store: Optional[AsyncEventStore] = None) -> None:
        super().__init__("event_bus.AsyncEventBus")
        self._event_store = event_store

    def subscribe(self, event_type: str, handler: Callable[[Any], Awaitable[None]]) -> None:
        if not callable(handler) or not asyncio.iscoroutinefunction(handler):
            raise ValueError(f"Handler for event '{event_type}' must be an async function.")
        self._add_handler(event_type, handler)
        self._logger.debug(f"Async handler {handler} subscribed to event '{event_type}'")

    def unsubscribe(self, event_type: str, handler: Callable[[Any], Awaitable[None]]) -> None:
        self._remove_handler(event_type, handler)
        self._logger.debug(f"Async handler {handler} unsubscribed from event '{event_type}'")

    async def publish(self, event_type: str, payload: Any) -> None:
        if self._event_store:
            try:
                await self._event_store.store(event_type, payload)
                self._logger.debug(f"Event '{event_type}' stored in async event store.")
            except Exception as e:
                self._logger.error(f"Failed to store event '{event_type}': {e}", exc_info=True)
        handlers = self._subscribers.get(event_type, [])
        if not handlers:
            self._logger.info(f"No async subscribers for event '{event_type}'")
            return
        for handler in handlers:
            try:
                await handler(payload)
                self._logger.debug(f"Event '{event_type}' delivered to {handler}")
            except Exception as e:
                self._logger.error(f"Error in async handler {handler} for event '{event_type}': {e}", exc_info=True)
