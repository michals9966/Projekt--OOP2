from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Callable, Protocol, Sequence, runtime_checkable

from .money import Money


@runtime_checkable
class PriceView(Protocol):
    def format_pln(self) -> str: ...


@runtime_checkable
class MenuItemView(Protocol):
    id: str
    name: str
    category: str
    price: PriceView
    description: str
    image_url: str


@runtime_checkable
class OrderItemView(Protocol):
    def get_name(self) -> str: ...

    def get_price(self) -> PriceView: ...

    @property
    def name(self) -> str: ...

    @property
    def price(self) -> PriceView: ...


class OrderItem(ABC):
    @abstractmethod
    def get_name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_price(self) -> Money:
        raise NotImplementedError

    @property
    def name(self) -> str:
        return self.get_name()

    @property
    def price(self) -> Money:
        return self.get_price()


class OrderEvent(str, Enum):
    ITEM_ADDED = "ITEM_ADDED"
    ITEM_REMOVED = "ITEM_REMOVED"
    DISCOUNT_CHANGED = "DISCOUNT_CHANGED"
    ORDER_PLACED = "ORDER_PLACED"


@runtime_checkable
class CartEntryView(Protocol):
    @property
    def item(self) -> OrderItemView: ...


@runtime_checkable
class OrderEntryView(Protocol):
    @property
    def item(self) -> OrderItemView: ...


@dataclass(frozen=True)
class OrderSnapshot:
    order_id: str | None
    placed_at: str | None
    items_count: int
    items: tuple[str, ...]
    total: str
    discount: str
    payable: str
    discount_name: str
    is_placed: bool


class Clock(ABC):
    @abstractmethod
    def now(self) -> datetime:
        raise NotImplementedError


class MenuItemCreator(ABC):
    @abstractmethod
    def create(
        self,
        item_id: str,
        name: str,
        category: str,
        price_pln: str,
        description: str = "",
        image_url: str = "",
    ) -> MenuItemView:
        raise NotImplementedError


class MenuRepository(ABC):
    @abstractmethod
    def get_items(self) -> Sequence[MenuItemView]:
        raise NotImplementedError


class MenuCatalog(ABC):
    @abstractmethod
    def get_categories(self) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def get_items_by_category(self, category: str) -> Sequence[MenuItemView]:
        raise NotImplementedError

    @abstractmethod
    def get_item_by_id(self, item_id: str) -> MenuItemView:
        raise NotImplementedError


