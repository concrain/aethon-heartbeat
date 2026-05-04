from __future__ import annotations

import asyncio
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class HeartbeatResult:
    """
    Structured result from one heartbeat cycle.
    schema: aethon/infra/schemas/heartbeat-result/v1/schema.json (ADR-033)
    """

    items_checked: int = 0
    actions_taken: int = 0
    errors: int = 0


class HeartbeatLoop(ABC, Generic[T]):
    """
    Periodic state reconciler for any stateful REST workflow (ADR-033).

    Polls a collection of items and drives each to its expected state when
    the expected transition has not already occurred. Complements the
    circuit breaker: the circuit breaker handles individual call failures;
    the heartbeat handles missed events (webhook down, message lost, etc.).

    Zero external dependencies — the API client is the subclass's concern.

    Pattern per cycle:
        fetch_items()
          → for each item: is_done()? → no: take_action()
          → return HeartbeatResult

    Idempotency contract:
        is_done() MUST return True whenever the action has already been taken.
        take_action() SHOULD be safe to call even if is_done() returned False
        but the action was taken concurrently before take_action() ran.
    """

    @abstractmethod
    async def fetch_items(self) -> list[T]:
        """Return the items that need state checking this cycle."""

    @abstractmethod
    async def is_done(self, item: T) -> bool:
        """Return True if the expected transition has already occurred."""

    @abstractmethod
    async def take_action(self, item: T) -> None:
        """Drive the item to its expected state."""

    async def run_once(self) -> HeartbeatResult:
        """Execute one full reconciliation cycle."""
        result = HeartbeatResult()
        items = await self.fetch_items()
        result.items_checked = len(items)
        for item in items:
            try:
                if not await self.is_done(item):
                    await self.take_action(item)
                    result.actions_taken += 1
            except Exception as exc:
                result.errors += 1
                self.on_error(item, exc)
        return result

    def run_once_sync(self) -> HeartbeatResult:
        """Synchronous entry point for non-async callers (e.g. host scripts)."""
        return asyncio.run(self.run_once())

    async def run(self, interval_seconds: int = 60) -> None:
        """Run the heartbeat loop indefinitely at the given interval."""
        while True:
            await self.run_once()
            await asyncio.sleep(interval_seconds)

    def on_error(self, item: T, exc: Exception) -> None:
        """Called when take_action raises. Override for structured logging."""
        print(f"HeartbeatLoop error on {item!r}: {exc}", file=sys.stderr)
