"""Small in-process event bus used by JARVIS subsystems.

The bus deliberately has no external dependencies and never lets one broken
subscriber crash the publisher.  It is intended for lifecycle, task, host and
UI events; it is not a durable message queue.
"""
from __future__ import annotations

import threading
import traceback
from collections import defaultdict
from typing import Callable, Any


class EventBus:
    def __init__(self, logger: Callable[[str], None] = print):
        self._subs: dict[str, list[Callable[[dict], Any]]] = defaultdict(list)
        self._lock = threading.RLock()
        self._log = logger

    def subscribe(self, event: str, callback: Callable[[dict], Any]) -> Callable[[], None]:
        event = str(event).strip()
        if not event or not callable(callback):
            raise ValueError("event and callback are required")
        with self._lock:
            self._subs[event].append(callback)

        def unsubscribe() -> None:
            with self._lock:
                try:
                    self._subs[event].remove(callback)
                except ValueError:
                    pass
        return unsubscribe

    def publish(self, event: str, **payload: Any) -> int:
        with self._lock:
            callbacks = list(self._subs.get(event, ())) + list(self._subs.get("*", ()))
        delivered = 0
        message = {"event": event, **payload}
        for callback in callbacks:
            try:
                callback(message)
                delivered += 1
            except Exception as exc:
                self._log(f"[EventBus] subscriber failed for {event}: {exc}")
                traceback.print_exc()
        return delivered

    def clear(self) -> None:
        with self._lock:
            self._subs.clear()


_global = EventBus()


def bus() -> EventBus:
    return _global
