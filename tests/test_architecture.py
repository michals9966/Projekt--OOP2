from datetime import datetime

from pobyku.domain.addons import CheeseAddOn
from pobyku.domain.clock import FixedClock
from pobyku.domain.interfaces import AddonOption
from pobyku.domain.menu_factory import MenuItemFactory
from pobyku.domain.money import Money
from pobyku.domain.order_configurator import ConfigurableOrderItemConfigurator
from pobyku.domain.order_item import MenuProduct
from pobyku.domain.services import (
    create_application_services,
    create_clock,
    create_default_discount_policy,
    create_order,
)


def make_product():
    return MenuProduct(MenuItemFactory().create("b1", "Klasyk poByku", "Burgery", "32.00"))


def test_order_uses_injected_clock_when_placed_at_is_omitted():
    placed_at = datetime(2026, 5, 20, 12, 0)
    order = create_order(clock=FixedClock(placed_at))
    order.add_item(make_product())

    order.place("ORD-CLOCK")

    assert order.placed_at == placed_at


def test_discount_policy_exposes_options_and_validation():
    policy = create_default_discount_policy()
    options = {option.name: option for option in policy.get_options()}

    assert options["Kod promocyjny"].requires_promo_code is True
    assert options["Brak rabatu"].requires_promo_code is False

    invalid = policy.create("Kod promocyjny", "ZLYKOD")
    assert invalid.is_valid is False
    assert "Błędny kod promocyjny" in invalid.message
    assert invalid.discount.calculate_discount(Money.from_str("100.00")) == Money.zero()


def test_configurator_uses_injected_addon_options():
    configurator = ConfigurableOrderItemConfigurator(
        (AddonOption("Ser cheddar", lambda item: CheeseAddOn(item)),)
    )

    configured = configurator.configure(make_product(), ("Ser cheddar",))

    assert configurator.get_addon_names() == ("Ser cheddar",)
    assert configured.get_price() == Money.from_str("36.00")


def test_application_services_are_wired(tmp_path):
    services = create_application_services(tmp_path / "order_history.txt")

    assert services.menu.get_categories()
    assert services.discount_policy.get_options()
    assert services.order_configurator.get_addon_names()
    assert services.history_observer.source_description() == str(tmp_path / "order_history.txt")


def test_application_services_creates_order_with_shared_clock(tmp_path):
    history_file = tmp_path / "order_history.txt"
    services = create_application_services(history_file, create_clock("2026-05-20T12:00:00"))

    order = services.new_order()
    order.add_item(make_product())
    order.place("ORD-SERVICES")

    assert order.placed_at == datetime(2026, 5, 20, 12, 0)
    content = history_file.read_text(encoding="utf-8")
    assert "[2026-05-20 12:00:00] EVENT: ITEM_ADDED" in content
