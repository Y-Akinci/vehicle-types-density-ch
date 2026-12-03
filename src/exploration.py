"""Schritt 5: Grafiken, Karten, Analysebericht"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from .clean import ANALYSE_ENDJAHR, ANALYSE_STARTJAHR
from .transform import ANZAHL_GEMEINDEN, DICHTEKLASSEN, ausreisser_finden


# Pfade und feste Werte
PROJEKTVERZEICHNIS = Path(__file__).resolve().parents[1]
GRENZEN = PROJEKTVERZEICHNIS / "data" / "geo" / "zuerich_gemeinden_2026.gpkg"
GRENZEN_QUELLE = (
    "https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/"
    "swissboundaries3d_2026-01/swissboundaries3d_2026-01_2056_5728.gpkg.zip"
)
KOORDINATENSYSTEM = 2056  # Schweizer Landeskoordinaten LV95
FLUGHAFEN_GEMEINDEN = ["Kloten", "Opfikon", "Rümlang"]
QUELLE = "Daten BFS und swisstopo, eigene Berechnung"

# Vier Antriebsarten, alle Hybride zusammen
VIER_ANTRIEBE = {
    "Elektro": ["antrieb_elektrisch"],
    "Hybrid": ["antrieb_normal_hybrid", "antrieb_plugin_hybrid"],
    "Benzin": ["antrieb_benzin"],
    "Diesel": ["antrieb_diesel"],
}

# Feste Farben pro Antriebsart, farbenblind-tauglich
FARBEN = {"Elektro": "#2a78d6", "Hybrid": "#eb6834", "Benzin": "#1baf7a", "Diesel": "#eda100"}
GRAU = "#a3a29d"  # für das Vergleichsjahr 2010
TEXT = "#0b0b0b"
TEXT_GRAU = "#52514e"
BLAUVERLAUF = LinearSegmentedColormap.from_list("blau", ["#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])

# Stil für alle Grafiken
STIL = {
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.labelcolor": TEXT_GRAU,
    "axes.edgecolor": "#e5e4e0",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#e5e4e0",
    "xtick.color": TEXT_GRAU,
    "ytick.color": TEXT_GRAU,
    "lines.linewidth": 2,
    "legend.frameon": False,
}


# Hilfsfunktionen

def vier_anteile(gemeinden):
    """Anteile Elektro, Hybrid, Benzin, Diesel in % pro Gemeinde"""
    anteile = pd.DataFrame(index=gemeinden.index)
    for name, spalten in VIER_ANTRIEBE.items():
        anteile[name] = gemeinden[spalten].sum(axis=1) / gemeinden["pkw"] * 100
    return anteile


def spearman(x, y):
    """Spearman ρ = Korrelation der Ränge"""
    return x.rank().corr(y.rank())


def zahl(wert):
    """Zahl mit Tausendertrennzeichen, z. B. 1'620'020"""
    return f"{round(wert):,}".replace(",", "'")


def titel_und_quelle(fig, titel, untertitel):
    """Titel, Untertitel und Quelle"""
    hoehe = fig.get_figheight()
    fig.text(0.01, 1 - 0.1 / hoehe, titel, va="top", fontsize=13, fontweight="bold", color=TEXT)
    fig.text(0.01, 1 - 0.4 / hoehe, untertitel, va="top", color=TEXT_GRAU)
    fig.text(0.01, 0.005, QUELLE, va="bottom", fontsize=8, color=TEXT_GRAU)
    # Platz für Titel und Quelle
    fig.tight_layout(rect=(0, 0.04, 1, 1 - 0.75 / hoehe))


def speichern(fig, datei):
    """Als PNG speichern und schliessen"""
    fig.savefig(datei, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def linien_beschriften(ax, tabelle):
    """Name ans Ende jeder Linie"""
    for name in tabelle.columns:
        letzter_wert = tabelle[name].iloc[-1]
        ax.annotate(name, (tabelle.index[-1], letzter_wert), xytext=(6, 0),
                    textcoords="offset points", va="center", color=TEXT)


# Grafik 1: Antriebsanteile im Kanton

def grafik_antriebsanteile_kanton(antriebe, ordner):
    """Grafik 1: Antriebsanteile im Kanton"""
    tabelle = antriebe.pivot(index="Jahr", columns="Antriebsart", values="Fahrzeuge")
    alle_pkw = tabelle.sum(axis=1)

    # Anteile in %

    anteile = pd.DataFrame(index=tabelle.index)
    anteile["Elektro"] = tabelle["Elektrisch"] / alle_pkw * 100
    anteile["Hybrid"] = (tabelle["Normal-Hybrid"] + tabelle["Plug-in-Hybrid"]) / alle_pkw * 100
    anteile["Benzin"] = tabelle["Benzin"] / alle_pkw * 100
    anteile["Diesel"] = tabelle["Diesel"] / alle_pkw * 100

    fig, ax = plt.subplots(figsize=(9, 5.2))
    for name in FARBEN:
        ax.plot(anteile.index, anteile[name], color=FARBEN[name], label=name)
    linien_beschriften(ax, anteile)
    ax.set_ylabel("Anteil (%)")
    ax.set_ylim(0, 90)
    ax.set_xlim(ANALYSE_STARTJAHR, ANALYSE_ENDJAHR + 1.5)
    ax.set_xticks(range(ANALYSE_STARTJAHR, ANALYSE_ENDJAHR + 1, 2))
    titel_und_quelle(fig, "Benzin verliert, Hybrid und Elektro wachsen",
                     "Anteil an allen Personenwagen im Kanton Zürich")
    speichern(fig, ordner / "antriebsanteile_kanton.png")


# Grafik 2 und 3: Karten

def karte_zeichnen(karte, spalte, titel, untertitel, einheit, datei, logarithmisch=False):
    """Karte, Gemeinden nach Wert eingefärbt"""
    fig, ax = plt.subplots(figsize=(8, 8.4))
    # Log-Skala bei grosser Spannweite
    if logarithmisch:
        skala = LogNorm(vmin=karte[spalte].min(), vmax=karte[spalte].max())
        karte.plot(column=spalte, ax=ax, cmap=BLAUVERLAUF, norm=skala, legend=True,
                   edgecolor="white", linewidth=0.4, legend_kwds={"label": einheit, "shrink": 0.6})
        # Lesbare Zahlen statt 10² und 10³
        farbskala = fig.axes[-1]
        farbskala.minorticks_off()
        stufen = [100, 200, 500, 1000, 2000, 4000]
        farbskala.set_yticks(stufen, [zahl(stufe) for stufe in stufen])
    else:
        karte.plot(column=spalte, ax=ax, cmap=BLAUVERLAUF, legend=True,
                   edgecolor="white", linewidth=0.4, legend_kwds={"label": einheit, "shrink": 0.6})
    ax.set_axis_off()
    titel_und_quelle(fig, titel, untertitel)
    speichern(fig, datei)


def grafik_karten(aktuell, ordner):
    """Grafik 2 und 3: Karten Dichte und Autos pro Kopf"""
    # Grenzen einlesen und prüfen
    grenzen = gpd.read_file(GRENZEN, layer="gemeinden")
    if grenzen.crs.to_epsg() != KOORDINATENSYSTEM or len(grenzen) != ANZAHL_GEMEINDEN:
        raise ValueError(f"Erwartet werden {ANZAHL_GEMEINDEN} Gemeinden im Koordinatensystem {KOORDINATENSYSTEM}.")
    # Grenzen + Kennzahlen über BFS-Nummer
    karte = grenzen.merge(aktuell, left_on="bfs_nummer", right_on="gemeinde_nr", how="left", validate="one_to_one")
    if karte["einwohner"].isna().any():
        raise ValueError("Nicht alle Gemeinden konnten kartiert werden.")

    karte_zeichnen(
        karte, "einwohner_je_km2",
        "Am dichtesten wohnt man in Zürich und Umgebung",
        f"Einwohner pro km², {ANALYSE_ENDJAHR}",
        "Einwohner pro km²",
        ordner / f"karte_einwohnerdichte_{ANALYSE_ENDJAHR}.png",
        logarithmisch=True,
    )
    karte_zeichnen(
        karte, "pkw_je_1000_einwohner",
        "In der Stadt Zürich gibt es am wenigsten Autos pro Kopf",
        f"Autos pro 1'000 Einwohner, {ANALYSE_ENDJAHR}",
        "Autos pro 1'000 Einwohner",
        ordner / f"karte_pkw_{ANALYSE_ENDJAHR}.png",
    )


# Grafik 4: Streudiagramme Dichte und Antriebsanteil

def punkte_mit_trend(ax, dichte, anteil, jahr, farbe):
    """Punkte pro Gemeinde + Trendlinie"""
    ax.scatter(dichte, anteil, s=16, alpha=0.5, color=farbe, edgecolors="none")
    # Trendlinie auf Log-Achse
    steigung, achsenabschnitt = np.polyfit(np.log10(dichte), anteil, 1)
    x = np.array([dichte.min(), dichte.max()])
    y = steigung * np.log10(x) + achsenabschnitt
    ax.plot(x, y, color=farbe, label=f"{jahr}, ρ = {spearman(dichte, anteil):+.2f}")


def grafik_streudiagramme(gemeinden, ordner):
    """Grafik 4: Streudiagramme Dichte und Anteil, 2010 und 2024"""
    start = gemeinden[gemeinden["Jahr"] == ANALYSE_STARTJAHR]
    ende = gemeinden[gemeinden["Jahr"] == ANALYSE_ENDJAHR]

    fig, achsen = plt.subplots(2, 2, figsize=(10, 8.4), sharex=True)
    # Ein Feld pro Antriebsart, 2010 grau, 2024 farbig
    for ax, name in zip(achsen.flat, FARBEN):
        punkte_mit_trend(ax, start["einwohner_je_km2"], vier_anteile(start)[name], ANALYSE_STARTJAHR, GRAU)
        punkte_mit_trend(ax, ende["einwohner_je_km2"], vier_anteile(ende)[name], ANALYSE_ENDJAHR, FARBEN[name])
        ax.set_title(name)
        ax.set_xscale("log")
        ax.legend(fontsize=9, frameon=True, facecolor="white", edgecolor="none")
    # Achsentitel nur unten und links
    for ax in achsen[1]:
        ax.set_xlabel("Einwohner pro km² (log)")
    for ax in achsen[:, 0]:
        ax.set_ylabel("Anteil (%)")
    titel_und_quelle(fig, "Je dichter, desto mehr Hybride und weniger Benziner",
                     "Ein Punkt pro Gemeinde")
    speichern(fig, ordner / f"einwohnerdichte_und_antriebsanteile_{ANALYSE_STARTJAHR}_{ANALYSE_ENDJAHR}.png")


# Grafik 5: Spearman ρ über die Zeit

def spearman_pro_jahr(gemeinden):
    """Spearman ρ pro Jahr und Antriebsart"""
    zeilen = {}
    for jahr, gruppe in gemeinden.groupby("Jahr"):
        anteile = vier_anteile(gruppe)
        zeilen[jahr] = {name: spearman(gruppe["einwohner_je_km2"], anteile[name]) for name in FARBEN}
    return pd.DataFrame(zeilen).T


def grafik_spearman(gemeinden, ordner):
    """Grafik 5: Spearman ρ über die Zeit"""
    korrelation = spearman_pro_jahr(gemeinden)

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.axhline(0, color=TEXT_GRAU, linewidth=1)  # 0 = kein Zusammenhang
    for name in FARBEN:
        ax.plot(korrelation.index, korrelation[name], color=FARBEN[name], label=name)
    linien_beschriften(ax, korrelation)
    ax.set_ylabel("Spearman ρ")
    ax.set_ylim(-1, 1)
    ax.set_xlim(ANALYSE_STARTJAHR, ANALYSE_ENDJAHR + 1.5)
    ax.set_xticks(range(ANALYSE_STARTJAHR, ANALYSE_ENDJAHR + 1, 2))
    titel_und_quelle(fig, "Hybride hängen immer stärker mit der Dichte zusammen",
                     "Zusammenhang zwischen Dichte und Antriebsanteil")
    speichern(fig, ordner / "spearman_ueber_zeit.png")


# Grafik 6: Antriebsanteile nach Dichteklasse

def dichteklassen_bereiche(aktuell):
    """Min. und max. Dichte pro Dichteklasse"""
    return aktuell.groupby("dichteklasse", observed=True)["einwohner_je_km2"].agg(["min", "max"])


def median_pro_dichteklasse(gemeinden_eines_jahres):
    """Median der Anteile pro Dichteklasse"""
    anteile = vier_anteile(gemeinden_eines_jahres)
    return anteile.groupby(gemeinden_eines_jahres["dichteklasse"], observed=True).median()


def grafik_dichteklassen(gemeinden, ordner):
    """Grafik 6: Anteile nach Dichteklasse, 2010 und 2024"""
    start = gemeinden[gemeinden["Jahr"] == ANALYSE_STARTJAHR]
    ende = gemeinden[gemeinden["Jahr"] == ANALYSE_ENDJAHR]
    median_ende = median_pro_dichteklasse(ende).loc[DICHTEKLASSEN]
    median_start = median_pro_dichteklasse(start).loc[DICHTEKLASSEN]
    x = range(len(DICHTEKLASSEN))

    # Ein Feld pro Antriebsart, 2024 farbig, 2010 grau
    fig, achsen = plt.subplots(1, 4, figsize=(14, 4.6))
    for ax, name in zip(achsen, FARBEN):
        for median, jahr, farbe in [(median_ende, ANALYSE_ENDJAHR, FARBEN[name]),
                                    (median_start, ANALYSE_STARTJAHR, GRAU)]:
            ax.plot(x, median[name], marker="o", markersize=7, color=farbe)
            # Jahreszahl am letzten Punkt
            ax.annotate(str(jahr), (x[-1], median[name].iloc[-1]), xytext=(8, 0),
                        textcoords="offset points", va="center", color=TEXT_GRAU)
        ax.set_title(name)
        ax.set_xticks(x, ["tief", "mittel\ntief", "mittel\nhoch", "hoch"])
        ax.set_xlim(-0.3, len(DICHTEKLASSEN) - 0.3)
        ax.set_ylim(bottom=0)
    achsen[0].set_ylabel("Anteil (%, Median)")
    titel_und_quelle(fig, "In dichten Gemeinden gibt es mehr Hybride",
                     f"Median pro Dichteklasse, je {ANZAHL_GEMEINDEN // 4} Gemeinden")
    speichern(fig, ordner / "antriebsanteile_nach_dichteklasse.png")


# Tabellen für den Bericht

def markdown_tabelle(kopf, zeilen):
    """Markdown-Tabelle"""
    text = "| " + " | ".join(kopf) + " |\n"
    text += "| " + " | ".join("---" for _ in kopf) + " |\n"
    for zeile in zeilen:
        text += "| " + " | ".join(zeile) + " |\n"
    return text.strip()


def tabelle_kanton(antriebe):
    """Tabelle: Bestand und Anteil pro Antriebsart 2024"""
    bestand = antriebe[antriebe["Jahr"] == ANALYSE_ENDJAHR].set_index("Antriebsart")["Fahrzeuge"]
    gesamt = bestand.sum()
    werte = {
        "Elektro": bestand["Elektrisch"],
        "Hybrid": bestand["Normal-Hybrid"] + bestand["Plug-in-Hybrid"],
        "Benzin": bestand["Benzin"],
        "Diesel": bestand["Diesel"],
        "Sonstige": bestand["Sonstige"],
    }
    zeilen = [[name, zahl(wert), f"{wert / gesamt * 100:.1f} %"] for name, wert in werte.items()]
    return markdown_tabelle(["Antriebsart", "Personenwagen", "Anteil"], zeilen)


def tabelle_dichteklassen(aktuell):
    """Tabelle: Dichtebereich und Median pro Dichteklasse"""
    median = median_pro_dichteklasse(aktuell)
    bereiche = dichteklassen_bereiche(aktuell)
    zeilen = []
    for klasse in DICHTEKLASSEN:
        bereich = f"{zahl(bereiche.loc[klasse, 'min'])} bis {zahl(bereiche.loc[klasse, 'max'])}"
        anteile = [f"{median.loc[klasse, name]:.1f} %" for name in FARBEN]
        zeilen.append([klasse, bereich, *anteile])
    return markdown_tabelle(["Dichteklasse", "Einwohner pro km²", *FARBEN], zeilen)


def tabelle_ausreisser(aktuell):
    """Tabelle: Ausreisser pro Kennzahl"""
    # Alle Kennzahlen, Gemeindename als Index
    kennzahlen = vier_anteile(aktuell).add_prefix("Anteil ")
    kennzahlen.insert(0, "Einwohnerdichte", aktuell["einwohner_je_km2"])
    kennzahlen.insert(1, "Autos pro Kopf", aktuell["pkw_je_1000_einwohner"])
    kennzahlen.index = aktuell["Gemeinde"]

    # Ausreisser pro Kennzahl, grösster Wert zuerst
    zeilen = []
    for kennzahl in kennzahlen.columns:
        auffaellig = ausreisser_finden(kennzahlen[kennzahl]).sort_values(ascending=False)
        gemeinden = ", ".join(auffaellig.index) if len(auffaellig) > 0 else "keine"
        zeilen.append([kennzahl, gemeinden])
    return markdown_tabelle(["Kennzahl", "Auffällige Gemeinden"], zeilen)


def tabelle_robustheit(aktuell):
    """Tabelle: Spearman ρ mit und ohne Flughafengemeinden"""
    # Ohne Kloten, Opfikon, Rümlang
    ohne = aktuell[~aktuell["Gemeinde"].isin(FLUGHAFEN_GEMEINDEN)]
    zeilen = []
    groesste_abweichung = 0
    for name in FARBEN:
        mit_rho = spearman(aktuell["einwohner_je_km2"], vier_anteile(aktuell)[name])
        ohne_rho = spearman(ohne["einwohner_je_km2"], vier_anteile(ohne)[name])
        groesste_abweichung = max(groesste_abweichung, abs(mit_rho - ohne_rho))
        zeilen.append([name, f"{mit_rho:+.2f}", f"{ohne_rho:+.2f}"])
    tabelle = markdown_tabelle(["Antriebsart", "ρ mit allen Gemeinden", "ρ ohne Flughafengemeinden"], zeilen)
    return tabelle, groesste_abweichung


# Bericht

def bericht_schreiben(gemeinden, antriebe, datei):
    """Analysebericht als Markdown"""
    aktuell = gemeinden[gemeinden["Jahr"] == ANALYSE_ENDJAHR]
    autos = aktuell["pkw"].sum()
    einwohner = aktuell["einwohner"].sum()
    robustheit, abweichung = tabelle_robustheit(aktuell)
    start, ende = ANALYSE_STARTJAHR, ANALYSE_ENDJAHR

    # Zahlen für das Fazit
    rho = spearman_pro_jahr(gemeinden)
    median = median_pro_dichteklasse(aktuell)

    # Platzhalter in {} werden mit Zahlen gefüllt
    text = f"""# Analysebericht Kanton Zürich

