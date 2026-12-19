from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Sequence

from .addons import AVAILABLE_ADDONS
from .cart import Cart
from .clock import FixedClock, SystemClock
from .discount_policy import ConfigurableDiscountPolicy, create_default_discount_options
from .discounts import NoDiscount
from .interfaces import (
    Clock,
    DiscountPolicy,
    DiscountStrategy,
    HistoryObserverPort,
    KitchenObserverPort,
    MenuCatalog,
    MenuItemCreator,
    MenuRepository,
    OrderItemConfigurator,
    OrderObserver,
    OrderPort,
    ShoppingCart,
)
from .menu import Menu
from .menu_factory import MenuItemFactory
from .menu_repository import DefaultMenuRepository
from .observers import KitchenScreenObserver, OrderHistoryObserver
from .order import Order
from .order_configurator import ConfigurableOrderItemConfigurator
from .order_entries import InMemoryOrderEntries
from .order_events import ObserverOrderEvents
from .order_pricing import DefaultOrderPricing


@dataclass(frozen=True)
class ApplicationServices:
    menu: MenuCatalog
    order_configurator: OrderItemConfigurator
    discount_policy: DiscountPolicy
    history_observer: HistoryObserverPort
    kitchen_observer: KitchenObserverPort
    clock: Clock

    def new_order(self) -> OrderPort:
        return create_order(
            (self.history_observer, self.kitchen_observer),
            clock=self.clock,
        )


def create_default_item_creator() -> MenuItemCreator:
    return MenuItemFactory()


def create_default_menu_repository(
    item_creator: MenuItemCreator | None = None,
) -> MenuRepository:
    return DefaultMenuRepository(item_creator or create_default_item_creator())


def create_default_catalog(
    repository: MenuRepository | None = None,
) -> MenuCatalog:
    return Menu(repository or create_default_menu_repository())


def create_cart() -> ShoppingCart:
    return Cart()


def create_default_discount_policy() -> DiscountPolicy:
    return ConfigurableDiscountPolicy(create_default_discount_options(), NoDiscount())


def create_default_order_item_configurator() -> OrderItemConfigurator:
    return ConfigurableOrderItemConfigurator(AVAILABLE_ADDONS)


def create_clock(value: str | None = None) -> Clock:
    if value is None:
        return SystemClock()
    return FixedClock(datetime.fromisoformat(value))


def create_default_observers(
    history_file: str | Path = "order_history.txt",
    clock: Clock | None = None,
) -> tuple[HistoryObserverPort, KitchenObserverPort]:
    return OrderHistoryObserver(history_file, clock or create_clock()), KitchenScreenObserver()


def create_order(
    observers: Sequence[OrderObserver] = (),
    discount: DiscountStrategy | None = None,
    clock: Clock | None = None,
) -> OrderPort:
    return Order(
        entries=InMemoryOrderEntries(),
        pricing=DefaultOrderPricing(discount or NoDiscount()),
        events=ObserverOrderEvents(observers),
        clock=clock or create_clock(),
    )


def create_order_with_observers(
    history_file: str | Path = "order_history.txt",
    clock: Clock | None = None,
) -> tuple[OrderPort, HistoryObserverPort, KitchenObserverPort]:
    selected_clock = clock or create_clock()
    history_observer, kitchen_observer = create_default_observers(history_file, selected_clock)
    order = create_order((history_observer, kitchen_observer), clock=selected_clock)
    return order, history_observer, kitchen_observer


def create_application_services(
    history_file: str | Path = "order_history.txt",
    clock: Clock | None = None,
) -> ApplicationServices:
    selected_clock = clock or create_clock()
    history_observer, kitchen_observer = create_default_observers(history_file, selected_clock)
    return ApplicationServices(
        menu=create_default_catalog(),
        order_configurator=create_default_order_item_configurator(),
        discount_policy=create_default_discount_policy(),
        history_observer=history_observer,
        kitchen_observer=kitchen_observer,
        clock=selected_clock,
    )


create_app_services = create_application_services
