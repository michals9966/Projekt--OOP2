from __future__ import annotations

from typing import Sequence

from .interfaces import (
    AddonOption,
    MenuItemView,
    OrderItem,
    OrderItemConfigurator,
    OrderItemView,
)
from .order_item import MenuProduct

MAIN_DISH_CATEGORY = "Burgery"


class ConfigurableOrderItemConfigurator(OrderItemConfigurator):
    def __init__(
        self,
        options: Sequence[AddonOption],
        configurable_categories: Sequence[str] = (MAIN_DISH_CATEGORY,),
    ) -> None:
        self._options = tuple(options)
        self._configurable_categories = tuple(configurable_categories)

    def supports_addons(self, base_item: MenuItemView) -> bool:
        return base_item.category in self._configurable_categories

    def get_addon_names(self) -> Sequence[str]:
        return tuple(option.name for option in self._options)

    def configure(
        self,
        base_item: MenuItemView,
        selected_addon_names: Sequence[str],
    ) -> OrderItemView:
        configured: OrderItem = MenuProduct(base_item)
        if not self.supports_addons(base_item):
            return configured
        options = {option.name: option for option in self._options}
        for name in selected_addon_names:
            option = options.get(name)
            if option is not None:
                configured = option.decorate(configured)
        return configured
