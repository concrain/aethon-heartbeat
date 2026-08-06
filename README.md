---
module: infra/sidecar/heartbeat
type: library
owner: god-node
depends: []
consumers: [infra/sidecar/chassis]
last-verified: 2026-08-06
---

# aethon-heartbeat

Periodic state reconciler for stateful REST workflows (ADR-033).

## What breaks without this?

When a webhook is down, a message is lost, or a state transition is missed, the pipeline stalls silently. The heartbeat loop detects these gaps by periodically polling items and driving each to its expected state. It complements the circuit breaker: the circuit breaker handles individual call failures; the heartbeat handles missed events.

## Usage

```python
from aethon.heartbeat import HeartbeatLoop, HeartbeatResult


class MRHeartbeat(HeartbeatLoop[dict]):
    """Check open MRs and merge those that are approved."""

    async def fetch_items(self) -> list[dict]:
        return await self.client.list_open_mrs()

    async def is_done(self, item: dict) -> bool:
        return item["state"] == "merged"

    async def take_action(self, item: dict) -> None:
        await self.client.merge(item["iid"])


# One-shot reconciliation
hb = MRHeartbeat()
result = await hb.run_once()
print(f"Checked {result.items_checked}, acted on {result.actions_taken}")

# Continuous loop (60s default interval)
await hb.run(interval_seconds=30)
```

## API

| Symbol | Type | Description |
|--------|------|-------------|
| `HeartbeatLoop[T]` | ABC, Generic | Abstract base — subclass and implement `fetch_items`, `is_done`, `take_action` |
| `HeartbeatResult` | dataclass | Structured result: `items_checked`, `actions_taken`, `errors` |

### HeartbeatLoop methods

| Method | Description |
|--------|-------------|
| `fetch_items() -> list[T]` | (abstract) Return items needing state check |
| `is_done(item: T) -> bool` | (abstract) True if expected transition already occurred |
| `take_action(item: T) -> None` | (abstract) Drive item to expected state |
| `run_once() -> HeartbeatResult` | Execute one full reconciliation cycle |
| `run_once_sync() -> HeartbeatResult` | Synchronous entry point for non-async callers |
| `run(interval_seconds=60)` | Run indefinitely at given interval |
| `on_error(item, exc)` | Override for structured error logging |

### Idempotency contract

- `is_done()` MUST return `True` when the action has already been taken.
- `take_action()` SHOULD be safe to call even if a concurrent action completed between the `is_done()` check and the `take_action()` call.

## Error handling

| Scenario | Behavior |
|----------|----------|
| `take_action()` raises | Error counted in `HeartbeatResult.errors`, processing continues |
| `on_error()` override | Called with `(item, exception)` for structured logging |
| All items done | `run_once()` returns `HeartbeatResult(actions_taken=0)` — no-op |

## Configuration

| Aspect | Value |
|--------|-------|
| External dependencies | None (zero-dependency) |
| Python version | `==3.13.*` |
| Package version | See `pyproject.toml` |

## Dependency graph

```mermaid
graph TD
    A[aethon-heartbeat] -->|zero deps| B[stdlib only]
    C[aethon-chassis] -->|re-exports| A
    D[service consumers] -->|via chassis| C
```

## References

- ADR-033 (heartbeat reconciler pattern)
- `graphify-out/GRAPH_REPORT.md` for the real dependency graph
