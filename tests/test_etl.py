"""Pruebas unitarias para el pipeline ETL de rendimiento académico."""

from pathlib import Path

from scripts.generate_dataset import generate_raw_dataset
from src.data.etl import AcademicDataPipeline


def test_etl_cleans_anomalies_and_generates_valid_dataset(tmp_path: Path) -> None:
    raw_file = tmp_path / "raw.csv"
    clean_file = tmp_path / "clean.csv"
    generate_raw_dataset(output_path=raw_file, seed=42)

    pipeline = AcademicDataPipeline()
    result = pipeline.run(source=raw_file, output_path=clean_file)

    assert clean_file.exists()
    assert len(result.clean_df) >= 200
    assert result.clean_df.shape[1] >= 15

    # Calidad final garantizada
    assert result.report["after"]["missing_values"] == 0
    assert result.report["after"]["exact_duplicates"] == 0
    assert result.report["after"]["id_duplicates"] == 0

    # Detección de problemas en el dataset original
    assert result.report["before"]["missing_values"] > 0
    assert result.report["before"]["id_duplicates"] > 0
    assert result.report["before"]["format_inconsistencies"] > 0
    assert result.report["cleaning_summary"]["invalid_records_removed"] > 0

    # Verificación de las 5 transformaciones automatizadas y columnas derivadas
    assert len(result.report["transformations"]) >= 4
    for col in (
        "promedio_parciales",
        "indice_compromiso",
        "nivel_desempeno",
        "en_riesgo",
    ):
        assert col in result.clean_df.columns

    # Dominios válidos
    assert result.clean_df["edad"].between(15, 80).all()
    assert result.clean_df["asistencia_pct"].between(0, 100).all()
    assert result.clean_df["calificacion_final"].between(0, 100).all()
    assert set(result.clean_df["en_riesgo"].unique()).issubset({0, 1})
