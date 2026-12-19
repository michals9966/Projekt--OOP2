from __future__ import annotations

from .interfaces import MenuItemView, OrderItem


class MenuProduct(OrderItem):
    def __init__(self, menu_item: MenuItemView) -> None:
        self._menu_item = menu_item

    def get_name(self) -> str:
        return self._menu_item.name

    def get_price(self) -> Money:
        return self._menu_item.price

    @property
    def menu_item(self) -> MenuItemView:
        return self._menu_item

    @property
    def id(self) -> str:
        return self._menu_item.id

    @property
    def category(self) -> str:
        return self._menu_item.category
