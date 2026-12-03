# Analysebericht Kanton Zürich

## Daten

Wir betrachten die Personenwagen in den 160 Gemeinden des Kantons Zürich von 2010 bis 2024. Die Zahlen stammen aus den drei CSV-Dateien in `data/raw/`. Die Gemeindegrenzen kommen von [swisstopo](https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/swissboundaries3d_2026-01/swissboundaries3d_2026-01_2056_5728.gpkg.zip) und haben den Stand vom 1. Januar 2026.

Wir unterscheiden vier Antriebsarten. Elektro sind reine Elektroautos. Hybrid umfasst alle Benzin- und Dieselhybride, auch Plug-in-Hybride. Dazu kommen Benzin und Diesel. Gas, Wasserstoff und andere Antriebe zählen zum Gesamtbestand, wir zeigen sie aber nicht einzeln, weil sie zusammen nur etwa ein halbes Prozent ausmachen.

Die Einwohnerdichte gibt an, wie viele Menschen auf einem Quadratkilometer wohnen. In allen Grafiken hat jede Antriebsart dieselbe Farbe. Das Jahr 2010 ist immer grau, damit 2024 im Vordergrund steht.

## Vorgehen

**Einlesen.** In den Dateien zu Fahrzeugen und Einwohnern steht jede Zeile in Anführungszeichen, und sie haben eine andere Zeichenkodierung als die Geodaten. Wir lesen sie deshalb mit angepasster Kodierung ein und entfernen die Anführungszeichen danach.

**Bereinigen.** Die Einwohnerdatei mischt Schweiz, Kantone, Bezirke und Gemeinden in einer Spalte. Wir behalten nur die Gemeinden. Bei den Fahrzeugen und Einwohnern steckt die BFS-Gemeindenummer im Gemeindenamen, dort lösen wir sie mit Regex heraus. Bei den Geodaten hat sie schon eine eigene Spalte. Fehlende Werte gibt es keine, die Pipeline bricht aber ab, falls doch einmal welche auftauchen.

**Gemeindestand.** Wegen Gemeindefusionen haben die drei Dateien nicht denselben Stand. Wir bringen alle auf den Stand vom 1. Januar 2026. Dafür fassen wir 26 alte Gemeindenummern zu 13 neuen zusammen und zählen ihre Werte zusammen.

**Verknüpfen.** Wir verbinden die Dateien über die BFS-Nummer mit einem Left Join, ausgehend von den Fahrzeugdaten. Mit `validate` prüfen wir, dass jede Gemeinde nur einmal Einwohner- und Geodaten hat, und mit `indicator`, dass jede Zeile einen Partner findet. Alle 162'470 Zeilen werden verknüpft. Die 41 Seen und 3 Gebiete ohne Einwohner aus den Geodaten fallen dabei automatisch weg.

**Umformen.** Wir behalten nur die Personenwagen im Kanton Zürich und bringen die Jahresspalten vom Wide- ins Long-Format. Danach berechnen wir für jede Gemeinde und jedes Jahr die Einwohnerdichte, die Anteile der Antriebsarten und die Dichteklasse.

**Was wir daraus gelernt haben**

- Der Gemeindename ist kein guter Schlüssel, weil er unterschiedlich geschrieben sein kann. Die BFS-Nummer ist eindeutig.
- Ohne einheitlichen Gemeindestand gehen bei einem Join Gemeinden verloren, ohne dass man es merkt. `validate` und `indicator` machen solche Fehler sichtbar.
- Null ist nicht dasselbe wie fehlend. In der Schweiz hat zum Beispiel Wachseldorn Einwohner, aber seit 2021 kein einziges Auto. Im Kanton Zürich hat jede Gemeinde in jedem Jahr Autos, deshalb lassen sich alle Anteile berechnen.
- Ausreisser wie die Flughafengemeinden sind echte Werte. Wir löschen sie nicht, sondern arbeiten mit Median und Spearman ρ, die kaum auf einzelne Werte reagieren.

## Antriebsarten im Kanton

Im Jahr 2024 wohnen im Kanton 1'620'020 Menschen und es gibt 763'711 Personenwagen. Das sind 471 Autos pro 1'000 Einwohner.

![Anteile der Antriebsarten im Kanton Zürich](figures/antriebsanteile_kanton.png)

Benzin bleibt die häufigste Antriebsart, verliert aber seit 2010 stetig an Anteil. Diesel nahm bis etwa 2018 zu und geht seither zurück. Hybride und Elektroautos waren lange kaum vorhanden und wachsen erst seit etwa 2018 deutlich.

| Antriebsart | Personenwagen | Anteil |
| --- | --- | --- |
| Elektro | 40'959 | 5.4 % |
| Hybrid | 83'222 | 10.9 % |
| Benzin | 441'458 | 57.8 % |
| Diesel | 194'083 | 25.4 % |
| Sonstige | 3'989 | 0.5 % |

