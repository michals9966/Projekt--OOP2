# Architektura - poByku

poByku to prosty system zamówień dla kiosku w restauracji z burgerami. Jest napisany w Pythonie. Interfejs użytkownika to aplikacja webowa Streamlit, a logika biznesowa znajduje się w osobnym pakiecie domenowym, który nie zależy od interfejsu.

## 1. Przegląd

Projekt składa się z trzech części:

| Część | Lokalizacja | Odpowiedzialność |
|-------|-------------|------------------|
| Domena | `pobyku/domain/` | Menu, ceny, koszyk oraz abstrakcje (interfejsy) między nimi |
| UI | `pobyku/ui/app.py` | Strona Streamlit, która pokazuje menu i koszyk oraz obsługuje kliknięcia przycisków |
| Testy | `tests/` | Testy pytest dla warstwy domenowej |

Zależności między częściami:

```
pobyku/ui/app.py  --->  pobyku/domain/services.py  --->  pobyku/domain/*
        (UI)               (punkt składania)             (logika biznesowa)
```

UI komunikuje się z domeną tylko przez funkcje z `services` oraz przez abstrakcyjne interfejsy. Domena nie importuje Streamlit ani niczego z `pobyku.ui`.

## 2. Struktura projektu

```
Projekt--OOP2/
├── README.md                  # Autorzy, instrukcja instalacji i uruchomienia
├── Sprawozdanie.pdf           # Sprawozdanie z etapu 2 (rozdziały 1-2)
├── requirements.txt           # streamlit>=1.30.0, pytest>=7.4.0
├── .gitignore                 # Cache Pythona, wyniki budowania i środowiska wirtualne
├── DOC/
│   ├── ARCHITECTURE.md        # Ten dokument
│   ├── CHANGELOG.md           # Historia commitów
│   └── WORK_PLAN.md           # Plan pracy zespołu
├── pobyku/
│   ├── __init__.py            # Pusty znacznik pakietu
│   ├── domain/
│   │   ├── __init__.py        # Publiczne API domeny (reeksporty)
│   │   ├── interfaces.py      # Klasy bazowe abstrakcyjne (ABC)
│   │   ├── money.py           # Obiekt wartości Money (Decimal, PLN)
│   │   ├── menu_item.py       # Obiekt wartości MenuItem
│   │   ├── menu_factory.py    # MenuItemFactory - waliduje i tworzy MenuItem
│   │   ├── menu_repository.py # DefaultMenuRepository - menu zapisane w kodzie
│   │   ├── menu.py            # Menu - zapytania do katalogu pozycji
│   │   ├── cart.py            # Cart i CartEntry - koszyk zakupów
│   │   └── services.py        # Funkcje fabryczne łączące obiekty
│   └── ui/
│       └── app.py             # Aplikacja Streamlit (punkt wejścia)
└── tests/
    ├── conftest.py            # Dodaje katalog główny projektu do sys.path
    ├── test_cart.py
    ├── test_menu.py
    └── test_menu_factory.py
```

## 3. Warstwy i komponenty

### 3.1 Obiekty wartości

**`Money`** (`money.py`) to zamrożona klasa dataclass z jednym polem `amount: Decimal`.

- `Money.from_str("32.00")` parsuje tekst i zaokrągla go do 2 miejsc po przecinku (ROUND_HALF_UP).
- `Money.zero()` zwraca `0.00`.
- `+`, `-` oraz `*` (przez liczbę całkowitą) zwracają nowe obiekty `Money`, zaokrąglone do 2 miejsc po przecinku.
- `<` porównuje kwoty.
- `format_pln()` zwraca tekst w postaci `32.00 zł`.

Użyto typu Decimal zamiast float, aby sumy cen były dokładne (na przykład `1.10 + 2.20 = 3.30`).

**`MenuItem`** (`menu_item.py`) to zamrożona klasa dataclass z polami `id`, `name`, `category` oraz `price: Money`.

