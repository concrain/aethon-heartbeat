# aethon-heartbeat

A stateless reconciliation loop for workflows driven by events that can go missing. Subclass three methods — *what to check*, *is it done*, *what to do* — and run it once or forever. Async-first, zero dependencies.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![pixi](https://img.shields.io/badge/built%20with-pixi-yellow) ![MIT](https://img.shields.io/badge/license-MIT-green)

## What this solves

Webhooks get dropped, queue messages get lost, a process dies between two steps. Each one leaves an item stuck in a state nobody is watching. A circuit breaker protects individual calls; it cannot notice an event that never arrived. The heartbeat is the other half: a periodic sweep that finds items not yet in their expected state and pushes them there, idempotently.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-heartbeat = { path = "../heartbeat", editable = true }
```

Part of the [aethon sidecar family](https://github.com/concrain/aethon-chassis); the chassis README has a one-command bootstrap that clones every package into the expected layout. Standard library only.

## Quick start

```python
from aethon.heartbeat import HeartbeatLoop

class MergeApproved(HeartbeatLoop[dict]):
    async def fetch_items(self) -> list[dict]:
        return await gitlab.list_open_mrs()

    async def is_done(self, item: dict) -> bool:
        return item["state"] == "merged"

    async def take_action(self, item: dict) -> None:
        await gitlab.merge(item["iid"])

hb = MergeApproved()
result = await hb.run_once()                 # one sweep
print(result.items_checked, result.actions_taken, result.errors)

await hb.run(interval_seconds=30)            # forever, every 30 s
```

`run_once_sync()` exists for callers without an event loop.

## How it works

```mermaid
flowchart TD
    start["run_once()"] --> fetch["fetch_items()"] --> each[for each item]
    each --> done{"is_done(item)?"}
    done -- yes --> each
    done -- no --> act["take_action(item)"]
    act -- ok --> count[actions_taken += 1] --> each
    act -- raises --> err["errors += 1 · on_error(item, exc)"] --> each
    each -- all processed --> result[HeartbeatResult]
```

One failing item never stops the sweep; it is counted and the loop moves on.

## Idempotency contract

The loop is only safe if your subclass keeps two promises:

- `is_done()` returns `True` whenever the action has already happened, by anyone.
- `take_action()` tolerates being called when a concurrent actor finished the job between your `is_done()` check and the action.

## API

| Symbol | Kind | Notes |
|---|---|---|
| `HeartbeatLoop[T]` | ABC, generic in the item type | implement `fetch_items`, `is_done`, `take_action`; optionally override `on_error(item, exc)` |
| `run_once() -> HeartbeatResult` | coroutine | one sweep |
| `run_once_sync() -> HeartbeatResult` | method | one sweep from sync code |
| `run(interval_seconds=60)` | coroutine | sweep, sleep, repeat |
| `HeartbeatResult` | dataclass | `items_checked`, `actions_taken`, `errors` |

## Development

```bash
pixi install
pixi run test        # pytest, coverage gate
pixi run lint        # ruff
pixi run typecheck   # pyright
```

## License

MIT. See [LICENSE](LICENSE).