## Wo die Menschen dicht wohnen

![Karte der Einwohnerdichte](figures/karte_einwohnerdichte_2024.png)

Am dichtesten besiedelt sind die Stadt Zürich und die Gemeinden im Limmattal und im Glattal. Die Farbskala ist logarithmisch, weil die Dichte von etwa 70 bis fast 5'000 Einwohnern pro km² reicht.

## Autos pro Kopf

![Karte der Personenwagen pro 1'000 Einwohner](figures/karte_pkw_2024.png)

In dicht besiedelten Gemeinden gibt es weniger Autos pro Kopf, am wenigsten in der Stadt Zürich. Würden wir die Anzahl Elektroautos direkt vergleichen, hätten ländliche Gemeinden allein wegen der vielen Autos einen Vorsprung. Deshalb vergleichen wir in den folgenden Grafiken immer den Anteil einer Antriebsart am Bestand der Gemeinde. Kloten fällt durch besonders viele Autos auf, wahrscheinlich wegen der Mietwagen am Flughafen.

## Antriebsanteile und Dichte

![Einwohnerdichte und Antriebsanteile](figures/einwohnerdichte_und_antriebsanteile_2010_2024.png)

Jeder Punkt ist eine Gemeinde. Die Linie zeigt den Trend. Spearman ρ zeigt, wie gut die Reihenfolge der Gemeinden nach Dichte mit ihrer Reihenfolge nach Anteil übereinstimmt. Ein Wert von +1 heisst, dass der Anteil mit der Dichte immer steigt, 0 heisst kein Zusammenhang und -1, dass er immer sinkt.

Im Jahr 2024 gibt es in dichten Gemeinden deutlich mehr Hybride und etwas weniger Benziner. Bei Elektro und Diesel ist der Zusammenhang schwach.

## Veränderung über die Zeit

![Spearman ρ über die Zeit](figures/spearman_ueber_zeit.png)

Der Zusammenhang zwischen Dichte und Hybridanteil wird seit etwa 2018 immer stärker. Diesel war 2010 in dichten Gemeinden eher häufiger, heute ist es umgekehrt. Bei Benzin bleibt der Zusammenhang über die ganze Zeit leicht negativ. Beim Elektroanteil gibt es nie einen deutlichen Zusammenhang. Vor etwa 2015 gab es zudem so wenige Elektroautos, dass die Werte dort wenig aussagen.

## Antriebsanteile nach Dichteklasse

Wir teilen die Gemeinden nach ihrer Einwohnerdichte im Jahr 2024 in vier gleich grosse Gruppen mit je 40 Gemeinden ein. Tief sind die am dünnsten besiedelten Gemeinden, hoch die am dichtesten besiedelten. Jede Gemeinde bleibt in allen Jahren in derselben Gruppe. Wir zeigen den Median statt des Durchschnitts, weil einzelne Ausreisser ihn kaum verschieben.

![Antriebsanteile nach Dichteklasse](figures/antriebsanteile_nach_dichteklasse.png)

| Dichteklasse | Einwohner pro km² | Elektro | Hybrid | Benzin | Diesel |
| --- | --- | --- | --- | --- | --- |
| tief | 74 bis 245 | 4.4 % | 7.2 % | 61.5 % | 26.5 % |
| mittel-tief | 252 bis 592 | 5.8 % | 8.7 % | 60.8 % | 24.1 % |
| mittel-hoch | 602 bis 1'166 | 5.3 % | 9.6 % | 60.0 % | 24.8 % |
| hoch | 1'216 bis 4'965 | 5.1 % | 10.9 % | 59.6 % | 24.7 % |

Der Hybridanteil steigt von der tiefsten zur höchsten Dichteklasse klar an. Beim Elektroanteil liegen die drei dichteren Klassen fast gleichauf, nur die tiefste Klasse liegt etwas darunter.

## Ausreisser

Als Ausreisser zählt eine Gemeinde, wenn ihr Wert mehr als das 1.5-fache des Interquartilsabstands unter dem ersten oder über dem dritten Quartil liegt. Das ist dieselbe Regel, die auch ein Boxplot verwendet. Im Jahr 2024 fallen diese Gemeinden auf.

| Kennzahl | Auffällige Gemeinden |
| --- | --- |
| Einwohnerdichte | Zürich, Opfikon, Kilchberg (ZH), Thalwil, Oberengstringen, Schlieren, Dietikon, Wallisellen, Geroldswil |
| Autos pro Kopf | Kloten, Zürich |
| Anteil Elektro | Aesch (ZH) |
| Anteil Hybrid | Opfikon, Rümlang, Kloten, Wallisellen, Dielsdorf |
| Anteil Benzin | Schleinikon, Truttikon, Dietikon, Otelfingen, Dielsdorf, Urdorf, Schwerzenbach, Kloten, Wallisellen, Schlieren, Rümlang, Opfikon |
| Anteil Diesel | Schlieren |

Wir behalten alle Ausreisser, weil es echte Werte und keine Fehler sind. Gerade die dichten Gemeinden sind für unsere Frage wichtig. Damit sie das Ergebnis nicht verzerren, arbeiten wir mit dem Median und mit Spearman ρ, das nur die Reihenfolge der Gemeinden vergleicht. Zur Kontrolle berechnen wir ρ einmal mit allen Gemeinden und einmal ohne die Flughafengemeinden Kloten, Opfikon und Rümlang.

| Antriebsart | ρ mit allen Gemeinden | ρ ohne Flughafengemeinden |
| --- | --- | --- |
| Elektro | +0.15 | +0.14 |
| Hybrid | +0.69 | +0.69 |
| Benzin | -0.32 | -0.30 |
| Diesel | -0.14 | -0.16 |

Die grösste Abweichung beträgt 0.02. Die Ausreisser verändern das Ergebnis also kaum.

## Grenzen der Auswertung

- Alle früheren Werte sind auf den Gemeindestand 2026 umgerechnet. Die Fläche einer Gemeinde bleibt über alle Jahre gleich.
- Die Dichte bezieht sich auf die ganze Gemeindefläche, also auch auf Wald, Felder und kleinere Seen. Gemeinden mit viel Wald wirken dadurch weniger dicht, als sie im Siedlungsgebiet sind. Zürichsee und Greifensee gehören zu keiner Gemeinde und zählen nicht mit.
- Ein Auto ist dort eingelöst, wo der Halter wohnt oder seine Firma ihren Sitz hat, und nicht dort, wo es fährt. Miet-, Leasing- und Firmenwagen erklären die hohen Werte in Kloten, Opfikon und Rümlang rund um den Flughafen.
- In den ersten Jahren gab es kaum Elektroautos. 2010 hatten 124 von 160 Gemeinden kein einziges, Plug-in-Hybride gibt es erst ab 2012. Vor etwa 2015 sagen Zusammenhänge mit Elektro deshalb wenig aus.
- Die Fahrzeugzahlen gelten für den 30. September, die Einwohnerzahlen für den 31. Dezember. Das betrifft nur die Autos pro Kopf und nicht die Anteile der Antriebsarten.
- Zürich und Winterthur haben zusammen 24 % aller Personenwagen im Kanton. Die Anteile für den ganzen Kanton hängen deshalb stark von diesen beiden Städten ab. Beim Vergleich der Gemeinden zählt dagegen jede Gemeinde gleich viel.
- Wir haben nur den Kanton Zürich untersucht. Für die ganze Schweiz können die Ergebnisse anders aussehen.
- Wir zählen, wie viele Autos es gibt, und nicht, wie viel sie fahren. Über Fahrleistung und Emissionen sagt die Auswertung nichts.

## Fazit

Unsere Frage war, ob die Anteile der Antriebsarten mit der Einwohnerdichte zusammenhängen und wie sich das von 2010 bis 2024 verändert hat.

- **Ja, vor allem bei den Hybriden.** Je dichter eine Gemeinde besiedelt ist, desto höher ist ihr Hybridanteil. Spearman ρ liegt 2024 bei +0.69. In der höchsten Dichteklasse sind 10.9 % der Personenwagen Hybride, in der tiefsten 7.2 %.
- **Benzin hat in dichten Gemeinden einen etwas kleineren Anteil** (ρ = -0.32).
- **Bei Elektro gibt es kaum einen Zusammenhang** (ρ = +0.15). Elektroautos sind in dichten Gemeinden nicht deutlich häufiger als auf dem Land.
- **Der Zusammenhang hat sich verändert.** Beim Hybridanteil wird er seit etwa 2018 deutlich stärker, von +0.28 auf +0.69. Beim Diesel hat er sich umgedreht, von +0.31 im Jahr 2010 auf -0.14 im Jahr 2024.
- **Die Ergebnisse sind stabil.** Ohne die Flughafengemeinden ändert sich ρ um höchstens 0.02.

Dicht besiedelte und ländliche Gemeinden unterscheiden sich also vor allem beim Hybridanteil und kaum beim Elektroanteil. Unsere Daten zeigen nur einen Zusammenhang und keine Ursache. Ob zum Beispiel Einkommen, Ladestationen oder Firmenwagen dahinterstecken, können wir damit nicht sagen. Ausserdem vergleichen wir Gemeinden und nicht einzelne Menschen.
