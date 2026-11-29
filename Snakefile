RAW_DIR = "data/raw"
OUTPUT_DIR = "data/processed"


rule all:
    input:
        f"{OUTPUT_DIR}/gemeinden.csv",
        f"{OUTPUT_DIR}/antriebsarten.csv"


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

# rules: alle requirement.txt dependencies installieren
# snakemake -n
# snakemake --cores 1
# snakemake --summary