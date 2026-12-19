from datetime import datetime

from pobyku.domain.clock import FixedClock
from pobyku.domain.discounts import StudentDiscount
from pobyku.domain.menu_factory import MenuItemFactory
from pobyku.domain.observers import KitchenScreenObserver, OrderHistoryObserver
from pobyku.domain.order_item import MenuProduct
from pobyku.domain.services import create_order


def make_product():
    item = MenuItemFactory().create("b1", "Klasyk poByku", "Burgery", "32.00")
    return MenuProduct(item)


def test_order_notifies_history_observer_on_add_and_place(tmp_path):
    history_file = tmp_path / "history.txt"
    history = OrderHistoryObserver(history_file, FixedClock(datetime(2026, 5, 20, 12, 30)))
    order = create_order()
    order.attach(history)
    order.add_item(make_product())
    order.place("ORD-0001", datetime(2026, 5, 20, 12, 0))

    content = history_file.read_text(encoding="utf-8")
    assert "[2026-05-20 12:30:00] EVENT: ITEM_ADDED" in content
    assert "EVENT: ORDER_PLACED" in content
    assert "ORD-0001" in content


def test_kitchen_observer_receives_placed_orders():
    kitchen = KitchenScreenObserver()
    order = create_order()
    order.attach(kitchen)
    order.add_item(make_product())
    order.set_discount(StudentDiscount())
    order.place("ORD-0002", datetime(2026, 5, 20, 12, 5))

    pending = kitchen.get_pending_orders()
    assert len(pending) == 1
    assert pending[0].order_id == "ORD-0002"
    assert pending[0].status == "DO PRZYGOTOWANIA"
    assert pending[0].items[0].startswith("Klasyk poByku")