### 3.2 Abstrakcje (interfejsy)

`interfaces.py` definiuje cztery abstrakcyjne klasy bazowe. Wyższe warstwy zależą od tych interfejsów, a nie od konkretnych klas:

| Interfejs | Metody | Implementacja |
|-----------|--------|---------------|
| `MenuItemCreator` | `create(item_id, name, category, price_pln)` | `MenuItemFactory` |
| `MenuRepository` | `get_items()` | `DefaultMenuRepository` |
| `MenuCatalog` | `get_categories()`, `get_items_by_category()`, `get_item_by_id()` | `Menu` |
| `ShoppingCart` | `add_item()`, `remove_item_at()`, `get_entries()`, `get_total()`, `is_empty()` | `Cart` |

To zasada odwrócenia zależności: UI i `Menu` zależą od interfejsu, więc inne źródło danych lub inną implementację koszyka można podłączyć bez zmiany tych klas.

### 3.3 Menu

- **`MenuItemFactory`** (`menu_factory.py`) waliduje dane wejściowe. Odrzuca puste id, nazwę lub kategorię oraz ujemną cenę. Zamienia tekst ceny na `Money`.
- **`DefaultMenuRepository`** (`menu_repository.py`) zawiera dane menu jako listę krotek zapisaną w kodzie (14 pozycji w 4 kategoriach: *Burgery*, *Dodatki*, *Napoje*, *Sosy*). Dla każdego wpisu wywołuje wstrzyknięty `MenuItemCreator`, więc każda pozycja przechodzi tę samą walidację.
- **`Menu`** (`menu.py`) przyjmuje w konstruktorze `MenuRepository` i kopiuje pozycje do pamięci. Zachowuje kolejność kategorii według pierwszego wystąpienia, filtruje pozycje według kategorii i wyszukuje je po id (przy nieznanym id zgłasza `KeyError`).

### 3.4 Koszyk

- **`CartEntry`** to zamrożona klasa dataclass opakowująca jedną `MenuItem`.
- **`Cart`** (`cart.py`) przechowuje listę wpisów.
  - `add_item` dodaje wpis na końcu. Wartość `None` powoduje `ValueError`.
  - `remove_item_at(index)` usuwa po pozycji. Nieprawidłowy indeks powoduje `IndexError`.
  - `get_entries()` zwraca kopię listy, więc wywołujący nie zmieni przypadkiem koszyka.
  - `get_total()` sumuje ceny za pomocą `Money`.

Koszyk nie ma ilości. Dodanie tej samej pozycji dwa razy tworzy dwa wpisy.

### 3.5 Punkt składania

`services.py` zawiera jedyne funkcje, które tworzą konkretne obiekty:

```
create_default_item_creator()      -> MenuItemFactory()
create_default_menu_repository()   -> DefaultMenuRepository(item creator)
create_default_catalog()           -> Menu(menu repository)
create_cart()                      -> Cart()
```

Każda funkcja przyjmuje opcjonalne argumenty, dzięki czemu testy i inni wywołujący mogą podać własne implementacje. `domain/__init__.py` reeksportuje publiczne klasy i te funkcje jako API pakietu.

## 4. Interfejs użytkownika

`pobyku/ui/app.py` to jeden skrypt Streamlit.

1. `get_menu()` i `get_cart()` tworzą menu i koszyk raz na sesję przeglądarki i przechowują je w `st.session_state`. Każdy użytkownik ma więc własny koszyk.
2. `main()` ustawia tytuł strony i pokazuje ją w dwóch kolumnach:
   - **Lewa kolumna (Menu):** selektor kategorii (`selectbox`). Dla każdej pozycji w kategorii strona pokazuje jej nazwę, cenę oraz przycisk *Dodaj*. Klucz przycisku to `add_<item.id>`.
   - **Prawa kolumna (Koszyk):** lista wpisów koszyka, każdy z przyciskiem *Usuń* (klucz `remove_<index>`), oraz wartość całkowita.
