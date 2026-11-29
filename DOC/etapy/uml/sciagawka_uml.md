# Ściągawka notacji UML — kompozycja, agregacja, asocjacja

Notatka pomocnicza do diagramu `Diagram_UML_OOP2.bmp`.
Dotyczy przede wszystkim relacji `Cart` – `CartEntry` (pole `entries`).

> Jeśli znak `◆` nie wyświetla się w edytorze, czytaj go jako
> **wypełniony romb** (kompozycja).

## 1. Zasada: romb po stronie całości

W kompozycji **wypełniony romb** umieszcza się przy klasie, która jest
**całością / pojemnikiem**. Linia biegnie do klasy będącej **częścią**.
Po stronie części **nie rysuje się grota**.

## 2. Źle i dobrze

### Źle — grot zamiast rombu

```text
Cart ─────────────────────▶ CartEntry
                          ▲
                    grot tutaj (błędnie)
```

### Dobrze — kompozycja

```text
Cart ◆───────────────────── CartEntry
     ▲
wypełniony romb tutaj
```

## 3. Wersja „pudełkowa”

```text
+------------------+        entries        +------------------+
|       Cart       |◆----------------------|    CartEntry     |
|------------------|  1                 *   |------------------|
| - entries: [...] |                       | - item: MenuItem |
+------------------+                       +------------------+
```

- `◆` przy `Cart` — to jest „całość”,
- `CartEntry` — to jest „część”,
- brak `>` przy `CartEntry`,
- `1` przy `Cart`, `*` przy `CartEntry`
  (bo w kodzie `entries: list[CartEntry]`).

## 4. Układ jak w oryginalnym diagramie

```text
              +------------------+
              |       Cart       |
              |------------------|
              | - entries: [...] |
              +--------+---------+
                       ◆
                      /
                entries
                    /
        +----------+-----------+
        |      CartEntry       |
        |----------------------|
        | - item: MenuItem     |
        +----------------------+
```

Romb **dotyka ramki `Cart`**, a od niego wychodzi linia do `CartEntry`.

## 5. Ściągawka notacji

| Zapis tekstowy | Znaczenie |
|---|---|
| `A ◆──── B` | kompozycja (wypełniony romb przy całości A) |
| `A ◇──── B` | agregacja (pusty romb przy całości A) |
| `A ────▶ B` | zależność / nawigacja (grot przy celu B) |
| `A ───── B` | zwykła asocjacja (bez rombu i grotu) |

```text
Cart ◆────── CartEntry     kompozycja
Cart ◇────── CartEntry     agregacja
Cart ──────▶ CartEntry     zależność / nawigacja
Cart ─────── CartEntry     zwykła asocjacja
```

## 6. Odpowiedniki w PlantUML

```plantuml
@startuml
' kompozycja: wypełniony romb po stronie Cart
Cart *-- "*" CartEntry : entries
@enduml
```

```plantuml
@startuml
' agregacja: pusty romb po stronie Cart
Cart o-- "*" CartEntry : entries
@enduml
```

- `*--` — kompozycja (wypełniony romb),
- `o--` — agregacja (pusty romb),
- `-->` — zwykła zależność / nawigacja (grot),
- `--` — zwykła asocjacja.

## 7. Zastosowanie w projekcie

W kodzie:

```python
class Cart:
    def __init__(self) -> None:
        self._entries: list[CartEntry] = []
```

`Cart` przechowuje listę `CartEntry`, więc jest **całością**, a `CartEntry`
jest **częścią**. Poprawny zapis to:

```text
Cart "1" ◆──────── "*" CartEntry : entries
```

W obecnym BMP `entries` ma grot przy `CartEntry` — to notacja zależności,
a nie kompozycji. Docelowo grot należy zastąpić wypełnionym rombem przy
`Cart`, a linię zakończyć przy `CartEntry` bez strzałki.

Dodatkowo błędna jest relacja `contains` między `Cart` i `services`:
`Cart` nie zawiera `services`; to `services` tworzy `Cart`. Tę linię
należy usunąć (patrz audyt w `etap_2_wyamagania_do_poprawy.txt`).