class ShoppingCart(ABC):
    @abstractmethod
    def add_item(self, item: OrderItemView | MenuItemView) -> None:
        raise NotImplementedError

    @abstractmethod
    def remove_item_at(self, index: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_entries(self) -> Sequence[CartEntryView]:
        raise NotImplementedError

    @abstractmethod
    def get_total(self) -> Money:
        raise NotImplementedError

    @abstractmethod
    def is_empty(self) -> bool:
        raise NotImplementedError


class DiscountStrategy(ABC):
    @abstractmethod
    def calculate_discount(self, total: Money) -> Money:
        raise NotImplementedError

    @abstractmethod
    def description(self) -> str:
        raise NotImplementedError

    def is_valid(self) -> bool:
        return True

    def validation_message(self) -> str:
        return ""


@dataclass(frozen=True)
class DiscountOptionView:
    name: str
    requires_promo_code: bool


@dataclass(frozen=True)
class PromoCodeTerms:
    code: str
    rate: Decimal
    description: str


@dataclass(frozen=True)
class DiscountSelection:
    discount: DiscountStrategy
    requires_promo_code: bool
    is_valid: bool
    message: str


class DiscountPolicy(ABC):
    @abstractmethod
    def get_options(self) -> Sequence[DiscountOptionView]:
        raise NotImplementedError

    @abstractmethod
    def create(self, option_name: str, promo_code: str = "") -> DiscountSelection:
        raise NotImplementedError


class OrderObserver(ABC):
    @abstractmethod
    def update(self, event_type: str, snapshot: OrderSnapshot) -> None:
        raise NotImplementedError


class OrderEntryStore(ABC):
    @abstractmethod
    def add(self, item: OrderItemView) -> None:
        raise NotImplementedError

    @abstractmethod
    def remove_at(self, index: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_entries(self) -> Sequence[OrderEntryView]:
        raise NotImplementedError

    @abstractmethod
    def get_total(self) -> Money:
        raise NotImplementedError

    @abstractmethod
    def is_empty(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def describe_items(self) -> tuple[str, ...]:
        raise NotImplementedError


class OrderPricing(ABC):
    @abstractmethod
    def set_discount(self, discount: DiscountStrategy) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_discount(self) -> DiscountStrategy:
        raise NotImplementedError

    @abstractmethod
    def get_discount_amount(self, total: Money) -> Money:
        raise NotImplementedError

    @abstractmethod
    def get_payable_total(self, total: Money) -> Money:
        raise NotImplementedError


class OrderEventPublisher(ABC):
    @abstractmethod
    def attach(self, observer: OrderObserver) -> None:
        raise NotImplementedError

    @abstractmethod
    def detach(self, observer: OrderObserver) -> None:
        raise NotImplementedError

    @abstractmethod
    def notify(self, event_type: str, snapshot: OrderSnapshot) -> None:
        raise NotImplementedError


class OrderPort(ABC):
    @abstractmethod
    def attach(self, observer: OrderObserver) -> None:
        raise NotImplementedError

    @abstractmethod
    def detach(self, observer: OrderObserver) -> None:
        raise NotImplementedError

    @abstractmethod
    def add_item(self, item: OrderItemView) -> None:
        raise NotImplementedError

    @abstractmethod
    def remove_item_at(self, index: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_entries(self) -> Sequence[OrderEntryView]:
        raise NotImplementedError

    @abstractmethod
    def is_empty(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_total(self) -> Money:
        raise NotImplementedError

    @abstractmethod
    def set_discount(self, discount: DiscountStrategy) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_discount(self) -> DiscountStrategy:
        raise NotImplementedError

    @abstractmethod
    def get_discount_amount(self) -> Money:
        raise NotImplementedError

    @abstractmethod
    def get_payable_total(self) -> Money:
        raise NotImplementedError

    @abstractmethod
    def place(self, order_id: str, placed_at: datetime | None = None) -> None:
        raise NotImplementedError

    @property
    @abstractmethod
    def is_placed(self) -> bool:
        raise NotImplementedError

    @property
    @abstractmethod
    def order_id(self) -> str | None:
        raise NotImplementedError

    @property
    @abstractmethod
    def placed_at(self) -> datetime | None:
        raise NotImplementedError

    @abstractmethod
    def snapshot(self) -> OrderSnapshot:
        raise NotImplementedError


@dataclass(frozen=True)
class AddonOption:
    name: str
    decorate: Callable[[OrderItem], OrderItem]


class OrderItemConfigurator(ABC):
    @abstractmethod
    def supports_addons(self, base_item: MenuItemView) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_addon_names(self) -> Sequence[str]:
        raise NotImplementedError

    @abstractmethod
    def configure(
        self,
        base_item: MenuItemView,
        selected_addon_names: Sequence[str],
    ) -> OrderItemView:
        raise NotImplementedError


@runtime_checkable
class KitchenOrderView(Protocol):
    @property
    def order_id(self) -> str: ...

    @property
    def placed_at(self) -> str | None: ...

    @property
    def items(self) -> Sequence[str]: ...

    @property
    def payable(self) -> str: ...

    @property
    def status(self) -> str: ...


class HistoryObserverPort(Protocol):
    def source_description(self) -> str: ...

    def read_content(self) -> str: ...

    def update(self, event_type: str, snapshot: OrderSnapshot) -> None: ...


class KitchenObserverPort(Protocol):
    def update(self, event_type: str, snapshot: OrderSnapshot) -> None: ...

    def get_pending_orders(self) -> Sequence[KitchenOrderView]: ...
