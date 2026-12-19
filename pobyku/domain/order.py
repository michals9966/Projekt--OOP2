from __future__ import annotations

from datetime import datetime
from typing import Sequence

from .interfaces import (
    Clock,
    DiscountStrategy,
    OrderEntryStore,
    OrderEvent,
    OrderEventPublisher,
    OrderItemView,
    OrderObserver,
    OrderPort,
    OrderPricing,
    OrderSnapshot,
)
from .money import Money
from .order_entries import OrderEntry


class Order(OrderPort):
    def __init__(
        self,
        entries: OrderEntryStore,
        pricing: OrderPricing,
        events: OrderEventPublisher,
        clock: Clock,
    ) -> None:
        self._entries = entries
        self._pricing = pricing
        self._events = events
        self._clock = clock
        self._placed = False
        self._order_id: str | None = None
        self._placed_at: datetime | None = None

    def attach(self, observer: OrderObserver) -> None:
        self._events.attach(observer)

    def detach(self, observer: OrderObserver) -> None:
        self._events.detach(observer)

    def add_item(self, item: OrderItemView) -> None:
        self._ensure_not_placed()
        self._entries.add(item)
        self._notify(OrderEvent.ITEM_ADDED)

    def remove_item_at(self, index: int) -> None:
        self._ensure_not_placed()
        self._entries.remove_at(index)
        self._notify(OrderEvent.ITEM_REMOVED)

    def get_entries(self) -> Sequence[OrderEntry]:
        return self._entries.get_entries()

    def is_empty(self) -> bool:
        return self._entries.is_empty()

    def get_total(self) -> Money:
        return self._entries.get_total()

    def set_discount(self, discount: DiscountStrategy) -> None:
        self._ensure_not_placed()
        self._pricing.set_discount(discount)
        self._notify(OrderEvent.DISCOUNT_CHANGED)

    def get_discount(self) -> DiscountStrategy:
        return self._pricing.get_discount()

    def get_discount_amount(self) -> Money:
        return self._pricing.get_discount_amount(self.get_total())

    def get_payable_total(self) -> Money:
        return self._pricing.get_payable_total(self.get_total())

    def place(self, order_id: str, placed_at: datetime | None = None) -> None:
        self._ensure_not_placed()
        if self.is_empty():
            raise ValueError("Cannot place an empty order")
        self._order_id = order_id
        self._placed_at = placed_at or self._clock.now()
        self._placed = True
        self._notify(OrderEvent.ORDER_PLACED)

    @property
    def is_placed(self) -> bool:
        return self._placed

    @property
    def order_id(self) -> str | None:
        return self._order_id

    @property
    def placed_at(self) -> datetime | None:
        return self._placed_at

    def snapshot(self) -> OrderSnapshot:
        return OrderSnapshot(
            order_id=self._order_id,
            placed_at=self._placed_at.strftime("%Y-%m-%d %H:%M:%S") if self._placed_at else None,
            items_count=len(self._entries.get_entries()),
            items=self._entries.describe_items(),
            total=self.get_total().format_pln(),
            discount=self.get_discount_amount().format_pln(),
            payable=self.get_payable_total().format_pln(),
            discount_name=self.get_discount().description(),
            is_placed=self._placed,
        )

    def _notify(self, event_type: OrderEvent) -> None:
        self._events.notify(event_type.value, self.snapshot())

    def _ensure_not_placed(self) -> None:
        if self._placed:
            raise RuntimeError("Placed order cannot be modified")
