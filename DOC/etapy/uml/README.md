# Diagramy UML — jak je generować i utrzymywać

Ten katalog zawiera diagramy klas w formacie tekstowym (PlantUML) oraz ich
podglądy PNG wklejane do sprawozdania. Format tekstowy jest commitowany w gicie,
więc zmiany diagramu są diffowalne między commitami.

## Pliki

| Plik | Skąd | Rola |
|---|---|---|
| `Diagram_UML_OOP2.png` (`.bmp`, `_tekst.txt`) | rysowany ręcznie (etap 2, bez źródła tekstowego) | diagram etapu 2 — Rysunek 1 w sprawozdaniu |
| **`Diagram_UML_OOP2_Etap3.puml`** | utrzymywany ręcznie, treść zweryfikowana z kodem | diagram etapu 3 — **Rysunek 4 w sprawozdaniu**; zwarta wersja (~25 kluczowych klas) |
| `Diagram_UML_OOP2_Etap3.png` | render pliku powyżej | podgląd do wklejenia do sprawozdania/prezentacji |
| `classes_Pobyku_from_code.puml` + `.png` | **automatycznie z kodu** (pyreverse) | pełny diagram referencyjny (67 klas); za szczegółowy na sprawozdanie, służy do kontroli zgodności z kodem |

## Workflow przy zmianie diagramu sprawozdawczego

```
1. edytuj       DOC/etapy/uml/Diagram_UML_OOP2_Etap3.puml   (czysty tekst)
2. renderuj     python3 -m plantuml -o . Diagram_UML_OOP2_Etap3.puml
3. wklej        Diagram_UML_OOP2_Etap3.png  do docx  (jako Rysunek 4)
4. eksportuj    docx -> Sprawozdanie.pdf
```

Ważne: wersja sprawozdawcza (`Diagram_UML_OOP2_Etap3.puml`) NIE jest
generowana automatycznie — jeśli kod się zmieni (np. nowy obserwator),
zaktualizuj ją ręcznie. Regeneracja wersji referencyjnej (poniżej) pokaże,
które klasy doszły do modelu.

## Generowanie diagramu referencyjnego z kodu (pyreverse)

```bash
pip install pylint
pyreverse -o puml -p Pobyku pobyku/domain pobyku/ui
# powstaje: classes_Pobyku.puml -> po wyrenderowaniu przenosisz do tego
# katalogu jako classes_Pobyku_from_code.puml (+ .png)
```

Flagi użyte przy obecnym pliku referencyjnym: `pyreverse -o puml -p Pobyku
--colorized -f ALL pobyku/domain pobyku/ui` (`-f ALL` pokazuje też atrybuty
prywatne i `__init__`, `--colorized` dodaje kolory `#77AADD`). Przy
porównywaniu stara/nowa wersja używaj tych samych flag, inaczej diff pokaże
różnice konfiguracji, nie kodu.

Komendy używane w praktyce przy tym diagramie (podsumowanie):

```bash
# 1) diagram referencyjny (jedyne "generowanie" w całym procesie):
pyreverse -o puml -p Pobyku --colorized -f ALL pobyku/domain pobyku/ui

# 2) render obu diagramów do PNG:
python3 -m plantuml -o . classes_Pobyku.puml
python3 -m plantuml -o . Diagram_UML_OOP2_Etap3.puml
```

Krok „referencyjny → sprawozdawczy" to wyłącznie ręczna edycja tekstu
(zob. konwencję poniżej).

## Aktualizacja diagramu sprawozdawczego po zmianie kodu

Diagram sprawozdawczy jest przyciętą, ręcznie utrzymaną wersją referencyjnego.
**Nie ma komendy automatycznie generującej go z referencyjnego** —
`Diagram_UML_OOP2_Etap3.puml` powstał przez ręczne napisanie tekstu PlantUML
na bazie: (a) lektury kodu `pobyku/`, (b) diagramu referencyjnego z pyreverse
(zapewniającego kompletność klas i relacji) oraz (c) diagramu etapu 2
(styl). Krok po kroku, gdy kod się zmienił (np. na etapie 4):

1. **Wygeneruj świeży diagram referencyjny** (sekcja powyżej) do katalogu
   tymczasowego, nie nadpisując starego.
