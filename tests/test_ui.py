from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "pobyku" / "ui" / "app.py"


def run_app() -> AppTest:
    app = AppTest.from_file(str(APP_PATH), default_timeout=10)
    return app.run()


def test_main_dish_opens_addon_menu():
    app = run_app()

    app.button(key="pick_burger_klasyk").click().run()

    assert app.session_state["selected_item_id"] == "burger_klasyk"
    assert app.button(key="addon_plus_burger_klasyk_0")


def test_side_dish_is_added_directly_without_addon_menu():
    app = run_app()

    app.radio[0].set_value("Dodatki").run()
    app.button(key="add_side_frytki").click().run()

    button_keys = [button.key for button in app.button]
    assert app.session_state["selected_item_id"] is None
    assert "addon_plus_side_frytki_0" not in button_keys
    entries = app.session_state["order"].get_entries()
    assert len(entries) == 1
    assert entries[0].item.get_name() == "Frytki belgijskie grubo cięte"


def test_drink_is_added_directly_without_addon_menu():
    app = run_app()

    app.radio[0].set_value("Napoje").run()
    app.button(key="add_drink_cola").click().run()

    button_keys = [button.key for button in app.button]
    assert app.session_state["selected_item_id"] is None
    assert "addon_plus_drink_cola_0" not in button_keys
    entries = app.session_state["order"].get_entries()
    assert len(entries) == 1
    assert entries[0].item.get_name() == "Cola rzemieślnicza (330 ml)"


def test_sauce_is_added_directly_without_addon_menu():
    app = run_app()

    app.radio[0].set_value("Sosy").run()
    app.button(key="add_sauce_byk").click().run()

    button_keys = [button.key for button in app.button]
    assert app.session_state["selected_item_id"] is None
    assert "addon_plus_sauce_byk_0" not in button_keys
    entries = app.session_state["order"].get_entries()
    assert len(entries) == 1
    assert entries[0].item.get_name() == "Sos Byk (50 ml)"


def test_repeated_addon_is_grouped_in_cart_item_name():
    app = run_app()

    app.button(key="pick_burger_klasyk").click().run()
    app.button(key="addon_plus_burger_klasyk_0").click().run()
    app.button(key="addon_plus_burger_klasyk_0").click().run()
    app.button(key="add_configured_item").click().run()

    entries = app.session_state["order"].get_entries()
    assert len(entries) == 1
    assert entries[0].item.get_name() == "Klasyk poByku + 2x ser cheddar"


def test_promo_code_survives_adding_side_dish():
    app = run_app()

    app.radio(key="discount_option").set_value("Kod promocyjny").run()
    app.text_input(key="promo_code_input").input("POBYKU10").run()
    app.radio[0].set_value("Dodatki").run()
    app.button(key="add_side_frytki").click().run()

    assert app.session_state["promo_code_input"] == "POBYKU10"
    assert app.session_state["promo_code"] == "POBYKU10"
    assert app.session_state["order"].get_discount().description() == "Kod POBYKU10 -10%"


def test_promo_code_survives_addon_configuration():
    app = run_app()

    app.radio(key="discount_option").set_value("Kod promocyjny").run()
    app.text_input(key="promo_code_input").input("POBYKU10").run()
    app.button(key="pick_burger_klasyk").click().run()
    app.button(key="addon_plus_burger_klasyk_0").click().run()
    app.button(key="add_configured_item").click().run()

    assert app.session_state["promo_code_input"] == "POBYKU10"
    assert app.session_state["promo_code"] == "POBYKU10"
    assert app.session_state["order"].get_discount().description() == "Kod POBYKU10 -10%"


def test_place_order_clears_promo_code_without_widget_state_error():
    app = run_app()

    app.radio[0].set_value("Dodatki").run()
    app.button(key="add_side_frytki").click().run()
    app.radio(key="discount_option").set_value("Kod promocyjny").run()
    app.text_input(key="promo_code_input").input("POBYKU10").run()
    place_order = next(button for button in app.button if button.label == "Złóż zamówienie")
    place_order.click().run()

    assert not app.exception
    assert app.session_state["promo_code_input"] == ""
    assert app.session_state["promo_code"] == ""
    assert app.session_state["order_counter"] == 2
    assert app.session_state["order"].is_empty()
    assert any("Zamówienie ORD-0001" in message.value for message in app.success)
