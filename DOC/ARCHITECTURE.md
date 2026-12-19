# Architektura - poByku

poByku to system zamówień dla kiosku w restauracji z burgerami. Jest napisany w Pythonie. Interfejs użytkownika to aplikacja webowa Streamlit (tekstowe kafelki produktów w stylu kiosku), a logika biznesowa znajduje się w osobnym pakiecie domenowym, który nie zależy od interfejsu.

## 1. Przegląd

Projekt składa się z trzech części:

| Część | Lokalizacja | Odpowiedzialność |
|-------|-------------|------------------|
| Domena | `pobyku/domain/` | Menu, ceny, dodatki, rabaty, zamówienie, obserwatorzy oraz abstrakcje (interfejsy) |
| UI | `pobyku/ui/app.py` | Kiosk Streamlit: tekstowe kafelki menu, ekran dodatków tylko dla dań głównych, koszyk, rabat, złożenie zamówienia, widoki obserwatorów |
| Testy | `tests/` | Testy pytest dla warstwy domenowej, składania zależności i ścieżek UI |

Zależności między częściami:

```
pobyku/ui/app.py  --->  pobyku/domain/services.py  --->  pobyku/domain/*
       (UI)                  (punkt składania)             (logika biznesowa)
         \---------------------------------------------->  pobyku/domain/interfaces.py
```

UI komunikuje się z domeną przez `ApplicationServices` oraz abstrakcje z `interfaces.py`. Domena nie importuje Streamlit ani niczego z `pobyku.ui`.

## 2. Struktura projektu

```
Projekt--OOP2/
├── README.md
├── requirements.txt
├── DOC/
│   ├── ARCHITECTURE.md
│   ├── CHANGELOG.md
│   └── WORK_PLAN.md
├── pobyku/
│   ├── __init__.py
│   ├── domain/
│   │   ├── __init__.py             # Publiczne API domeny (reeksporty)
│   │   ├── interfaces.py           # ABC, Protocol, widoki, OrderEvent
│   │   ├── money.py                # Money (Decimal, PLN)
│   │   ├── clock.py                # Clock, SystemClock, FixedClock
│   │   ├── menu_item.py            # MenuItem (id, name, category, price, opis)
│   │   ├── menu_factory.py         # MenuItemFactory - walidacja danych menu
│   │   ├── menu_repository.py      # DefaultMenuRepository - dane menu
│   │   ├── menu.py                 # Menu - zapytania do katalogu
│   │   ├── order_item.py           # MenuProduct; OrderItem w interfaces.py
│   │   ├── addons.py               # Dekorator dodatków + katalog AddonOption
│   │   ├── discounts.py            # Konkretne strategie rabatów
│   │   ├── discount_policy.py      # PromoCodeTerms + ConfigurableDiscountPolicy
│   │   ├── order_configurator.py   # ConfigurableOrderItemConfigurator
│   │   ├── cart.py                 # Cart i CartEntry
│   │   ├── order_entries.py        # InMemoryOrderEntries, OrderEntry
│   │   ├── order_pricing.py        # DefaultOrderPricing
│   │   ├── order_events.py         # ObserverOrderEvents
│   │   ├── order.py                # Order - orkiestracja zamówienia
│   │   ├── observers.py            # OrderHistoryObserver, KitchenScreenObserver
│   │   └── services.py             # Composition root (fabryki i ApplicationServices)
│   └── ui/
│       ├── __init__.py
│       └── app.py                  # Aplikacja Streamlit (kiosk)
└── tests/
    ├── conftest.py
    ├── test_addons.py
    ├── test_architecture.py
    ├── test_cart.py
    ├── test_discounts.py
    ├── test_menu.py
    ├── test_menu_factory.py
    ├── test_observers.py
    ├── test_order.py
    └── test_ui.py
```

## 3. Warstwy i komponenty

### 3.1 Obiekty wartości

