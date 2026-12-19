from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .interfaces import Clock


class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now()


@dataclass(frozen=True)
class FixedClock(Clock):
    value: datetime

    def now(self) -> datetime:
        return self.value
