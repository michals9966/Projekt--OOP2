from __future__ import annotations

import re

from .interfaces import AddonOption, OrderItem
from .money import Money


def _with_addon_label(name: str, label: str) -> str:
    pattern = re.compile(rf" \+ (?:(\d+)x )?{re.escape(label)}(?= \+ |$)")
    match = pattern.search(name)
    if not match:
        return f"{name} + {label}"
    count = int(match.group(1) or "1") + 1
    replacement = f" + {count}x {label}"
    return name[: match.start()] + replacement + name[match.end() :]


class OrderItemDecorator(OrderItem):
    def __init__(self, wrapped: OrderItem) -> None:
        self._wrapped = wrapped

    def get_name(self) -> str:
        return self._wrapped.get_name()

    def get_price(self) -> Money:
        return self._wrapped.get_price()


class PricedAddOn(OrderItemDecorator):
    label: str
    price_delta: Money

    def get_name(self) -> str:
        return _with_addon_label(self._wrapped.get_name(), self.label)

    def get_price(self) -> Money:
        return self._wrapped.get_price() + self.price_delta


class CheeseAddOn(PricedAddOn):
    label = "ser cheddar"
    price_delta = Money.from_str("4.00")


class BaconAddOn(PricedAddOn):
    label = "bekon"
    price_delta = Money.from_str("5.00")


class DoubleMeatAddOn(PricedAddOn):
    label = "podwójne mięso"
    price_delta = Money.from_str("12.00")


class SauceAddOn(PricedAddOn):
    label = "sos autorski"
    price_delta = Money.from_str("4.00")


class JalapenoAddOn(PricedAddOn):
    label = "jalapeño"
    price_delta = Money.from_str("3.00")


class FriedEggAddOn(PricedAddOn):
    label = "jajko sadzone"
    price_delta = Money.from_str("4.00")


def _addon_option(decorator: type[PricedAddOn]) -> AddonOption:
    name = f"{decorator.label.capitalize()} (+{decorator.price_delta.format_pln()})"
    return AddonOption(name, decorator)


AVAILABLE_ADDONS: tuple[AddonOption, ...] = (
    _addon_option(CheeseAddOn),
    _addon_option(BaconAddOn),
    _addon_option(DoubleMeatAddOn),
    _addon_option(SauceAddOn),
    _addon_option(JalapenoAddOn),
    _addon_option(FriedEggAddOn),
)
