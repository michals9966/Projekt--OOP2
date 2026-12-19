from __future__ import annotations

from dataclasses import dataclass

from .interfaces import MenuItemView, OrderItemView, ShoppingCart
from .money import Money
from .order_item import MenuProduct


@dataclass(frozen=True)
class CartEntry:
    item: OrderItemView


class Cart(ShoppingCart):
    def __init__(self) -> None:
        self._entries: list[CartEntry] = []

    def add_item(self, item: OrderItemView | MenuItemView) -> None:
        if item is None:
            raise ValueError("Cannot add empty item to cart")
        order_item = item if isinstance(item, OrderItemView) else MenuProduct(item)
        self._entries.append(CartEntry(item=order_item))

    def remove_item_at(self, index: int) -> None:
        if index < 0 or index >= len(self._entries):
            raise IndexError("Cart item index out of range")
        del self._entries[index]

    def get_entries(self) -> list[CartEntry]:
        return list(self._entries)

    def get_total(self) -> Money:
        total = Money.zero()
        for entry in self._entries:
            total = total + entry.item.get_price()
        return total

    def is_empty(self) -> bool:
        return len(self._entries) == 0
