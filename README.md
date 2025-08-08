# event-bus

**A beautiful, reusable event bus for Python microservices.**

## Features
- Synchronous and asynchronous event buses
- Pluggable event store adapters (in-memory, custom, etc.)
- Robust error handling and logging
- Extensible, type-safe, and production-ready

## Installation

```bash
pip install git+https://github.com/yourorg/event-bus.git@v0.1.0
```

## Quick Start
### Synchronous Example
```
from event_bus.core import EventBus

bus = EventBus()
results = []

def handler(payload):
    results.append(payload)

bus.subscribe('my_event', handler)
bus.publish('my_event', {'foo': 'bar'})
assert results == [{'foo': 'bar'}]
```
### Asynchronous Example
```
import asyncio
from event_bus.core import AsyncEventBus

bus = AsyncEventBus()
results = []

async def handler(payload):
    results.append(payload)

bus.subscribe('my_event', handler)
asyncio.run(bus.publish('my_event', {'foo': 'bar'}))
assert results == [{'foo': 'bar'}]
```

### Plug-in adaptors
```
from event_bus.core import EventBus
from event_bus.adapters.memory_adapter import InMemoryEventStore

store = InMemoryEventStore()
bus = EventBus(event_store=store)
bus.publish('my_event', {'foo': 'bar'})
print(store.events)  # [('my_event', {'foo': 'bar'})]
```
## Quick Start

### Synchronous Example
```python
from event_bus.core import EventBus

bus = EventBus()
results = []

def handler(payload):
    results.append(payload)

bus.subscribe('my_event', handler)
bus.publish('my_event', {'foo': 'bar'})
assert results == [{'foo': 'bar'}]
```

### Asynchronous Example
```python
import asyncio
from event_bus.core import AsyncEventBus

bus = AsyncEventBus()
results = []

async def handler(payload):
    results.append(payload)

bus.subscribe('my_event', handler)
asyncio.run(bus.publish('my_event', {'foo': 'bar'}))
assert results == [{'foo': 'bar'}]
```

## Adapters
```python
from event_bus.core import EventBus
from event_bus.adapters.memory_adapter import InMemoryEventStore

store = InMemoryEventStore()
bus = EventBus(event_store=store)
bus.publish('my_event', {'foo': 'bar'})
print(store.events)  # [('my_event', {'foo': 'bar'})]
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
