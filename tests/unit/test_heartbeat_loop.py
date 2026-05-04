import pytest

from aethon.heartbeat import HeartbeatLoop, HeartbeatResult


# ---------------------------------------------------------------------------
# Concrete test implementation
# ---------------------------------------------------------------------------


class _TrackingLoop(HeartbeatLoop[str]):
    """HeartbeatLoop that tracks every call for assertion."""

    def __init__(self, items: list[str], done_items: set[str] | None = None):
        self._items = items
        self._done = done_items or set()
        self.actions_taken: list[str] = []
        self.errors_seen: list[tuple] = []

    async def fetch_items(self) -> list[str]:
        return list(self._items)

    async def is_done(self, item: str) -> bool:
        return item in self._done

    async def take_action(self, item: str) -> None:
        self.actions_taken.append(item)

    def on_error(self, item: str, exc: Exception) -> None:
        self.errors_seen.append((item, exc))


class _ErrorLoop(_TrackingLoop):
    """Loop whose take_action always raises."""

    async def take_action(self, item: str) -> None:
        raise RuntimeError(f"action failed: {item}")


# ---------------------------------------------------------------------------
# run_once
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_run_once_acts_on_undone_items():
    loop = _TrackingLoop(["a", "b", "c"], done_items={"b"})
    result = await loop.run_once()
    assert result.items_checked == 3
    assert result.actions_taken == 2
    assert result.errors == 0
    assert loop.actions_taken == ["a", "c"]


@pytest.mark.asyncio
async def test_run_once_all_done_is_noop():
    loop = _TrackingLoop(["a", "b"], done_items={"a", "b"})
    result = await loop.run_once()
    assert result.actions_taken == 0
    assert loop.actions_taken == []


@pytest.mark.asyncio
async def test_run_once_empty_items():
    loop = _TrackingLoop([])
    result = await loop.run_once()
    assert result.items_checked == 0
    assert result.actions_taken == 0
    assert result.errors == 0


@pytest.mark.asyncio
async def test_run_once_error_counted_not_raised():
    loop = _ErrorLoop(["a", "b"])
    result = await loop.run_once()
    assert result.errors == 2
    assert result.actions_taken == 0
    assert len(loop.errors_seen) == 2


@pytest.mark.asyncio
async def test_run_once_error_continues_remaining_items():
    """An error on one item must not block processing of subsequent items."""

    class _PartialErrorLoop(HeartbeatLoop[str]):
        def __init__(self):
            self.taken: list[str] = []

        async def fetch_items(self):
            return ["ok1", "fail", "ok2"]

        async def is_done(self, item):
            return False

        async def take_action(self, item):
            if item == "fail":
                raise ValueError("boom")
            self.taken.append(item)

    loop = _PartialErrorLoop()
    result = await loop.run_once()
    assert result.errors == 1
    assert result.actions_taken == 2
    assert loop.taken == ["ok1", "ok2"]


# ---------------------------------------------------------------------------
# run_once_sync
# ---------------------------------------------------------------------------


def test_run_once_sync_returns_result():
    loop = _TrackingLoop(["x", "y"], done_items={"x"})
    result = loop.run_once_sync()
    assert isinstance(result, HeartbeatResult)
    assert result.items_checked == 2
    assert result.actions_taken == 1


# ---------------------------------------------------------------------------
# HeartbeatResult
# ---------------------------------------------------------------------------


def test_heartbeat_result_defaults():
    r = HeartbeatResult()
    assert r.items_checked == 0
    assert r.actions_taken == 0
    assert r.errors == 0


def test_heartbeat_result_fields():
    r = HeartbeatResult(items_checked=10, actions_taken=3, errors=1)
    assert r.items_checked == 10
    assert r.actions_taken == 3
    assert r.errors == 1


# ---------------------------------------------------------------------------
# No external dependencies
# ---------------------------------------------------------------------------


def test_no_external_deps():
    """HeartbeatLoop must import cleanly with zero third-party packages."""
    import importlib
    import sys

    # Remove from cache to force fresh import
    for key in list(sys.modules.keys()):
        if "aethon.heartbeat" in key:
            del sys.modules[key]

    mod = importlib.import_module("aethon.heartbeat")
    assert hasattr(mod, "HeartbeatLoop")
    assert hasattr(mod, "HeartbeatResult")
