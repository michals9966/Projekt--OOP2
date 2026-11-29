# Historia zmian

Wszystkie istotne zmiany w projekcie, jeden wpis na commit, od najnowszego.

## 2026-11-29 - `(pending)` - Poprawki po audycie etapu 2 i reorganizacja dokumentacji

Autor: PeterM-7

- Przeniesiono dokumentację do `DOC/`: `ARCHITECTURE.md`, `CHANGELOG.md`, `WORK_PLAN.md`; wymagania i raport zgodności przeniesiono do `DOC/etapy/`. W katalogu głównym pozostały `README.md`, `Sprawozdanie.pdf`, `requirements.txt`, `.gitignore`, kod i testy.
- Dodano `.gitattributes` z regułą `DOC/etapy export-ignore`: materiały etapu pozostają w repozytorium, ale nie trafiają do ZIP-a pobieranego z GitHuba.
- Dodano `Sprawozdanie.pdf` (Etap 2) z poprawionym diagramem UML — usunięto nieistniejące pole `CartEntry.sums`.
- `Money`: ujednolicono zaokrąglanie `ROUND_HALF_UP` w `from_str()`, `__add__`, `__sub__` i `__mul__`.
- Poprawki PEP 8: złamano 12 linii dłuższych niż 79 znaków i usunięto nieużywane importy z `tests/test_menu.py`.
- `README.md`: dodano sekcję „Dokumentacja” z odnośnikami do plików w `DOC/`.
- Dodano raport `DOC/etapy/etap_2_wyamagania_do_poprawy.txt` z audytem zgodności i statusem poprawek.
- Testy: 10 passed.

## 2026-11-27 - `865201c` - small changes of work plan

Autor: michals9966

- Przebudowano `WORK_PLAN.md`: dodano tabelę składu zespołu z numerami albumów i rolami.
- Doprecyzowano zakres odpowiedzialności każdej osoby w etapie 2 i kolejnych etapach.
- Dodano sekcję „Status Etapu 2” z checklistą zrealizowanych wymagań (menu, GUI, koszyk, kwoty, fabryka, separacja logiki, testy, README).

## 2026-11-22 - `e2ee5c4` - Architecture, changelog and work plan markdown

Autor: PeterM-7

- Dodano `ARCHITECTURE.md` z opisem architektury, warstw, komponentów, przepływu danych, testów i decyzji projektowych.
- Dodano `CHANGELOG.md` z historią wcześniejszych commitów (`c85daa5`, `3955497`).
- Dodano wstępny `WORK_PLAN.md` z propozycją podziału obowiązków w zespole.

## 2026-11-22 - `c85daa5` - Commit 2 cleaning - removing build files from git

Autor: PeterM-7

- Dodano główny plik `.gitignore` dla cache Pythona (`__pycache__/`, `*.pyc`), `.pytest_cache/`, środowisk wirtualnych, wyników budowania i katalogów edytorów.
- Usunięto 14 skompilowanych plików `.pyc` z śledzenia git (`pobyku/__pycache__/`, `pobyku/domain/__pycache__/`, `tests/__pycache__/`). Pliki pozostają na dysku.

## 2026-11-16 - `3955497` - First commit- task start

Autor: michals9966

- Pierwsza wersja systemu zamówień poByku (Etap 2).
- Warstwa domenowa w `pobyku/domain/`:
  - Obiekt wartości `Money` oparty na `Decimal`, zaokrąglany do 2 miejsc po przecinku.
  - `MenuItem`, `MenuItemFactory` (walidacja danych wejściowych) oraz `DefaultMenuRepository` (14 pozycji zapisanych w kodzie w 4 kategoriach).
  - Katalog `Menu` z wyszukiwaniem po kategorii i id.
  - `Cart` i `CartEntry` z dodawaniem, usuwaniem po indeksie i sumą.
  - Abstrakcyjne interfejsy w `interfaces.py` oraz funkcje fabryczne w `services.py`.
- Interfejs Streamlit w `pobyku/ui/app.py`: menu według kategorii z przyciskami „Dodaj”, koszyk z przyciskami „Usuń” i wartością całkowitą, stan przechowywany per sesja przeglądarki.
- Testy pytest dla fabryki, menu i koszyka (10 testów).
- `README.md` z autorami i instrukcją uruchomienia oraz `requirements.txt` (streamlit, pytest).
- Skompilowane pliki `.pyc` dla Pythona 3.10 zostały przypadkowo zacommitowane (usunięte w `c85daa5`).