## Daten

Wir betrachten die Personenwagen in den {ANZAHL_GEMEINDEN} Gemeinden des Kantons Zürich von {start} bis {ende}. Die Zahlen stammen aus den drei CSV-Dateien in `data/raw/`. Die Gemeindegrenzen kommen von [swisstopo]({GRENZEN_QUELLE}) und haben den Stand vom 1. Januar 2026.

Wir unterscheiden vier Antriebsarten. Elektro sind reine Elektroautos. Hybrid umfasst alle Benzin- und Dieselhybride, auch Plug-in-Hybride. Dazu kommen Benzin und Diesel. Gas, Wasserstoff und andere Antriebe zählen zum Gesamtbestand, wir zeigen sie aber nicht einzeln, weil sie zusammen nur etwa ein halbes Prozent ausmachen.

Die Einwohnerdichte gibt an, wie viele Menschen auf einem Quadratkilometer wohnen. In allen Grafiken hat jede Antriebsart dieselbe Farbe. Das Jahr {start} ist immer grau, damit {ende} im Vordergrund steht.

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

Im Jahr {ende} wohnen im Kanton {zahl(einwohner)} Menschen und es gibt {zahl(autos)} Personenwagen. Das sind {autos / einwohner * 1000:.0f} Autos pro 1'000 Einwohner.

