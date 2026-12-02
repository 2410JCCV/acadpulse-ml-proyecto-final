"""Motor AutoML de clasificación para predicción de riesgo de reprobación académica.

Entrena y compara automáticamente cuatro algoritmos distintos:
1. Logistic Regression
2. Random Forest Classifier
3. Gradient Boosting Classifier
4. Support Vector Machine (SVC)

Selecciona automáticamente el mejor modelo según F1-Score (desempate por ROC-AUC),
almacena el pipeline ganador con joblib y ejecuta predicciones reales sobre nuevos registros.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "storage" / "models" / "best_model.joblib"
DEFAULT_REPORT_PATH = BASE_DIR / "storage" / "models" / "model_report.json"

NUMERIC_FEATURES = [
    "edad",
    "semestre",
    "asistencia_pct",
    "horas_estudio_sem",
    "tareas_entregadas_pct",
    "calificacion_parcial_1",
    "calificacion_parcial_2",
    "materias_reprobadas_prev",
    "promedio_parciales",
    "indice_compromiso",
]

CATEGORICAL_FEATURES = [
    "carrera",
    "modalidad",
    "turno",
    "beca",
]

FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = "en_riesgo"


class AcademicAutoML:
    """Entrenamiento, comparación, selección automática y predicción de riesgo académico."""

    @staticmethod
    def build_preprocessor() -> ColumnTransformer:
        return ColumnTransformer(
            transformers=[
                ("num", StandardScaler(), NUMERIC_FEATURES),
                (
                    "cat",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    CATEGORICAL_FEATURES,
                ),
            ]
        )

    @staticmethod
    def get_candidate_models() -> dict[str, Any]:
        return {
            "Logistic Regression": LogisticRegression(
                max_iter=1000, C=1.0, random_state=42
            ),
            "Random Forest": RandomForestClassifier(
                n_estimators=180, max_depth=10, min_samples_leaf=2, random_state=42
            ),
            "Gradient Boosting": GradientBoostingClassifier(
                n_estimators=140, learning_rate=0.07, max_depth=3, random_state=42
            ),
            "Support Vector Machine (SVC)": SVC(
                kernel="rbf", C=1.5, probability=True, random_state=42
            ),
        }

    def train_and_select(
        self,
        df: pd.DataFrame,
        model_path: Path = DEFAULT_MODEL_PATH,
        report_path: Path = DEFAULT_REPORT_PATH,
        test_size: float = 0.2,
    ) -> dict[str, Any]:
        missing = [c for c in FEATURE_COLUMNS + [TARGET_COLUMN] if c not in df.columns]
        if missing:
            raise ValueError(
                f"Faltan columnas requeridas para entrenamiento ML: {missing}"
            )

        X = df[FEATURE_COLUMNS].copy()
        y = df[TARGET_COLUMN].astype(int).copy()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        candidates = self.get_candidate_models()
        results: list[dict[str, Any]] = []
        trained_pipelines: dict[str, Pipeline] = {}
        confusion_matrices: dict[str, list[list[int]]] = {}

        for name, estimator in candidates.items():
            pipeline = Pipeline(
                steps=[
                    ("preprocessor", self.build_preprocessor()),
                    ("classifier", estimator),
                ]
            )
            pipeline.fit(X_train, y_train)
            y_pred = pipeline.predict(X_test)
            y_proba = pipeline.predict_proba(X_test)[:, 1]

            metrics = {
                "model_name": name,
                "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
                "precision": round(
                    float(precision_score(y_test, y_pred, zero_division=0)), 4
                ),
                "recall": round(
                    float(recall_score(y_test, y_pred, zero_division=0)), 4
                ),
                "f1_score": round(
                    float(f1_score(y_test, y_pred, zero_division=0)), 4
                ),
                "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
            }
            results.append(metrics)
            trained_pipelines[name] = pipeline
            confusion_matrices[name] = confusion_matrix(
                y_test, y_pred, labels=[0, 1]
            ).tolist()

        # Ordenar y seleccionar automáticamente el mejor modelo por F1-Score y ROC-AUC
        results.sort(key=lambda r: (r["f1_score"], r["roc_auc"]), reverse=True)
        best_metrics = results[0]
        best_model_name = best_metrics["model_name"]
        best_pipeline = trained_pipelines[best_model_name]

        model_path = Path(model_path)
        report_path = Path(report_path)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.parent.mkdir(parents=True, exist_ok=True)

        joblib.dump(best_pipeline, model_path)

        report: dict[str, Any] = {
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "problem_type": "Clasificación binaria supervisada (Riesgo de Reprobación)",
            "target_column": TARGET_COLUMN,
            "input_features": {
                "numeric": NUMERIC_FEATURES,
                "categorical": CATEGORICAL_FEATURES,
            },
            "selection_criterion": "Mayor F1-Score (desempate por ROC-AUC)",
            "dataset_split": {
                "total_samples": int(len(df)),
                "train_samples": int(len(X_train)),
                "test_samples": int(len(X_test)),
                "test_size_ratio": test_size,
                "positive_class_rate_pct": round(float(y.mean() * 100), 2),
            },
            "best_model": best_model_name,
            "best_metrics": best_metrics,
            "confusion_matrix": confusion_matrices[best_model_name],
            "comparison_table": results,
            "model_path": str(model_path),
        }

        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return report

    @staticmethod
    def _build_recommendations(student: dict[str, Any], prob: float) -> list[str]:
        recs: list[str] = []
        if student["asistencia_pct"] < 75:
            recs.append(
                "Asistencia por debajo del 75%: activar seguimiento de tutoría y plan de regularización."
            )
        if student["tareas_entregadas_pct"] < 70:
            recs.append(
                "Baja entrega de tareas: programar calendario de entregas parciales supervisadas."
            )
        if student["promedio_parciales"] < 70:
            recs.append(
                "Promedio de parciales menor a 70: asignar asesorías académicas focalizadas antes del examen final."
            )
        if student["horas_estudio_sem"] < 6:
            recs.append(
                "Horas de estudio semanales bajas: recomendar sesiones estructuradas de al menos 8 h/semana."
            )
        if student["materias_reprobadas_prev"] >= 2:
            recs.append(
                "Historial con materias reprobadas previas: sugerir acompañamiento psicopedagógico preventivo."
            )
        if not recs:
            if prob >= 0.5:
                recs.append(
                    "Riesgo moderado detectado por combinación de variables: monitorear desempeño en el cierre del periodo."
                )
            else:
                recs.append(
                    "Perfil académico saludable: mantener hábitos actuales de asistencia, estudio y entrega de actividades."
                )
        return recs

    @classmethod
    def predict_student(
        cls,
        student_input: dict[str, Any],
        model_path: Path = DEFAULT_MODEL_PATH,
        report_path: Path = DEFAULT_REPORT_PATH,
    ) -> dict[str, Any]:
        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(
                "No existe un modelo entrenado todavía. Ejecuta primero el entrenamiento AutoML."
            )

        pipeline: Pipeline = joblib.load(model_path)

        parcial_1 = float(student_input["calificacion_parcial_1"])
        parcial_2 = float(student_input["calificacion_parcial_2"])
        asistencia = float(student_input["asistencia_pct"])
        tareas = float(student_input["tareas_entregadas_pct"])
        horas = float(student_input["horas_estudio_sem"])

        enriched = {
            "edad": int(student_input["edad"]),
            "semestre": int(student_input["semestre"]),
            "asistencia_pct": asistencia,
            "horas_estudio_sem": horas,
            "tareas_entregadas_pct": tareas,
            "calificacion_parcial_1": parcial_1,
            "calificacion_parcial_2": parcial_2,
            "materias_reprobadas_prev": int(student_input["materias_reprobadas_prev"]),
            "promedio_parciales": round((parcial_1 + parcial_2) / 2.0, 1),
            "indice_compromiso": round(
                0.40 * asistencia + 0.40 * tareas + 0.20 * min(horas * 5.0, 100.0), 1
            ),
            "carrera": str(student_input["carrera"]),
            "modalidad": str(student_input["modalidad"]),
            "turno": str(student_input["turno"]),
            "beca": str(student_input["beca"]),
        }

        input_df = pd.DataFrame([enriched])[FEATURE_COLUMNS]
        pred_class = int(pipeline.predict(input_df)[0])
        proba_risk = float(pipeline.predict_proba(input_df)[0, 1])

        if proba_risk >= 0.65:
            risk_level = "Alto"
        elif proba_risk >= 0.35:
            risk_level = "Moderado"
        else:
            risk_level = "Bajo"

        model_name = "Modelo Seleccionado"
        if Path(report_path).exists():
            rep = json.loads(Path(report_path).read_text(encoding="utf-8"))
            model_name = rep.get("best_model", model_name)

        return {
            "prediction": pred_class,
            "label": "En Riesgo de Reprobación" if pred_class == 1 else "Sin Riesgo (Aprobación Probable)",
            "risk_probability": round(proba_risk, 4),
            "risk_probability_pct": round(proba_risk * 100.0, 2),
            "risk_level": risk_level,
            "model_used": model_name,
            "computed_features": {
                "promedio_parciales": enriched["promedio_parciales"],
                "indice_compromiso": enriched["indice_compromiso"],
            },
            "recommendations": cls._build_recommendations(enriched, proba_risk),
        }
