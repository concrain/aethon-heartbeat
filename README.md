---
module: infra/sidecar/heartbeat
type: library
owner: god-node
depends: []
consumers: [infra/sidecar/chassis, infra/sidecar/deadlock]
related: [rules:rule:test-coverage-gates, knowledge:arch:distributed-patterns]
last-verified: 2026-12-21T12:10:16Z
---

# aethon-heartbeat

Periodic state reconciler for stateful REST workflows (ADR-033).

## What breaks without this?

When a webhook is down, a message is lost, or a state transition is missed, the pipeline stalls silently. The heartbeat loop detects these gaps by periodically polling items and driving each to its expected state. It complements the circuit breaker: the circuit breaker handles individual call failures; the heartbeat handles missed events.

---

## Install

This package is part of the aethon sidecar family. Clone it beside the other packages with the one-command bootstrap in the [aethon-chassis README](https://github.com/concrain/aethon-chassis#workspace-layout), then add it to your `pixi.toml` as a path dependency:

```toml
[pypi-dependencies]
aethon-heartbeat = { path = "../heartbeat", editable = true }
```

Or take it through the chassis, which re-exports every sidecar from one install:

```toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Source: https://github.com/concrain/aethon-heartbeat

---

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

---

## How it works

```mermaid
graph TD
    subgraph "HeartbeatLoop.run_once()"
        A[fetch_items] --> B{for each item}
        B --> C{is_done?}
        C -->|yes| B
        C -->|no| D[take_action]
        D -->|success| E[actions_taken += 1]
        D -->|raises| F[errors += 1 / on_error]
        E --> B
        F --> B
        B -->|all processed| G[return HeartbeatResult]
    end

    H[aethon-chassis] -->|re-exports| I[aethon-heartbeat]
    I -->|zero deps| J[stdlib only]
    K[service consumers] -->|via chassis| H
```

---

## API

| Symbol | Type | Description |
|--------|------|-------------|
| `HeartbeatLoop[T]` | ABC, Generic | Abstract base -- subclass and implement `fetch_items`, `is_done`, `take_action` |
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

---

## Error handling

| Scenario | Behavior |
|----------|----------|
| `take_action()` raises | Error counted in `HeartbeatResult.errors`, processing continues |
| `on_error()` override | Called with `(item, exception)` for structured logging |
| All items done | `run_once()` returns `HeartbeatResult(actions_taken=0)` -- no-op |

---

## Configuration

| Aspect | Value |
|--------|-------|
| External dependencies | None (zero-dependency) |
| Python version | `==3.13.*` |
| Package version | See `pyproject.toml` |

---

## Dependencies

All PyPI deps in `pixi.toml` are pinned to `==<exact>` versions sourced from `pixi.lock`.
Version bumps are explicit MRs -- never silent upgrades.
To re-pin after a `pixi update`: run `brain/scripts/pin-pixi-deps.sh --apply`.

Runtime: none (zero-dependency -- stdlib only).

---

## References

- ADR-033 (heartbeat reconciler pattern)
- `graphify-out/GRAPH_REPORT.md` for the real dependency graph


Last verified: 2026-08-24

## License

MIT. See [LICENSE](LICENSE).
