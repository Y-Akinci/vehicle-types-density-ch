"""Ganze Pipeline: laden, bereinigen, verbinden, berechnen, speichern"""

from pathlib import Path

from .clean import daten_bereinigen
from .exploration import erstelle_exploration
from .load import DATA_DIR, load_raw_data
from .merge import merge_dfs
from .transform import berechne_kennzahlen


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"


def run_pipeline(data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    """Rohdaten -> bereinigte CSV-Dateien in output_dir"""
    antrieb, einwohner, geo = load_raw_data(data_dir)
    antrieb, einwohner, geo = daten_bereinigen(antrieb, einwohner, geo)
    verbunden = merge_dfs(antrieb, einwohner, geo)
    gemeinden, antriebe = berechne_kennzahlen(verbunden)

    # Als CSV speichern
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    gemeinden.to_csv(output_dir / "gemeinden.csv", index=False)
    antriebe.to_csv(output_dir / "antriebsarten.csv", index=False)

    return gemeinden, antriebe


def main():
    """Pipeline, Grafiken und Bericht"""
    gemeinden, antriebe = run_pipeline()
    output_dir = erstelle_exploration(gemeinden, antriebe)
    print(f"Analyse abgeschlossen: {gemeinden['gemeinde_nr'].nunique()} Zuercher Gemeinden, "
          f"{gemeinden['Jahr'].nunique()} Jahre, {antriebe['Antriebsart'].nunique()} Antriebsarten.")
    print(f"Ergebnisse: {output_dir}")


if __name__ == "__main__":
    main()