**`Money`** to zamrożony dataclass z polem `amount: Decimal`, operacjami `+`, `-`, `*`, `<` oraz `format_pln()`. Użycie `Decimal` eliminuje błędy zaokrągleń zmiennoprzecinkowych.

**`MenuItem`** to zamrożony dataclass z polami `id`, `name`, `category`, `price`, `description` i opcjonalnym `image_url`. UI wyświetla tekst: nazwę, opis i cenę; pole `image_url` pozostaje w danych na przyszłość, ale nie jest używane do renderowania.

**`OrderSnapshot`** to zamrożony dataclass z `interfaces.py` zawierający niezmienny obraz zamówienia przekazywany obserwatorom (id, data, pozycje, kwoty, nazwa rabatu, stan złożenia).

### 3.2 Abstrakcje

`interfaces.py` definiuje porty domeny. Wyższe warstwy zależą od nich, a nie od konkretnych klas:

| Interfejs | Odpowiedzialność | Implementacja |
|-----------|------------------|---------------|
| `MenuItemCreator` | Tworzenie i walidacja pozycji menu | `MenuItemFactory` |
| `MenuRepository` | Źródło danych menu | `DefaultMenuRepository` |
| `MenuCatalog` | Zapytania do katalogu | `Menu` |
| `ShoppingCart` | Koszyk | `Cart` |
| `Clock` | Aktualny czas | `SystemClock`, `FixedClock` |
| `PriceView`, `MenuItemView`, `OrderItemView` | Widoki tylko do odczytu: nazwa, opis, kategoria, cena | `MenuItem`, `MenuProduct`, dekoratory |
| `OrderItem` | Kontrakt pozycji z dodatkami | `MenuProduct`, dekoratory |
| `DiscountStrategy` | Naliczanie rabatu i opis | 4 konkretne strategie |
| `DiscountPolicy` | Lista opcji i tworzenie rabatu | `ConfigurableDiscountPolicy` |
| `PromoCodeTerms` | Konfiguracja kodu promocyjnego | katalog w `discount_policy.py` |
| `OrderEntryStore` | Przechowywanie pozycji zamówienia | `InMemoryOrderEntries` |
| `OrderPricing` | Rabat, kwota rabatu i do zapłaty | `DefaultOrderPricing` |
| `OrderEventPublisher` | Rejestr obserwatorów i powiadomienia | `ObserverOrderEvents` |
| `OrderEvent` | Nazwy zdarzeń domeny jako enum | `Order` |
| `OrderPort` | Operacje na zamówieniu | `Order` |
| `OrderItemConfigurator` | Konfiguracja dodatków | `ConfigurableOrderItemConfigurator` |
| `OrderObserver` | Odbieranie zdarzeń domeny | `OrderHistoryObserver`, `KitchenScreenObserver` |
| `CartEntryView`, `OrderEntryView` | Tylko do odczytu: pozycja | `CartEntry`, `OrderEntry` |
| `HistoryObserverPort`, `KitchenObserverPort`, `KitchenOrderView` | Widoki dla UI bez szczegółów pliku | konkretni obserwatorzy |

Dodatkowo `AddonOption`, `DiscountOptionView` i `DiscountSelection` przenoszą metadane opcji między politykami a UI bez używania stringowych warunków w warstwie prezentacji. UI zależy od widoków i portów z `interfaces.py`, nie od konkretnych klas domeny.

### 3.3 Menu i koszyk

- `MenuItemFactory` waliduje dane wejściowe i zamienia cenę tekstową na `Money`.
- `DefaultMenuRepository` dostarcza 14 pozycji w 4 kategoriach; każda ma opis używany w tekstowym kiosku.
- `Menu` przyjmuje `MenuRepository`, zachowuje kolejność kategorii i wyszukuje pozycje po id.
- `CartEntry` i `OrderEntry` są zamrożonymi dataclassami opakowującymi `OrderItem`.
- `Cart` i `Order` przechowują tylko `OrderItem`; `MenuItem` jest adaptowany do `MenuProduct` przez konfigurator lub warstwę składania.

