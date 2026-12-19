from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from .interfaces import (
    Clock,
    HistoryObserverPort,
    KitchenObserverPort,
    OrderEvent,
    OrderObserver,
    OrderSnapshot,
)


class OrderHistoryObserver(OrderObserver, HistoryObserverPort):
    def __init__(self, file_path: str | Path, clock: Clock) -> None:
        self._file_path = Path(file_path)
        self._clock = clock

    def update(self, event_type: str, snapshot: OrderSnapshot) -> None:
        timestamp = self._clock.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            f"[{timestamp}] EVENT: {event_type}",
            f"  order_id: {snapshot.order_id or '-'}",
            f"  items_count: {snapshot.items_count}",
            f"  total: {snapshot.total}",
            f"  discount: {snapshot.discount}",
            f"  payable: {snapshot.payable}",
            f"  discount_name: {snapshot.discount_name}",
        ]
        if snapshot.items:
            lines.append("  items:")
            lines.extend(f"    - {item}" for item in snapshot.items)
        lines.append("")
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        with self._file_path.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    def read_content(self) -> str:
        if not self._file_path.exists():
            return ""
        return self._file_path.read_text(encoding="utf-8")

    def source_description(self) -> str:
        return str(self._file_path)


@dataclass(frozen=True)
class KitchenOrder:
    order_id: str
    placed_at: str | None
    items: tuple[str, ...]
    payable: str
    status: str


class KitchenScreenObserver(OrderObserver, KitchenObserverPort):
    def __init__(self) -> None:
        self._pending_orders: list[KitchenOrder] = []

    def update(self, event_type: str, snapshot: OrderSnapshot) -> None:
        if event_type == OrderEvent.ORDER_PLACED.value:
            self._pending_orders.append(
                KitchenOrder(
                    order_id=snapshot.order_id or "-",
                    placed_at=snapshot.placed_at,
                    items=snapshot.items,
                    payable=snapshot.payable,
                    status="DO PRZYGOTOWANIA",
                )
            )

    def get_pending_orders(self) -> Sequence[KitchenOrder]:
        return tuple(self._pending_orders)