2. **Porównaj** stare i nowe `classes_Pobyku.puml`
   (`diff stary nowy` — w diffie zobaczysz nowe klasy, nowe metody,
   zmienione/zniknięte relacje).
3. **Przenieś istotne zmiany** do `Diagram_UML_OOP2_Etap3.puml`, trzymając
   się konwencji tego pliku (poniżej).
4. **Wyrenderuj** PNG (sekcja „Renderowanie") i sprawdź wzrokowo:
   proporcje ok. 1.7:1, brak nakładających się etykiet, czytelność po
   skalowaniu do strony A4.
5. Commituj razem: `.puml` + `.png` + sprawozdanie.

### Konwencja pliku Diagram_UML_OOP2_Etap3.puml

- **Co pokazywać:** kluczowe klasy domeny realizujące wymagania etapu
  (menu/ceny, Dekorator, Strategia, Order i obserwatorzy, composition root
  `services`, box `app.py`). Aktualnie ~25 klas.
- **Co pomijać:** klasy-widoki i protokoły z `interfaces.py`
  (`*View`, `*Port`, `OrderPort`, dataclassy DTO typu `OrderSnapshot`,
  `DiscountSelection`), chyba że zmiana etapu wymusza ich pokazanie.
  Diagram ma ilustrować wzorce, nie spisywać całego API.
- **Nazwy klas:** krótkie (`Order`, nie `pobyku.domain.order.Order`),
  bo aliasy z pyreverse są nieczytelne w sprawozdaniu.
- **Pola:** tylko te istotne dla wzorca; prywatne pola Pythona zapisuj bez
  konwencji `_x` tylko gdy niosą znaczenie (np. `_observers` w
  `ObserverOrderEvents` pokazuje, gdzie faktycznie mieszka lista
  obserwatorów — to celowo NIE jest w klasie `Order`).
- **Organizacja:** plik podzielony komentarzami na bloki odpowiadające
  częściom sprawozdania: menu/ceny → Dekorator → Strategia →
  Order (Subject) → Obserwatorzy → composition root. Nowe klasy dodawaj do
  właściwego bloku; jeśli powstaje nowy wzorzec, nowy blok.
- **Notatki:** każda z trzech części wzorcowych ma `note` z rolą klas i
  intencją (to odpowiada wymaganiom sprawozdania o opisie ról). Aktualizuj
  notatkę razem z kodem.
- **Gęstość layoutu:** jeśli diagram znów zrobi się zbyt szeroki (dwie
  rozłączne składowe na jednym poziomie), szukaj brakującej krawędzi
  łączącej je w całość (najlepiej prawdziwej, jak
  `OrderEntry --> OrderItem`), a nie sztucznych krawędzi ukrytych
  (`-[hidden]-`).

## Renderowanie PNG (dwie opcje)

**1) Zalecana — Python, przez serwer PlantUML (nie wymaga graphviz):**

```bash
pip install plantuml
python3 -m plantuml -o . NAZWA_PLIKU.puml
```

Uwaga: renderowanie idzie przez publiczny serwer plantuml.com.

**2) Lokalnie — plantuml.jar (wymaga graphviz/dot):**

```bash
java -jar plantuml.jar -tpng NAZWA_PLIKU.puml
```

Nie używaj wbudowanego layoutu Smetana (`-Playout=smetana`) — przy tych
diagramach wywala się błędem `mincross`/`IllegalStateException` (znany bug);
dlatego albo prawdziwy graphviz, albo render przez serwer (opcja 1).

## Wskazówki do pliku Diagram_UML_OOP2_Etap3.puml

- Rozmiar tytułu i podpisu ustawiają skinparamy na górze pliku
  (`TitleFontSize 28` — 2x większy niż domyślny, czytelny na prezentacji;
  podtytuł jako `caption` pod diagramem, `CaptionFontSize 16`).
- Szerokość/proporcje: diagram powinien mieć proporcje ok. 1.7:1, żeby po
  skalowaniu do strony A4 tekst był czytelny. Kluczowa jest krawędź
  `OrderEntry --> OrderItem` — scalona ona drzewa i ułożyła dekoratory pod
  lewym drzewem strategii. Nie usuwaj jej.
- Notatki (`note ... end note`) opisują wzorce (Dekorator, Strategia,
  Obserwator) — w sprawozdaniu wymagane jest wskazanie ról klas, więc
  warto je zachować.