### 3.4 Dodatki (Dekorator)

`OrderItem` definiuje kontrakt pozycji w `interfaces.py`. `MenuProduct` jest bazową implementacją. `OrderItemDecorator` deleguje nazwę i cenę do opakowanej pozycji. `PricedAddOn` przechowuje `label` i `price_delta` jako jedyne źródło danych dodatku; konkretne klasy ustawiają tylko te pola. Dzięki temu dodatki można łączyć bez tworzenia klas dla każdej kombinacji.

Katalog dodatków to `tuple[AddonOption, ...]` tworzony z metadanych klas dekoratorów. `AddonOption` zawiera nazwę wyświetlaną w UI oraz funkcję dekorującą. `ConfigurableOrderItemConfigurator` zna tylko ten katalog, więc dodanie dodatku nie wymaga duplikowania ceny ani nazwy w UI i nie wymaga zmian `Order`. Lista wybranych nazw może zawierać powtórzenia — każde wystąpienie nakłada kolejną instancję dekoratora (i cenę), ale nazwa pozycji grupuje je jako `2x dodatek`. `supports_addons()` ogranicza konfigurację do wskazanych kategorii (domyślnie `Burgery`).

### 3.5 Rabaty (Strategia + polityka)

`DiscountStrategy` definiuje `calculate_discount(total)`, `description()`, a opcjonalnie `is_valid()` i `validation_message()`. Konkretne strategie to `NoDiscount`, `StudentDiscount`, `TeacherDiscount` i `PromoCodeDiscount`. Kody, rabaty i opisy promocji są dostarczane jako `PromoCodeTerms` przez `ConfigurableDiscountPolicy`; `PromoCodeDiscount` nie zawiera własnej tabeli kodów.

`ConfigurableDiscountPolicy` przechowuje `DiscountOption` z nazwą, informacją `requires_promo_code` i fabryką strategii. Zwraca `DiscountOptionView` do UI oraz `DiscountSelection` z wynikiem walidacji. UI nie sprawdza już nazw opcji ani prefiksów opisu.

`DefaultOrderPricing` wywołuje strategię polimorficznie i ogranicza rabat do przedziału `[0, total]`. `Order` nie zawiera warunków zależnych od typu rabatu.

### 3.6 Zamówienie i obserwatorzy

`Order` orkiestruje proces złożenia zamówienia, ale nie implementuje szczegółów:

- `OrderEntryStore` przechowuje pozycje i liczy sumę.
- `OrderPricing` nalicza rabat i kwotę do zapłaty.
- `OrderEventPublisher` zarządza obserwatorami i wysyła `OrderSnapshot`.
- `Clock` dostarcza czas złożenia, gdy UI nie poda jawnej daty.

Po złożeniu zamówienia modyfikacje są blokowane (`RuntimeError`), a puste zamówienie nie może być złożone (`ValueError`). Zdarzenia są zdefiniowane w enumie `OrderEvent`: `ITEM_ADDED`, `ITEM_REMOVED`, `DISCOUNT_CHANGED`, `ORDER_PLACED`.

`OrderHistoryObserver` dopisuje snapshoty do pliku, czas pobiera ze wstrzykniętego `Clock`, a UI otrzymuje opis źródła przez `source_description()` zamiast ścieżki `Path`. `KitchenScreenObserver` przechowuje złożone zamówienia w niezmiennych obiektach `KitchenOrder` i udostępnia je UI przez `KitchenObserverPort`.

### 3.7 Punkt składania

`services.py` jest jedynym composition rootem. Tworzy konkretne implementacje i wstrzykuje je przez konstruktory:

```
create_default_item_creator()      -> MenuItemFactory
create_default_menu_repository()   -> DefaultMenuRepository
create_default_catalog()           -> Menu
create_cart()                      -> Cart
create_default_discount_policy()   -> ConfigurableDiscountPolicy
create_default_order_item_configurator() -> ConfigurableOrderItemConfigurator
create_clock()                     -> SystemClock lub FixedClock w testach
create_default_observers(clock)    -> OrderHistoryObserver + KitchenScreenObserver
create_order()                     -> Order(InMemoryOrderEntries, DefaultOrderPricing,
                                            ObserverOrderEvents, Clock)
create_application_services()      -> ApplicationServices dla UI
ApplicationServices.new_order()    -> nowe Order z tym samym zestawem obserwatorów i zegarem
```

Funkcje przyjmują opcjonalne implementacje, więc testy mogą podać własną strategię, zegar albo obserwatorów. `ApplicationServices` przechowuje zależności sesyjne, a UI nie komponuje `Order` ręcznie. `domain/__init__.py` reeksportuje publiczne API pakietu, w tym nowe widoki, `OrderItem`, `OrderEvent` i `PromoCodeTerms`.

## 4. Interfejs użytkownika

`pobyku/ui/app.py` działa jak kiosk samoobsługowy.

1. `initialize_services()` tworzy raz na sesję `ApplicationServices`; nowe `Order` z obserwatorami dostarcza `new_order()`.
2. **Menu kafelkowe:** tylko tekst — nazwa, opis składu bazowego i cena; kafelki nie zawierają zdjęć, białych wstawek ani obramowań.
3. **Ścieżka produktu:** dania główne (`Burgery`) otwierają osobny ekran dodatków z przyciskami `−`/`+` (od 0 do `MAX_ADDON_QUANTITY`). Pozostałe kategorie (`Dodatki`, `Napoje`, `Sosy`) są dodawane bezpośrednio do zamówienia jako `MenuProduct`.
4. **Podgląd ceny:** `OrderItemConfigurator.configure()` otrzymuje listę nazw z powtórzeniami i nakłada dekoratory w kolejności wyboru; UI pokazuje aktualną cenę i skład zgrupowany jako `2x dodatek`.
5. **Koszyk i rabat:** opcje rabatu pochodzą z `DiscountPolicy`; pole kodu promocyjnego pojawia się tylko wtedy, gdy opcja tego wymaga, i zachowuje wartość po dodaniu produktu.
6. **Złożenie zamówienia:** przycisk używa callbacku `on_click`; `place_order()` wywołuje `Order.place(order_id)`, pobiera czas z wstrzykniętego `Clock`, powiadamia obserwatorów i tworzy nowe puste zamówienie bez modyfikowania stanu aktywnego widgetu.
7. **Efekty obserwatorów:** ekran kuchni i historia zapisana w pliku są widoczne w UI; opis źródła historii pochodzi z portu, nie ze ścieżki pliku.

UI nie zna klas `StudentDiscount`, `PromoCodeDiscount`, `CheeseAddOn`, `MenuProduct` ani `Order`. Korzysta z portów/widoków z `interfaces.py` i danych dostarczonych przez `services.py`.

## 5. Przepływ danych

```
kliknięcie kafelka produktu
  -> selected_item_id w session_state i przejście do ekranu dodatków
  -> przyciski +/- aktualizują addon_quantities w session_state
  -> selected_addon_names() powtarza nazwę tyle razy, ile wynosi licznik
  -> OrderItemConfigurator.configure() zwraca OrderItem z dekoratorami
  -> order.add_item(configured_item)
  -> OrderEventPublisher.notify() wysyła OrderSnapshot do obserwatorów

wybór rabatu
  -> DiscountPolicy.get_options() zwraca DiscountOptionView
  -> kod z promo_code_input w session_state jest zachowany przy dodawaniu produktu
  -> DiscountPolicy.create(name, promo_code) zwraca DiscountSelection
  -> Order.set_discount(selection.discount)
  -> UI pokazuje komunikat walidacji z selection.message, jeśli wystąpił
```

