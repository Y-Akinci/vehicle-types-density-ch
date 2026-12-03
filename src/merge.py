"""Schritt 3: Tabellen über BFS-Nummer verbinden"""


def merge_dfs(antrieb, einwohner, geo):
    """Left Join von Antriebsarten, Einwohnern und Geodaten"""
    # Nur benötigte Spalten der Geodaten
    geo = geo[["gemeinde_nr", "GDENAME", "AREA_HA", "KTNR", "KTNAME"]]

    # Fahrzeuge + Einwohner
    verbunden = antrieb.merge(
        einwohner,
        on="gemeinde_nr",
        how="left",
        validate="many_to_one",
        indicator="_einwohner_merge",
    )
    # Abbruch bei fehlenden Einwohnerdaten
    if (verbunden["_einwohner_merge"] == "left_only").any():
        raise ValueError("Für einige Antriebszeilen fehlen Einwohnerdaten.")

    # + Geodaten, gleiche Prüfung
    verbunden = verbunden.merge(
        geo,
        on="gemeinde_nr",
        how="left",
        validate="many_to_one",
        indicator="_geo_merge",
    )
    # Abbruch bei fehlenden Geodaten
    if (verbunden["_geo_merge"] == "left_only").any():
        raise ValueError("Für einige Antriebszeilen fehlen Geografiedaten.")

    # Hilfsspalten von indicator entfernen
    return verbunden.drop(columns=["_einwohner_merge", "_geo_merge"])
