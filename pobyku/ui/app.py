import sys
from html import escape
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pobyku.domain.interfaces import (
    DiscountPolicy,
    HistoryObserverPort,
    KitchenObserverPort,
    MenuCatalog,
    MenuItemView,
    OrderItemConfigurator,
    OrderItemView,
    OrderPort,
)
from pobyku.domain.services import ApplicationServices, create_application_services


MAX_ADDON_QUANTITY = 10


def initialize_services() -> None:
    if "app_services" not in st.session_state:
        app_services = create_application_services(ROOT / "order_history.txt")
        st.session_state.app_services = app_services
        st.session_state.order = app_services.new_order()
        st.session_state.order_counter = 1
        st.session_state.selected_item_id = None
        st.session_state.addon_quantities = {}
        st.session_state.promo_code = ""
        st.session_state.promo_code_input = ""
        st.session_state.last_order_message = ""


def services() -> ApplicationServices:
    return st.session_state.app_services


def menu() -> MenuCatalog:
    return services().menu


def configurator() -> OrderItemConfigurator:
    return services().order_configurator


def discount_policy() -> DiscountPolicy:
    return services().discount_policy


def history_observer() -> HistoryObserverPort:
    return services().history_observer


def kitchen_observer() -> KitchenObserverPort:
    return services().kitchen_observer


def current_order() -> OrderPort:
    return st.session_state.order


def reset_order() -> None:
    st.session_state.order = services().new_order()
    st.session_state.promo_code = ""
    st.session_state.promo_code_input = ""
    clear_addon_selection()


def clear_addon_selection() -> None:
    st.session_state.selected_item_id = None
    st.session_state.addon_quantities = {}


def addon_quantities() -> dict[str, int]:
    return dict(st.session_state.get("addon_quantities", {}))


def select_item_for_addons(item_id: str) -> None:
    st.session_state.selected_item_id = item_id
    st.session_state.addon_quantities = {}


def add_item_directly(item: MenuItemView) -> None:
    current_order().add_item(configurator().configure(item, ()))


def add_configured_item(configured_item: OrderItemView) -> None:
    current_order().add_item(configured_item)
    clear_addon_selection()


def cancel_configuration() -> None:
    clear_addon_selection()


def place_order(order_id: str) -> None:
    order = current_order()
    order.place(order_id)
    placed_at = order.placed_at
    st.session_state.order_counter += 1
    st.session_state.last_order_message = (
        f"Zamówienie {order_id} złożone o {placed_at.strftime('%Y-%m-%d %H:%M:%S')}."
    )
    reset_order()


def selected_addon_names() -> list[str]:
    quantities = addon_quantities()
    return [
        name
        for name, quantity in quantities.items()
        for _ in range(max(0, quantity))
    ]


