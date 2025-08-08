import pytest
import logging
from src.event_bus import EventBus
from src.event_bus.adapters.memory_adapter import InMemoryEventStore

def test_eventbus_with_memory_adapter():
    store = InMemoryEventStore()
    bus = EventBus(event_store=store)
    bus.publish("persisted_event", {"x": 1})
    assert store.events == [("persisted_event", {"x": 1})]

def test_publish_and_subscribe():
    bus = EventBus()
    results = []
    def handler(payload):
        results.append(payload)
    bus.subscribe("test_event", handler)
    bus.publish("test_event", {"foo": "bar"})
    assert results == [{"foo": "bar"}]

def test_subscribe_non_callable():
    bus = EventBus()
    with pytest.raises(ValueError):
        bus.subscribe("event", "not_a_function")

def test_publish_no_subscribers(caplog):
    bus = EventBus()
    with caplog.at_level(logging.INFO):
        bus.publish("no_subs", {"data": 1})
        assert "No subscribers for event 'no_subs'" in caplog.text

def test_multiple_subscribers():
    bus = EventBus()
    results = []
    def handler1(payload):
        results.append(("h1", payload))
    def handler2(payload):
        results.append(("h2", payload))
    bus.subscribe("multi", handler1)
    bus.subscribe("multi", handler2)
    bus.publish("multi", 42)
    assert ("h1", 42) in results and ("h2", 42) in results

def test_handler_exception_logged(caplog):
    bus = EventBus()
    def bad_handler(payload):
        raise RuntimeError("fail!")
    bus.subscribe("err", bad_handler)
    with caplog.at_level(logging.ERROR):
        bus.publish("err", 123)
        assert "Error in handler" in caplog.text
