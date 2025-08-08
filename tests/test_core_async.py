import asyncio
import pytest
import logging
from src.event_bus.core import AsyncEventBus
from src.event_bus.adapters.memory_adapter import AsyncInMemoryEventStore

@pytest.mark.asyncio
async def test_async_eventbus_with_memory_adapter():
    store = AsyncInMemoryEventStore()
    bus = AsyncEventBus(event_store=store)
    await bus.publish("persisted_event", {"x": 2})
    assert store.events == [("persisted_event", {"x": 2})]

@pytest.mark.asyncio
async def test_async_publish_and_subscribe():
    bus = AsyncEventBus()
    results = []
    async def handler(payload):
        results.append(payload)
    bus.subscribe("test_event", handler)
    await bus.publish("test_event", {"foo": "baz"})
    assert results == [{"foo": "baz"}]

@pytest.mark.asyncio
async def test_async_subscribe_non_callable():
    bus = AsyncEventBus()
    with pytest.raises(ValueError):
        bus.subscribe("event", lambda x: x)  # not async

@pytest.mark.asyncio
async def test_async_publish_no_subscribers(caplog):
    bus = AsyncEventBus()
    with caplog.at_level(logging.INFO):
        await bus.publish("no_subs", {"data": 2})
        assert "No async subscribers for event 'no_subs'" in caplog.text

@pytest.mark.asyncio
async def test_async_multiple_subscribers():
    bus = AsyncEventBus()
    results = []
    async def handler1(payload):
        results.append(("h1", payload))
    async def handler2(payload):
        results.append(("h2", payload))
    bus.subscribe("multi", handler1)
    bus.subscribe("multi", handler2)
    await bus.publish("multi", 99)
    assert ("h1", 99) in results and ("h2", 99) in results

@pytest.mark.asyncio
async def test_async_handler_exception_logged(caplog):
    bus = AsyncEventBus()
    async def bad_handler(payload):
        raise RuntimeError("fail async!")
    bus.subscribe("err", bad_handler)
    with caplog.at_level(logging.ERROR):
        await bus.publish("err", 123)
        assert "Error in async handler" in caplog.text
