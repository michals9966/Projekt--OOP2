from datetime import datetime

import pytest

from pobyku.domain.discounts import NoDiscount, StudentDiscount
from pobyku.domain.menu_factory import MenuItemFactory
from pobyku.domain.money import Money
from pobyku.domain.services import create_order
from pobyku.domain.order_item import MenuProduct


def make_product(price="32.00", name="Klasyk poByku"):
    item = MenuItemFactory().create("b1", name, "Burgery", price)
    return MenuProduct(item)


def test_order_calculates_total_discount_and_payable():
    order = create_order()
    order.add_item(make_product("32.00"))
    order.add_item(make_product("12.00", "Frytki"))
    order.set_discount(StudentDiscount())
    assert order.get_total() == Money.from_str("44.00")
    assert order.get_discount_amount() == Money.from_str("6.60")
    assert order.get_payable_total() == Money.from_str("37.40")


def test_order_place_sets_number_and_datetime():
    order = create_order()
    order.add_item(make_product())
    placed_at = datetime(2026, 5, 20, 12, 30)
    order.place("ORD-0001", placed_at)
    assert order.order_id == "ORD-0001"
    assert order.placed_at == placed_at
    assert order.is_placed is True


def test_placed_order_cannot_be_modified():
    order = create_order()
    order.add_item(make_product())
    order.place("ORD-0002", datetime(2026, 5, 20, 12, 31))
    with pytest.raises(RuntimeError):
        order.add_item(make_product("10.00", "Sok"))
    with pytest.raises(RuntimeError):
        order.set_discount(NoDiscount())


def test_empty_order_cannot_be_placed():
    order = create_order()
    with pytest.raises(ValueError):
        order.place("ORD-0003")
