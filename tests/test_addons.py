from pobyku.domain.addons import AVAILABLE_ADDONS, BaconAddOn, CheeseAddOn, JalapenoAddOn
from pobyku.domain.interfaces import AddonOption
from pobyku.domain.menu_factory import MenuItemFactory
from pobyku.domain.money import Money
from pobyku.domain.order_configurator import ConfigurableOrderItemConfigurator
from pobyku.domain.order_item import MenuProduct


def make_burger():
    item = MenuItemFactory().create("b1", "Klasyk poByku", "Burgery", "32.00")
    return MenuProduct(item)


def test_single_addon_changes_price_and_name():
    burger = make_burger()
    with_cheese = CheeseAddOn(burger)
    assert with_cheese.get_price() == Money.from_str("36.00")
    assert "ser cheddar" in with_cheese.get_name()


def test_multiple_addons_stack_prices():
    burger = make_burger()
    configured = JalapenoAddOn(BaconAddOn(CheeseAddOn(burger)))
    assert configured.get_price() == Money.from_str("44.00")
    assert configured.get_name().startswith("Klasyk poByku")
    assert "+ ser cheddar" in configured.get_name()
    assert "+ bekon" in configured.get_name()
    assert "+ jalapeño" in configured.get_name()


def test_configurator_can_apply_same_addon_more_than_once():
    base_item = MenuItemFactory().create("b1", "Klasyk poByku", "Burgery", "32.00")
    configurator = ConfigurableOrderItemConfigurator(
        (AddonOption("Ser cheddar", CheeseAddOn),)
    )

    configured = configurator.configure(base_item, ("Ser cheddar", "Ser cheddar"))

    assert configured.get_price() == Money.from_str("40.00")
    assert configured.get_name() == "Klasyk poByku + 2x ser cheddar"


def test_addon_catalog_uses_decorator_metadata():
    option = AVAILABLE_ADDONS[0]

    assert option.name == f"{CheeseAddOn.label.capitalize()} (+{CheeseAddOn.price_delta.format_pln()})"
    assert option.decorate is CheeseAddOn
