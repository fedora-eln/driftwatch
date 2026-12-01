import logging
import time
from typing import Any

logger = logging.getLogger(__name__)


class TTLCache:
    def __init__(self, ttl_seconds: int = 1200, time_func=None):
        self._store: dict[str, tuple[float, Any]] = {}
        self._ttl = ttl_seconds
        self._time = time_func or time.time

    def get(self, key: str) -> Any | None:
        logger.info("Getting %s", key)
        if key in self._store:
            ts, value = self._store[key]
            if self._time() - ts < self._ttl:
                return value
            del self._store[key]
        return None

    def set(self, key: str, value: Any) -> None:
        logger.info("Setting %s and value", key)
        self._store[key] = (self._time(), value)

    def clear(self) -> None:
        self._store.clear()