def change_addon_quantity(name: str, delta: int) -> None:
    quantities = addon_quantities()
    quantity = max(0, min(MAX_ADDON_QUANTITY, quantities.get(name, 0) + delta))
    if quantity:
        quantities[name] = quantity
    else:
        quantities.pop(name, None)
    st.session_state.addon_quantities = quantities


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .menu-card {padding:0.4rem 0 1rem 0; margin-bottom:0.8rem; border-bottom:1px solid #e6e6e6;}
        .menu-name {font-weight:700; font-size:1.1rem;}
        .menu-desc {color:#666; font-size:0.9rem; min-height:2.4em; margin:0.35rem 0;}
        .menu-price {font-weight:700; color:#b22222; margin:0.35rem 0 0.6rem 0;}
        .addon-row {display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:0.35rem 0; margin-bottom:0.35rem; border-bottom:1px solid #f0f0f0;}
        .addon-name {font-weight:600;}
        .addon-quantity {min-width:2.5rem; text-align:center; font-weight:700; font-size:1.1rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_menu_tiles() -> None:
    catalog = menu()
    selected_category = st.radio("Kategoria", catalog.get_categories(), horizontal=True)
    items = catalog.get_items_by_category(selected_category)
    st.markdown("### Wybierz produkt")
    st.caption("Dania główne mają wybór dodatków; pozostałe produkty dodajesz od razu do zamówienia.")
    columns = st.columns(3)
    for idx, item in enumerate(items):
        with columns[idx % 3]:
            st.markdown(
                f"""
                <div class="menu-card">
                    <div class="menu-name">{escape(item.name)}</div>
                    <div class="menu-desc">{escape(item.description)}</div>
                    <div class="menu-price">{escape(item.price.format_pln())}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if configurator().supports_addons(item):
                st.button(
                    "Wybierz i dodaj dodatki",
                    key=f"pick_{item.id}",
                    use_container_width=True,
                    on_click=select_item_for_addons,
                    args=(item.id,),
                )
            else:
                st.button(
                    "Dodaj do zamówienia",
                    key=f"add_{item.id}",
                    use_container_width=True,
                    on_click=add_item_directly,
                    args=(item,),
                )


def render_addon_row(select_item: MenuItemView, addon_name: str, index: int) -> None:
    quantities = addon_quantities()
    quantity = quantities.get(addon_name, 0)
    name_col, minus_col, quantity_col, plus_col = st.columns([5, 1, 1, 1])
    with name_col:
        st.markdown(f'<div class="addon-name">{escape(addon_name)}</div>', unsafe_allow_html=True)
    with minus_col:
        st.button(
            "−",
            key=f"addon_minus_{select_item.id}_{index}",
            disabled=quantity == 0,
            use_container_width=True,
            on_click=change_addon_quantity,
            args=(addon_name, -1),
        )
    with quantity_col:
        st.markdown(f'<div class="addon-quantity">{quantity}</div>', unsafe_allow_html=True)
    with plus_col:
        st.button(
            "+",
            key=f"addon_plus_{select_item.id}_{index}",
            disabled=quantity >= MAX_ADDON_QUANTITY,
            use_container_width=True,
            on_click=change_addon_quantity,
            args=(addon_name, 1),
        )


def render_configurator() -> None:
    selected_item_id = st.session_state.get("selected_item_id")
    if not selected_item_id:
        st.info("Kliknij kafelek produktu, aby wybrać dodatki.")
        return
    try:
        selected_item = menu().get_item_by_id(selected_item_id)
    except KeyError:
        clear_addon_selection()
        st.rerun()
        return
    if not configurator().supports_addons(selected_item):
        clear_addon_selection()
        st.rerun()
        return

    st.markdown("### Wybierz dodatki")
    st.markdown(f"**{escape(selected_item.name)}**")
    st.write(selected_item.description)
    st.write(f"Cena bazowa: {selected_item.price.format_pln()}")
    st.button(
        "← Wróć do menu",
        key="back_to_menu",
        use_container_width=True,
        on_click=cancel_configuration,
    )

    st.divider()
    st.markdown("#### Dodatki")
    st.caption(f"Każdy dodatek można dodać maksymalnie {MAX_ADDON_QUANTITY} razy.")
    for idx, addon_name in enumerate(configurator().get_addon_names()):
        render_addon_row(selected_item, addon_name, idx)

    configured_item = configurator().configure(selected_item, selected_addon_names())
    st.success(f"Cena z dodatkami: **{configured_item.get_price().format_pln()}**")
    st.write(f"Skład: {configured_item.get_name()}")

    c1, c2 = st.columns(2)
    with c1:
        st.button(
            "Dodaj do zamówienia",
            key="add_configured_item",
            type="primary",
            use_container_width=True,
            on_click=add_configured_item,
            args=(configured_item,),
        )
    with c2:
        st.button(
            "Anuluj",
            key="cancel_addons",
            use_container_width=True,
            on_click=cancel_configuration,
        )


def render_cart() -> None:
    st.subheader("Koszyk / zamówienie")
    message = st.session_state.pop("last_order_message", "")
    if message:
        st.success(message)
    order = current_order()
    entries = order.get_entries()
    if not entries:
        st.info("Koszyk jest pusty.")
        return
    for idx, entry in enumerate(entries):
        column_item, column_action = st.columns([4, 1])
        with column_item:
            st.write(f"{entry.item.get_name()} — {entry.item.get_price().format_pln()}")
        with column_action:
            if st.button("Usuń", key=f"remove_{idx}", disabled=order.is_placed):
                order.remove_item_at(idx)
                st.rerun()


def render_discount_and_checkout() -> None:
    order = current_order()
    st.divider()
    st.subheader("Rabat")
    options = {option.name: option for option in discount_policy().get_options()}
    selected_option_name = st.radio("Wybierz rabat", list(options), key="discount_option")
    selected_option = options[selected_option_name]
    promo_code = (
        st.text_input(
            "Kod promocyjny",
            key="promo_code_input",
            placeholder="Np. POBYKU10",
        )
        if selected_option.requires_promo_code
        else ""
    )
    st.session_state.promo_code = promo_code

    selection = discount_policy().create(selected_option.name, promo_code)
    if selection.message:
        st.warning(selection.message)
    if selection.discount.description() != order.get_discount().description():
        order.set_discount(selection.discount)

    st.write(f"Aktywny rabat: **{order.get_discount().description()}**")
    st.write(f"Wartość koszyka: **{order.get_total().format_pln()}**")
    st.write(f"Kwota rabatu: **{order.get_discount_amount().format_pln()}**")
    st.markdown(f"### Do zapłaty: {order.get_payable_total().format_pln()}")

    can_place = not order.is_empty() and not order.is_placed
    st.button(
        "Złóż zamówienie",
        type="primary",
        disabled=not can_place,
        use_container_width=True,
        on_click=place_order,
        args=(f"ORD-{st.session_state.order_counter:04d}",),
    )
    if not can_place and order.is_empty():
        st.caption("Dodaj pozycję, aby złożyć zamówienie.")


def render_observers() -> None:
    st.divider()
    kitchen_column, history_column = st.columns(2, gap="large")
    with kitchen_column:
        st.subheader("Ekran kuchni (Obserwator)")
        pending = kitchen_observer().get_pending_orders()
        if not pending:
            st.info("Brak zamówień do przygotowania.")
        else:
            item = pending[-1]
            st.markdown(f"**{item.order_id}** ({item.placed_at}) - {item.status}")
            for line in item.items:
                st.write(f"- {line}")
            st.write(f"Do zapłaty: {item.payable}")
    with history_column:
        st.subheader("Historia zamówień (Obserwator)")
        st.caption(f"Źródło: {history_observer().source_description()}")
        content = history_observer().read_content()
        st.text_area("Ostatnie wpisy", content[-4000:], height=260) if content else st.info("Plik historii jest pusty.")


def main() -> None:
    st.set_page_config(page_title="poByku - Kiosk", layout="wide")
    initialize_services()
    inject_styles()
    st.title("Burgerownia poByku")
    st.caption("Kiosk samoobsługowy: wybierz produkt, dostosuj dodatki, złóż zamówienie")

    left, right = st.columns([2, 1], gap="large")
    with left:
        if st.session_state.get("selected_item_id"):
            render_configurator()
        else:
            render_menu_tiles()
    with right:
        render_cart()
        render_discount_and_checkout()
    render_observers()


if __name__ == "__main__":
    main()
