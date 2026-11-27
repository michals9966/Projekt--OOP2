# Plan pracy zespołu - poByku

## Skład zespołu

| Osoba | Nr albumu | Rola |
|---|---:|---|
| Robert Kusz | 167010 | Architekt logiki biznesowej i wzorców (Backend & Domain) |
| Piotr Mazur | 168057 | Programista interfejsu i doświadczenia użytkownika (UI & Kiosk Flow) |
| Michał Studziński | 167043 | Inżynier jakości, dokumentacji i integracji (QA, PDF & Infra) |

## Podział odpowiedzialności

### Robert Kusz - Backend & Domain
- Model domenowy: `MenuItem`, `Money`, `Menu`, `Cart`, interfejsy ABC.
- Wzorce projektowe i SOLID: fabryka pozycji menu (`MenuItemCreator`/`MenuItemFactory`), repozytorium menu, wstrzykiwanie zależności, separacja odpowiedzialności.
- Kolejne etapy: Builder (konfiguracja burgera), Decorator (płatne dodatki), Strategy (rabaty), model zamówienia.

### Piotr Mazur - UI & Kiosk Flow
- Interfejs graficzny kiosku w **Streamlit**.
- Widoki Etapu 2: kategorie menu, lista pozycji, dodawanie do koszyka, usuwanie z koszyka, prezentacja wartości zamówienia.
- Integracja UI z logiką domenową przez interfejsy `MenuCatalog` i `ShoppingCart` (bez reguł biznesowych w UI).
- Kolejne etapy: panel personalizacji składników, przepływ zamówienia do płatności.

### Michał Studziński - QA, PDF & Infra
- Testy jednostkowe `pytest` dla logiki domenowej: fabryka, menu, koszyk, dokładność kwot, przypadki brzegowe.
- Nadzór nad sprawozdaniem, spójnością dokumentacji i repozytorium.
- Kolejne etapy: moduł generowania paragonów/podsumowań PDF (`fpdf2`), rozszerzenie testów o nowe wzorce.

## Status Etapu 2

- [x] Menu z min. 3 kategoriami i min. 5 daniami (zrealizowane: 4 kategorie, 14 pozycji).
- [x] Wybór kategorii i dania w GUI Streamlit.
- [x] Koszyk: dodawanie, usuwanie, lista pozycji z cenami, wartość koszyka.
- [x] Dokładne kwoty (`Decimal`/`Money`, bez błędów float).
- [x] Fabryka tworzenia dań (`MenuItemCreator`/`MenuItemFactory`), UI nie tworzy dań bezpośrednio.
- [x] Logika oddzielona od interfejsu (pakiet `pobyku/domain`).
- [x] Co najmniej 6 testów jednostkowych logiki (zrealizowane: 10 testów, wszystkie przechodzą).
- [x] `README.md` oraz `requirements.txt`.
