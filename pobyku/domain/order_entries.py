from __future__ import annotations

from dataclasses import dataclass

from .interfaces import OrderEntryStore, OrderItemView
from .money import Money


@dataclass(frozen=True)
class OrderEntry:
    item: OrderItemView


class InMemoryOrderEntries(OrderEntryStore):
    def __init__(self) -> None:
        self._entries: list[OrderEntry] = []

    def add(self, item: OrderItemView) -> None:
        if item is None:
            raise ValueError("Cannot add empty item to order")
        self._entries.append(OrderEntry(item=item))

    def remove_at(self, index: int) -> None:
        if index < 0 or index >= len(self._entries):
            raise IndexError("Order item index out of range")
        del self._entries[index]

    def get_entries(self) -> tuple[OrderEntry, ...]:
        return tuple(self._entries)

    def get_total(self) -> Money:
        total = Money.zero()
        for entry in self._entries:
            total = total + entry.item.get_price()
        return total

    def is_empty(self) -> bool:
        return not self._entries

    def describe_items(self) -> tuple[str, ...]:
        return tuple(
            f"{entry.item.get_name()} - {entry.item.get_price().format_pln()}"
            for entry in self._entries
        )