## 6. Testy

Testy używają pytest i obejmują domenę oraz składanie zależności.

| Plik | Co sprawdza |
|------|-------------|
| `test_menu_factory.py` | Tworzenie pozycji; odrzucenie ceny ujemnej i pustej nazwy |
| `test_menu.py` | Kategorie, pozycje katalogu, filtrowanie i własne repozytorium |
| `test_cart.py` | Dodawanie/usuwanie, suma, dokładność `Decimal`, błędny indeks |
| `test_addons.py` | Dekorator: pojedynczy dodatek, łączenie kilku, powtórzenia tego samego dodatku i katalog z metadanych dekoratorów |
| `test_discounts.py` | Strategie rabatów, poprawny i błędny kod oraz wstrzyknięta tabela `PromoCodeTerms` |
| `test_order.py` | Suma/rabat/do zapłaty, złożenie, blokada zmian, pusty koszyk |
| `test_observers.py` | Powiadamianie, zapis historii ze wstrzykniętym `Clock` i ekran kuchni |
| `test_architecture.py` | Wstrzyknięty zegar, polityka rabatowa, konfigurator, `ApplicationServices` i nowe zamówienie ze współdzielonym zegarem |
| `test_ui.py` | Ścieżki kiosku: danie główne z dodatkami, pozostałe produkty bez ekranu dodatków, grupowanie nazw powtórzeń i trwałość kodu promocyjnego |

`conftest.py` dodaje katalog główny projektu do `sys.path`. Łącznie: 39 testów.

Uruchomienie:

```bash
pytest
```

## 7. Decyzje projektowe i SOLID

- **SRP:** `Order` tylko orkiestruje; sumę, rabaty, zdarzenia i czas obsługują osobne kolaboratory, a konfiguracja promocji i dodatków jest oddzielona od ich logiki.
- **OCP:** nowe rabaty dodaje się w katalogu `DiscountOption`, nowe kody przez `PromoCodeTerms`, a nowe dodatki przez klasę z `label`/`price_delta`; nie wymaga to zmian `Order` i UI.
- **LSP:** konkretne klasy implementują porty/widoki i mogą być podstawione w testach bez zmiany kodu wywołującego.
- **ISP:** UI zależy od małych widoków (`*View`, `*Port`); `HistoryObserverPort` nie ujawnia `Path`, a `OrderItem` jest osobnym kontraktem zamiast metody `name` w strategiach.
- **DIP:** UI i wyższe warstwy domeny zależą od abstrakcji z `interfaces.py`; konkrety tworzy wyłącznie `services.py`, które dostarcza `ApplicationServices.new_order()`.
- **Domena bez zależności od UI**, dzięki czemu logikę testuje się bez uruchamiania Streamlit.
- **`Decimal` i `Money`** zapewniają dokładne kwoty.
- **Niezmienne snapshoty i wpisy** (`frozen=True`) zapobiegają przypadkowej modyfikacji historii zdarzeń.
- **Stan per sesja w Streamlit** (`st.session_state`) izoluje koszyk każdego użytkownika.

## 8. Znane ograniczenia

- Menu jest zapisane w kodzie w `menu_repository.py`.
- Zamówienia i ekran kuchni istnieją w pamięci sesji; historia zdarzeń jest dopisywana do pliku `order_history.txt`, który jest artefaktem runtime i powinien być wykluczony z repozytorium.
- Koszyk nie ma ilości ani edycji pozycji; pozycje usuwa się po indeksie.
- `sys.path` jest modyfikowany w `app.py` i `conftest.py` (brak pakietowania przez `pyproject.toml`).
- Automatyczne testy UI sprawdzają ścieżki kiosku przez `AppTest`, ale nie obejmują weryfikacji wizualnej CSS.