3. Po kliknięciu przycisku kod zmienia koszyk i wywołuje `st.rerun()`, aby strona została przerysowana z nowym stanem.

Aplikacja przy starcie dodaje katalog główny projektu do `sys.path`, dzięki czemu `pobyku` można zaimportować, gdy Streamlit uruchamia plik bezpośrednio.

UI nie zawiera reguł biznesowych. Ceny, walidacja i sumy pochodzą z domeny.

## 5. Przepływ danych

Przykład: użytkownik klika *Dodaj* przy pozycji „Klasyk poByku”.

```
kliknięcie przycisku (Streamlit)
  -> cart.add_item(item)            # item pochodzi z menu.get_items_by_category()
       -> CartEntry(item=item) dodany do Cart._entries
  -> st.rerun()                     # strona jest przerysowywana
  -> cart.get_entries(), cart.get_total()   # pokazywana jest nowa lista i suma
```

Przepływ danych przy starcie:

```
create_default_catalog()
  -> DefaultMenuRepository.get_items()
       -> MenuItemFactory.create(...) dla każdej z 14 pozycji zapisanych w kodzie
  -> Menu przechowuje listę MenuItem
```

## 6. Testy

Testy używają pytest i obejmują tylko domenę; UI nie jest testowane.

| Plik | Co sprawdza |
|------|-------------|
| `test_menu_factory.py` | Pola pozycji są ustawione poprawnie; ujemna cena i pusta nazwa są odrzucane |
| `test_menu.py` | Domyślny katalog ma co najmniej 3 kategorie i 5 pozycji; własne repozytorium działa z `Menu` (kolejność kategorii, filtrowanie, wyszukiwanie po id) |
| `test_cart.py` | Dodanie aktualizuje sumę, usunięcie po indeksie, dokładne sumy dziesiętne, usunięcie nieprawidłowego indeksu zgłasza `IndexError` |

`conftest.py` dodaje katalog główny projektu do `sys.path`, więc `pytest` działa bez instalowania pakietu. Łącznie jest 10 testów.

Uruchomienie:

```bash
pytest
```

## 7. Decyzje projektowe

- **Domena bez zależności od UI**, dzięki czemu logikę można testować bez uruchamiania Streamlit.
- **Interfejsy z wstrzykiwanymi implementacjami** (wstrzykiwanie przez konstruktor), dzięki czemu repozytoria i koszyki można podmienić w testach lub później, na przykład na bazę danych.
- **`Decimal` i `Money` dla cen**, aby uniknąć błędów zaokrągleń typu zmiennoprzecinkowego.
- **Niezmienne obiekty wartości** (dataclass z `frozen=True`) dla `Money`, `MenuItem` i `CartEntry`.
- **Stan per sesja w Streamlit** (`st.session_state`), dzięki czemu każdy odwiedzający ma niezależny koszyk. Koszyk nie jest nigdzie zapisywany trwale.

## 8. Znane ograniczenia

- Menu jest zapisane w kodzie w `menu_repository.py`. Zmiana menu oznacza zmianę kodu.
- Koszyk i menu istnieją tylko w pamięci. Po przeładowaniu strony w nowej sesji koszyk jest pusty.
- Koszyk nie ma ilości ani możliwości edycji wpisu. Pozycje usuwa się po indeksie.
- `ShoppingCart.get_entries()` w interfejsie ma typ zwracany `list`, a `Cart` zwraca `list[CartEntry]`.
- `Money` implementuje `<` oraz `+`, `-`, `*`, ale kod używa tylko `+` i `<`.
- UI jest po polsku, a komentarze i nazwy w kodzie mieszają język polski i angielski.
- UI nie ma testów ani wyświetlania błędów (na przykład gdy domena zgłosi wyjątek).
- `sys.path` jest zmieniany w `app.py` i `conftest.py` zamiast instalowania pakietu przez `pyproject.toml` lub `setup.py`.
