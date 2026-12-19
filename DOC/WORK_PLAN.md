# Plan pracy zespołu - poByku

## Skład zespołu

| Osoba | Nr albumu | Rola |
|---|---:|---|
| Robert Kusz | 167010 | Architekt logiki biznesowej i wzorców (Backend & Domain) |
| Piotr Mazur | 168057 | Programista interfejsu i doświadczenia użytkownika (UI & Kiosk Flow) |
| Michał Studziński | 167043 | Inżynier jakości, dokumentacji i integracji (QA, PDF & Infra) |

## Podział odpowiedzialności

### Robert Kusz - Backend & Domain
- Model domenowy: `Money`, `MenuItem`, `Menu`, `Cart`, `Order`, porty i protokoły w `interfaces.py`.
- Wzorce: fabryka pozycji menu, Dekorator dodatków, Strategia rabatów z konfigurowalną polityką, Obserwator zdarzeń zamówienia.
- SOLID/DI: `Order` jako orkiestrator z wstrzykniętymi `OrderEntryStore`, `OrderPricing`, `OrderEventPublisher` i `Clock`.
- OCP: katalogi `DiscountOption`, `PromoCodeTerms` i `AddonOption` rozszerzają rabaty, kody promocyjne i dodatki bez zmian `Order` ani UI.
- Audyt 4 filarów OOP: hermetyzacja w `OrderItem`/dekoratorach, polimorfizm portów, dziedziczenie przez kontrakty i abstrakcje w `interfaces.py`.

### Piotr Mazur - UI & Kiosk Flow
- Interfejs kiosku w **Streamlit**.
- Tekstowe kafelki produktów z nazwą, opisem bazowego składu i ceną; dla dań głównych kliknięcie otwiera osobny ekran dodatków.
- Koszyk, wybór rabatu, podsumowanie (wartość/rabat/do zapłaty), złożenie zamówienia, ekran kuchni i podgląd historii obserwatora.
- Integracja UI z domeną wyłącznie przez `ApplicationServices`, `OrderPort`, widoki z `interfaces.py`, `DiscountPolicy` i `OrderItemConfigurator`; nowe zamówienie dostarcza `new_order()`.

### Michał Studziński - QA, PDF & Infra
- Testy jednostkowe `pytest`: fabryka, menu, koszyk, dodatki, rabaty, zamówienie, obserwatorzy i architektura.
- Nadzór nad dokumentacją i spójnością (`README`, `ARCHITECTURE`, `CHANGELOG`, sprawozdanie).
- Kolejne etapy: moduł PDF (`fpdf2`), dalsze testy i ewentualna integracja płatności.

## Status Etapu 3

- [x] Menu kiosku jako tekstowe kafelki z nazwą, opisem składu bazowego i ceną (bez zdjęć).
- [x] Osobny ekran dodatków tylko dla dań głównych; dodatki/napoje/sosy dodawane bez tego ekranu.
- [x] W ekranie dodatków przyciski `−`/`+` i licznik dla każdego dodatku; ten sam dodatek można wybrać wielokrotnie.
- [x] Powtórzone dodatki są grupowane w nazwie pozycji, np. `Zielony Byczek (Wege) + 2x jalapeño`.
- [x] Wpisany kod promocyjny pozostaje aktywny po dodaniu produktu z katalogu lub po ekranie dodatków.
- [x] Dekorator: 6 dodatków w katalogu `AVAILABLE_ADDONS`.
- [x] Strategia: 3 rabaty + brak rabatu, w tym kod promocyjny z walidacją i komunikatem dla UI.
- [x] Złożenie zamówienia: numer, data/godzina z `Clock`, blokada po złożeniu, nowe puste zamówienie.
- [x] Obserwator: historia plikowa + ekran kuchni (widoczne efekty).
- [x] Testy domeny, architektury i ścieżek UI: 39 passed.
