# Personenwagen und Einwohnerdichte im Kanton Zürich

Fahren die Menschen in dicht besiedelten Gemeinden andere Autos als auf dem Land? Um das herauszufinden, schauen wir uns die 160 Gemeinden im Kanton Zürich von 2010 bis 2024 an. Für jede Gemeinde wissen wir, wie viele Personenwagen es gibt, welchen Antrieb sie haben und wie dicht die Gemeinde besiedelt ist. Daraus erstellt die Pipeline Grafiken, Karten und einen kurzen Bericht.

## Pipeline starten

Du brauchst Python 3.11 oder neuer. Führe diese Befehle im Projektordner aus.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.pipeline
```

Unter Windows aktivierst du die Umgebung mit `.venv\Scripts\Activate.ps1` statt mit `source`.

## Was dabei entsteht

Alle Grafiken landen im Ordner `outputs/figures/`. Es sind sechs Grafiken.

1. Die Anteile von Elektro, Hybrid, Benzin und Diesel im ganzen Kanton von 2010 bis 2024.
2. Eine Karte mit der Einwohnerdichte jeder Gemeinde.
3. Eine Karte mit der Zahl der Autos pro 1'000 Einwohner.
4. Streudiagramme, die für jede Gemeinde Dichte und Antriebsanteil in den Jahren 2010 und 2024 vergleichen.
5. Wie stark der Antriebsanteil in jedem Jahr mit der Dichte zusammenhängt.
6. Die Antriebsanteile in vier gleich grossen Dichteklassen, 2024 im Vergleich zu 2010.

Ausserdem schreibt die Pipeline den Bericht `outputs/analysebericht.md`. Er zeigt alle Grafiken, erklärt sie und nennt die Grenzen der Auswertung.

## Begriffe

Die **Einwohnerdichte** gibt an, wie viele Menschen auf einem Quadratkilometer wohnen. Wir teilen dafür die Einwohnerzahl durch die Fläche der Gemeinde.

Die **PKW-Quote** gibt an, wie viele Personenwagen es pro 1'000 Einwohner gibt.

In den Grafiken zeigen wir vier Antriebsarten. Hybrid umfasst alle Benzin- und Dieselhybride, auch Plug-in-Hybride. Gas, Wasserstoff und andere Antriebe zählen zum Gesamtbestand, wir zeigen sie aber nicht einzeln, weil sie zusammen nur etwa ein halbes Prozent ausmachen.

## Woher die Gemeindegrenzen kommen

Die Grenzen stammen aus [swissBOUNDARIES3D](https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d) von swisstopo und haben den Stand vom Januar 2026. Aus der Ebene `tlm_hoheitsgebiet` haben wir nur die Gemeindegebiete im Kanton Zürich behalten (`kantonsnummer = 1`). Sie liegen in `data/geo/zuerich_gemeinden_2026.gpkg`. Für jede Gemeinde stehen dort die BFS-Nummer, der Name und die Grenze im Koordinatensystem EPSG 2056.

Den [ganzen Download](https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/swissboundaries3d_2026-01/swissboundaries3d_2026-01_2056_5728.gpkg.zip) haben wir nicht ins Repository gelegt, weil er zu gross ist. Zürichsee und Greifensee gehören zu keiner Gemeinde und zählen deshalb nicht mit.

## Gemeindestand

Seit 2010 haben sich einige Gemeinden zusammengeschlossen. Damit wir alle Jahre vergleichen können, rechnet `src/clean.py` alle Werte auf den Gemeindestand vom 1. Januar 2026 um. Deshalb zeigen auch die Karten für 2024 die Grenzen von 2026.

Die Fläche einer Gemeinde bleibt über alle Jahre gleich. Die Dichte früherer Jahre bezieht sich also immer auf die heutigen Grenzen.

## Tests

Die Tests prüfen unter anderem, dass alle 160 Gemeinden in jedem Jahr vorkommen, keine Werte fehlen und die Anteile zusammen 100 % ergeben. Du startest sie im Projektordner mit diesem Befehl.

```bash
python -m pytest
```