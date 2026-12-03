"""Pruebas unitarias para el módulo AutoML (entrenamiento, selección y predicción real)."""

from pathlib import Path

from scripts.generate_dataset import generate_raw_dataset
from src.data.etl import AcademicDataPipeline
from src.ml.automl import AcademicAutoML


def test_automl_trains_compares_selects_and_predicts_real_outcomes(
    tmp_path: Path,
) -> None:
    raw_file = tmp_path / "raw.csv"
    clean_file = tmp_path / "clean.csv"
    model_file = tmp_path / "best_model.joblib"
    report_file = tmp_path / "model_report.json"

    generate_raw_dataset(output_path=raw_file, seed=42)
    etl_res = AcademicDataPipeline().run(source=raw_file, output_path=clean_file)

    automl = AcademicAutoML()
    report = automl.train_and_select(
        df=etl_res.clean_df, model_path=model_file, report_path=report_file
    )

    assert model_file.exists()
    assert report_file.exists()
    assert len(report["comparison_table"]) == 4
    assert report["best_model"] == report["comparison_table"][0]["model_name"]
    assert report["best_metrics"]["f1_score"] >= 0.70

    # Predicción real para perfil de alto rendimiento (sin riesgo)
    low_risk_student = {
        "edad": 21,
        "semestre": 5,
        "carrera": "Ingeniería en Sistemas",
        "modalidad": "Presencial",
        "turno": "Matutino",
        "beca": "Sí",
        "asistencia_pct": 96.0,
        "horas_estudio_sem": 18.0,
        "tareas_entregadas_pct": 95.0,
        "calificacion_parcial_1": 92.0,
        "calificacion_parcial_2": 94.0,
        "materias_reprobadas_prev": 0,
    }
    pred_low = AcademicAutoML.predict_student(
        low_risk_student, model_path=model_file, report_path=report_file
    )

    # Predicción real para perfil crítico (en riesgo)
    high_risk_student = {
        "edad": 22,
        "semestre": 4,
        "carrera": "Ingeniería Industrial",
        "modalidad": "En Línea",
        "turno": "Nocturno",
        "beca": "No",
        "asistencia_pct": 52.0,
        "horas_estudio_sem": 2.5,
        "tareas_entregadas_pct": 40.0,
        "calificacion_parcial_1": 48.0,
        "calificacion_parcial_2": 45.0,
        "materias_reprobadas_prev": 4,
    }
    pred_high = AcademicAutoML.predict_student(
        high_risk_student, model_path=model_file, report_path=report_file
    )

    assert pred_low["prediction"] == 0
    assert pred_high["prediction"] == 1
    assert pred_high["risk_probability"] > pred_low["risk_probability"]
