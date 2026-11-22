# Historia zmian

Wszystkie istotne zmiany w projekcie, jeden wpis na commit, od najnowszego.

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
