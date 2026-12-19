# Historia zmian

Wszystkie istotne zmiany w projekcie, jeden wpis na etap/zmianę, od najnowszego.

## 2026-12-19 - Audyt 4 filarów OOP i SOLID

Autor: zespół poByku

- `OrderItem` przeniesiono do `interfaces.py` jako kontrakt; UI korzysta z `MenuItemView` i `OrderItemView` zamiast konkretnych klas domeny.
- Zdarzenia zamówienia zastąpiono enumem `OrderEvent`, a kodów promocyjnych nie hardkoduje już `PromoCodeDiscount`; listę dostarcza katalog `PromoCodeTerms` w `discount_policy.py`.
- `ConfigurableOrderItemConfigurator`, `Cart`, `OrderEntry` i `Order` operują na portach/widokach; `MenuProduct` jest adaptowany do `OrderItemView` w warstwie składania.
- `ApplicationServices` przechowuje współdzielony `Clock` i udostępnia `new_order()`, więc UI nie komponuje `Order` ręcznie, a obserwator historii zapisuje znaczniki czasu z tego samego zegara.
- `HistoryObserverPort` udostępnia `source_description()` zamiast `Path`; UI nie zna szczegółów pliku historii.
- Metadane dodatków (`label`, `price_delta`) są źródłem dla nazw i cen w `AVAILABLE_ADDONS`; usunięto duplikowanie nazw i kwot.
- `DefaultOrderPricing` porównuje kwoty przez `Money`, a nie przez surowe `Decimal`.
- Dodano testy wstrzykniętych kodów promocyjnych, metadanych dodatków i `new_order()`. Łącznie: 39 testów.

## 2026-12-18 - Poprawki kiosku: nazwy dodatków, rabaty i wygląd

Autor: zespół poByku

- Powtórzone dodatki są agregowane w nazwie pozycji zamówienia (`+ 2x jalapeño` zamiast `+ jalapeño + jalapeño`), a cena nadal rośnie za każde wystąpienie dekoratora.
- Wpisany kod promocyjny pozostaje w sesji i w aktywnym rabacie po dodaniu produktu bezpośrednio lub przez ekran dodatków; czynności w UI używają callbacków zamiast wcześniejszego resetowania stanu widgetów przez `st.rerun()`.
- Złożenie zamówienia przeniesiono do callbacku `on_click`, dzięki czemu wyczyszczenie kodu promocyjnego nie modyfikuje już aktywnego widgetu `st.text_input` i nie zgłasza `StreamlitAPIException`.
- Usunięto białe tła i obramowania kafelków menu oraz wierszy dodatków; zastosowano lekkie separatory.
- Dodano testy UI dla grupowania nazw dodatków, trwałości kodu promocyjnego i złożenia zamówienia. Łącznie: 36 testów.

## 2026-12-17 - Tekstowy kiosk i wielokrotne dodatki

Autor: zespół poByku

- Usunięto wyświetlanie zdjęć z menu i ekranu dodatków; kafelki zawierają nazwę, opis i cenę.
- Po wyborze dania głównego menu jest zastępowane osobnym ekranem dodatków z przyciskami `−`/`+` i licznikiem dla każdej pozycji.
- Dodatki, napoje i sosy są dodawane bezpośrednio do zamówienia, bez ekranu dodatków.
- `ConfigurableOrderItemConfigurator.configure()` nakłada dekorator raz na każde wystąpienie nazwy, więc ten sam dodatek można dodać wielokrotnie i odpowiednio rośnie cena.
- Dodano test powtórzeń dodatku i testy UI ścieżek kiosku. Łącznie: 32 testy.

## 2026-12-17 - Refaktoryzacja SOLID i porty domeny

Autor: zespół poByku

- Uporządkowano `pobyku/domain/interfaces.py`: ABC i Protocol dla menu, koszyka, zamówienia, rabatów, dodatków, obserwatorów, zegara i widoków tylko do odczytu.
- `Order` stał się orkiestratorem z wstrzykniętymi kolaboratorami `OrderEntryStore`, `OrderPricing`, `OrderEventPublisher` i `Clock`; usunięto tworzenie konkretnych zależności wewnątrz zamówienia.
- Dodano `OrderSnapshot` jako niezmienny obraz zdarzeń; obserwatorzy nie zależą już od klasy `Order`.
- Wprowadzono `ConfigurableDiscountPolicy`, `DiscountSelection` i `AddonOption`: UI nie zawiera warunków po nazwach opcji ani po opisach rabatów/dodatków.
- `services.py` jest jedynym composition rootem; UI korzysta z `ApplicationServices`, `OrderPort`, `DiscountPolicy` i `OrderItemConfigurator`.
- Usunięto duplikaty definicji `DiscountStrategy` i `OrderObserver`; jedno źródło znajduje się w `interfaces.py`.
- Dodano testy architektury i zaktualizowano dokumentację. Łącznie: 27 testów.

## 2026-05-20 - Etap 3 UI/UX - kiosk kafelkowy

Autor: zespół poByku

- Przebudowano UI na styl kiosku: lista produktów jako kafelki ze zdjęciem, nazwą, opisem składu bazowego i ceną.
- Dodano panel konfiguracji produktu otwierany po kliknięciu kafelka: wybór dodatków jako kafelki/przyciski toggle, podgląd składu i ceny z dodatkami.
- Rozszerzono model menu o `description` i `image_url` (`MenuItem`, `MenuItemFactory`, `MenuRepository`, interfejs kreatora) bez zmiany logiki obliczeń cen.
- Zaktualizowano dokumentację (`ARCHITECTURE.md`, `WORK_PLAN.md`).

## 2026-05-20 - Etap 3 - dodatki, rabaty, zamówienie, obserwator

Autor: zespół poByku

- Dodano wzorzec Dekorator dla dodatków do dań (`OrderItem`, `MenuProduct`, `OrderItemDecorator`, 6 dodatków: ser cheddar, bekon, podwójne mięso, sos autorski, jalapeño, jajko sadzone). Dodatki można łączyć dowolnie.
- Dodano wzorzec Strategia dla rabatów (`DiscountStrategy`, `NoDiscount`, `StudentDiscount`, `TeacherDiscount`, `PromoCodeDiscount`) z obsługą błędnego kodu promocyjnego.
- Dodano model zamówienia (`Order`, `OrderEntry`) z numerem, datą/godziną złożenia, blokadą zmian po złożeniu i startem nowego pustego zamówienia.
- Dodano wzorzec Obserwator (`OrderObserver`): `OrderHistoryObserver` zapisuje zdarzenia do `order_history.txt`, `KitchenScreenObserver` pokazuje złożone zamówienia do przygotowania.
- Zaktualizowano UI Streamlit: konfiguracja dodatków, podgląd ceny dania z dodatkami, wybór rabatu, podsumowanie (wartość/koszt rabatu/do zapłaty), przycisk złożenia zamówienia, widok ekranu kuchni i historii.
- Dodano testy: dodatki, rabaty (w tym błędny kod), składanie zamówienia (w tym puste), powiadamianie obserwatorów. Łącznie 23 testy.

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
