# Historia zmian

Wszystkie istotne zmiany w projekcie, jeden wpis na etap/zmianę, od najnowszego.

## 2026-12-19 - `9b1de18` - Etap 3: logika zamówienia, kiosk UI i refaktoryzacja SOLID

Autor: zespół poByku

- Wzorce projektowe (Dekorator, Strategia, Obserwator): wdrożono dekoratory dodatków (6 pozycji z możliwością wielokrotnego dodawania i agregacji nazw, np. + 2x jalapeño), strategie rabatowe (w tym kody promocyjne z katalogu PromoCodeTerms) oraz obserwatorów (OrderHistoryObserver, KitchenScreenObserver) reagujących na zdarzenia OrderEvent i niezmienny OrderSnapshot.
- Architektura i SOLID: wydzielono kontrakty (ABC/Protocol) oraz widoki tylko do odczytu (MenuItemView, OrderItemView) w interfaces.py; Order działa jako orkiestrator z wstrzykniętymi zależnościami i porównywaniem kwot przez Money.
- Warstwa składania: services.py (ApplicationServices) pełni rolę jedynego composition rootu ze współdzielonym zegarem Clock i fabryką new_order(), dzięki czemu UI nie zależy od konkretnych klas domeny ani szczegółów zapisu historii.
- Tekstowy kiosk UI (Streamlit): przebudowano interfejs na układ kafelkowy (nazwa, opis, cena) z osobnym ekranem wielokrotnych dodatków (−/+) dla dań głównych, bezpośrednim dodawaniem napojów/sosów oraz widokami podsumowania, kuchni i historii.
- Stabilność stanu UI: przeniesiono akcje i składanie zamówienia do callbacków, zapewniając trwałość kodu promocyjnego w sesji i eliminując błędy StreamlitAPIException.
- Testy i dokumentacja: rozbudowano pakiet testów (domena, wzorce, architektura, ścieżki UI) do łącznie 39 testów oraz zaktualizowano dokumentację (ARCHITECTURE.md, WORK_PLAN.md).## 

## 2026-11-22 - `c85daa5` - Commit 2 cleaning - removing build files from git

Autor: PeterM-7

- Dodano główny plik `.gitignore` dla cache Pythona (`__pycache__/`, `*.pyc`), `.pytest_cache/`, środowisk wirtualnych, wyników budowania i katalogów edytorów.
- Usunięto 14 skompilowanych plików `.pyc` z śledzenia git (`pobyku/__pycache__/`, `pobyku/domain/__pycache__/`, `tests/__pycache__/`). Pliki pozostają na dysku.

## 2026-11-16 - `3955497` - First commit- task start

Autor: michals9966

- Pierwsza wersja systemu zamówień poByku (Etap 2).
- Warstwa domenowa w `pobyku/domain/`: `Money`, `MenuItem`, `MenuItemFactory`, `DefaultMenuRepository`, `Menu`, `Cart`, interfejsy ABC, `services`.
- Interfejs Streamlit w `pobyku/ui/app.py`: menu według kategorii z przyciskami „Dodaj”, koszyk z przyciskami „Usuń” i wartością całkowitą.
- Testy pytest dla fabryki, menu i koszyka (10 testów).
