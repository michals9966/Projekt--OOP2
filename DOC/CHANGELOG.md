# Historia zmian

Wszystkie istotne zmiany w projekcie, jeden wpis na etap/zmianę, od najnowszego.

## 2026-12-31 - `d88f966` - Etap 3: sprawozdanie z rozdziałami 1–3 i tekstowy diagram UML

Autor: PeterM-7

- Sprawozdanie: `Sprawozdanie.pdf` zastąpiono wersją z rozdziałami 1–3 (11 stron) — dopisano rozdział 3 „Dodatki, rabaty i składanie zamówienia" (sekcje 3.1–3.7, w tym nowa sekcja 3.5 „Składanie zamówienia") i nanesiono poprawki w rozdziałach 1–2. Dodano edytowalne źródło `Sprawozdanie-etap3.docx`.
- Diagram UML etapu 3: nowy plik tekstowy `DOC/etapy/uml/Diagram_UML_OOP2_Etap3.puml` (PlantUML) wraz z renderem `Diagram_UML_OOP2_Etap3.png` do wklejenia w sprawozdaniu (Rysunek 4) i na prezentację. Treść zweryfikowana z kodem (m.in. lista obserwatorów w `ObserverOrderEvents`, krawędź `OrderEntry → OrderItem`, ceny 6 dodatków, strategie rabatów); proporcje ~1.7:1, tytuł 28 pt.
- Diagram referencyjny z kodu: `classes_Pobyku_from_code.puml` + `.png` wygenerowane przez `pyreverse` (`--colorized -f ALL`) — pełna wersja (67 klas) do kontroli zgodności diagramu sprawozdawczego z kodem.
- `DOC/etapy/uml/README.md`: instrukcja utrzymania diagramów — regeneracja referencyjnego z kodu, ręczna aktualizacja wersji sprawozdawczej wg konwencji, renderowanie (Python `plantuml` przez serwer; ostrzeżenie o bugu Smetany).
- `README.md` (root): zaktualizowano sekcję Dokumentacja — sprawozdanie z rozdziałami 1–3 oraz źródłowy plik `.docx`.
- Usunięto archiwalny `DOC/etapy/etap_2_wymagania.txt` (wymagania etapu 2, zastąpione przez raport zgodności `etap_2_wyamagania_do_poprawy.txt`).
- Małe poprawki w pliku Sprawozdanie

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