![Anteile der Antriebsarten im Kanton Zürich](figures/antriebsanteile_kanton.png)

Benzin bleibt die häufigste Antriebsart, verliert aber seit {start} stetig an Anteil. Diesel nahm bis etwa 2018 zu und geht seither zurück. Hybride und Elektroautos waren lange kaum vorhanden und wachsen erst seit etwa 2018 deutlich.

{tabelle_kanton(antriebe)}

## Wo die Menschen dicht wohnen

![Karte der Einwohnerdichte](figures/karte_einwohnerdichte_{ende}.png)

Am dichtesten besiedelt sind die Stadt Zürich und die Gemeinden im Limmattal und im Glattal. Die Farbskala ist logarithmisch, weil die Dichte von etwa 70 bis fast 5'000 Einwohnern pro km² reicht.

## Autos pro Kopf

![Karte der Personenwagen pro 1'000 Einwohner](figures/karte_pkw_{ende}.png)

In dicht besiedelten Gemeinden gibt es weniger Autos pro Kopf, am wenigsten in der Stadt Zürich. Würden wir die Anzahl Elektroautos direkt vergleichen, hätten ländliche Gemeinden allein wegen der vielen Autos einen Vorsprung. Deshalb vergleichen wir in den folgenden Grafiken immer den Anteil einer Antriebsart am Bestand der Gemeinde. Kloten fällt durch besonders viele Autos auf, wahrscheinlich wegen der Mietwagen am Flughafen.

## Antriebsanteile und Dichte

![Einwohnerdichte und Antriebsanteile](figures/einwohnerdichte_und_antriebsanteile_{start}_{ende}.png)

Jeder Punkt ist eine Gemeinde. Die Linie zeigt den Trend. Spearman ρ zeigt, wie gut die Reihenfolge der Gemeinden nach Dichte mit ihrer Reihenfolge nach Anteil übereinstimmt. Ein Wert von +1 heisst, dass der Anteil mit der Dichte immer steigt, 0 heisst kein Zusammenhang und -1, dass er immer sinkt.

Im Jahr {ende} gibt es in dichten Gemeinden deutlich mehr Hybride und etwas weniger Benziner. Bei Elektro und Diesel ist der Zusammenhang schwach.

## Veränderung über die Zeit

![Spearman ρ über die Zeit](figures/spearman_ueber_zeit.png)

Der Zusammenhang zwischen Dichte und Hybridanteil wird seit etwa 2018 immer stärker. Diesel war {start} in dichten Gemeinden eher häufiger, heute ist es umgekehrt. Bei Benzin bleibt der Zusammenhang über die ganze Zeit leicht negativ. Beim Elektroanteil gibt es nie einen deutlichen Zusammenhang. Vor etwa 2015 gab es zudem so wenige Elektroautos, dass die Werte dort wenig aussagen.

## Antriebsanteile nach Dichteklasse

Wir teilen die Gemeinden nach ihrer Einwohnerdichte im Jahr {ende} in vier gleich grosse Gruppen mit je {ANZAHL_GEMEINDEN // 4} Gemeinden ein. Tief sind die am dünnsten besiedelten Gemeinden, hoch die am dichtesten besiedelten. Jede Gemeinde bleibt in allen Jahren in derselben Gruppe. Wir zeigen den Median statt des Durchschnitts, weil einzelne Ausreisser ihn kaum verschieben.

![Antriebsanteile nach Dichteklasse](figures/antriebsanteile_nach_dichteklasse.png)

{tabelle_dichteklassen(aktuell)}

Der Hybridanteil steigt von der tiefsten zur höchsten Dichteklasse klar an. Beim Elektroanteil liegen die drei dichteren Klassen fast gleichauf, nur die tiefste Klasse liegt etwas darunter.

## Ausreisser

Als Ausreisser zählt eine Gemeinde, wenn ihr Wert mehr als das 1.5-fache des Interquartilsabstands unter dem ersten oder über dem dritten Quartil liegt. Das ist dieselbe Regel, die auch ein Boxplot verwendet. Im Jahr {ende} fallen diese Gemeinden auf.

{tabelle_ausreisser(aktuell)}

Wir behalten alle Ausreisser, weil es echte Werte und keine Fehler sind. Gerade die dichten Gemeinden sind für unsere Frage wichtig. Damit sie das Ergebnis nicht verzerren, arbeiten wir mit dem Median und mit Spearman ρ, das nur die Reihenfolge der Gemeinden vergleicht. Zur Kontrolle berechnen wir ρ einmal mit allen Gemeinden und einmal ohne die Flughafengemeinden Kloten, Opfikon und Rümlang.

{robustheit}

Die grösste Abweichung beträgt {abweichung:.2f}. Die Ausreisser verändern das Ergebnis also kaum.

## Grenzen der Auswertung

- Alle früheren Werte sind auf den Gemeindestand 2026 umgerechnet. Die Fläche einer Gemeinde bleibt über alle Jahre gleich.
- Die Dichte bezieht sich auf die ganze Gemeindefläche, also auch auf Wald, Felder und kleinere Seen. Gemeinden mit viel Wald wirken dadurch weniger dicht, als sie im Siedlungsgebiet sind. Zürichsee und Greifensee gehören zu keiner Gemeinde und zählen nicht mit.
- Ein Auto ist dort eingelöst, wo der Halter wohnt oder seine Firma ihren Sitz hat, und nicht dort, wo es fährt. Miet-, Leasing- und Firmenwagen erklären die hohen Werte in Kloten, Opfikon und Rümlang rund um den Flughafen.
- In den ersten Jahren gab es kaum Elektroautos. {start} hatten 124 von {ANZAHL_GEMEINDEN} Gemeinden kein einziges, Plug-in-Hybride gibt es erst ab 2012. Vor etwa 2015 sagen Zusammenhänge mit Elektro deshalb wenig aus.
- Die Fahrzeugzahlen gelten für den 30. September, die Einwohnerzahlen für den 31. Dezember. Das betrifft nur die Autos pro Kopf und nicht die Anteile der Antriebsarten.
- Zürich und Winterthur haben zusammen 24 % aller Personenwagen im Kanton. Die Anteile für den ganzen Kanton hängen deshalb stark von diesen beiden Städten ab. Beim Vergleich der Gemeinden zählt dagegen jede Gemeinde gleich viel.
- Wir haben nur den Kanton Zürich untersucht. Für die ganze Schweiz können die Ergebnisse anders aussehen.
- Wir zählen, wie viele Autos es gibt, und nicht, wie viel sie fahren. Über Fahrleistung und Emissionen sagt die Auswertung nichts.

## Fazit

Unsere Frage war, ob die Anteile der Antriebsarten mit der Einwohnerdichte zusammenhängen und wie sich das von {start} bis {ende} verändert hat.

- **Ja, vor allem bei den Hybriden.** Je dichter eine Gemeinde besiedelt ist, desto höher ist ihr Hybridanteil. Spearman ρ liegt {ende} bei {rho.loc[ende, "Hybrid"]:+.2f}. In der höchsten Dichteklasse sind {median.loc["hoch", "Hybrid"]:.1f} % der Personenwagen Hybride, in der tiefsten {median.loc["tief", "Hybrid"]:.1f} %.
- **Benzin hat in dichten Gemeinden einen etwas kleineren Anteil** (ρ = {rho.loc[ende, "Benzin"]:+.2f}).
- **Bei Elektro gibt es kaum einen Zusammenhang** (ρ = {rho.loc[ende, "Elektro"]:+.2f}). Elektroautos sind in dichten Gemeinden nicht deutlich häufiger als auf dem Land.
- **Der Zusammenhang hat sich verändert.** Beim Hybridanteil wird er seit etwa 2018 deutlich stärker, von {rho.loc[2018, "Hybrid"]:+.2f} auf {rho.loc[ende, "Hybrid"]:+.2f}. Beim Diesel hat er sich umgedreht, von {rho.loc[start, "Diesel"]:+.2f} im Jahr {start} auf {rho.loc[ende, "Diesel"]:+.2f} im Jahr {ende}.
- **Die Ergebnisse sind stabil.** Ohne die Flughafengemeinden ändert sich ρ um höchstens {abweichung:.2f}.

Dicht besiedelte und ländliche Gemeinden unterscheiden sich also vor allem beim Hybridanteil und kaum beim Elektroanteil. Unsere Daten zeigen nur einen Zusammenhang und keine Ursache. Ob zum Beispiel Einkommen, Ladestationen oder Firmenwagen dahinterstecken, können wir damit nicht sagen. Ausserdem vergleichen wir Gemeinden und nicht einzelne Menschen.
"""
    datei.write_text(text, encoding="utf-8")


def erstelle_exploration(gemeinden, antriebe, output_dir=None):
    """Sechs Grafiken und Bericht in outputs/"""
    if output_dir is None:
        output_dir = PROJEKTVERZEICHNIS / "outputs"
    output_dir = Path(output_dir)
    ordner = output_dir / "figures"
    ordner.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(STIL)

    # Grafiken, dann Bericht
    aktuell = gemeinden[gemeinden["Jahr"] == ANALYSE_ENDJAHR]
    grafik_antriebsanteile_kanton(antriebe, ordner)
    grafik_karten(aktuell, ordner)
    grafik_streudiagramme(gemeinden, ordner)
    grafik_spearman(gemeinden, ordner)
    grafik_dichteklassen(gemeinden, ordner)
    bericht_schreiben(gemeinden, antriebe, output_dir / "analysebericht.md")
    return output_dir
