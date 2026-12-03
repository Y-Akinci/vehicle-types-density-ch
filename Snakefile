# Pipeline mit Snakemake
# snakemake -n         Testlauf
# snakemake --cores 1  ausführen

RAW_DIR = "data/raw"
OUTPUT_DIR = "data/processed"


# Ziel-Dateien
rule all:
    input:
        f"{OUTPUT_DIR}/gemeinden.csv",
        f"{OUTPUT_DIR}/antriebsarten.csv"


# Rohdaten -> bereinigte Daten, nur neu bei geänderten Rohdaten
rule datenpipeline:
    input:
        f"{RAW_DIR}/Antriebsarten_nach_Gemeinden.csv",
        f"{RAW_DIR}/Einwohner_nach_Gemeinden.csv",
        f"{RAW_DIR}/Geographische_Kennzahlen.csv",
    output:
        f"{OUTPUT_DIR}/gemeinden.csv",
        f"{OUTPUT_DIR}/antriebsarten.csv",
    run:
        from src.pipeline import run_pipeline

        run_pipeline(
            data_dir=RAW_DIR,
            output_dir=OUTPUT_DIR,
        )
