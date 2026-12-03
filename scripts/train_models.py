"""Ejecutor CLI del módulo AutoML: entrena, compara y almacena el mejor modelo."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.data.etl import AcademicDataPipeline, DEFAULT_CLEAN_PATH, DEFAULT_RAW_PATH
from src.ml.automl import AcademicAutoML, DEFAULT_MODEL_PATH, DEFAULT_REPORT_PATH


def main() -> None:
    if not DEFAULT_CLEAN_PATH.exists():
        AcademicDataPipeline().run(
            source=DEFAULT_RAW_PATH, output_path=DEFAULT_CLEAN_PATH
        )

    df = pd.read_csv(DEFAULT_CLEAN_PATH)
    automl = AcademicAutoML()
    report = automl.train_and_select(
        df=df, model_path=DEFAULT_MODEL_PATH, report_path=DEFAULT_REPORT_PATH
    )
    print(f"Mejor modelo seleccionado: {report['best_model']}")
    print(f"Métricas ganadoras: {report['best_metrics']}")
    print(f"Modelo guardado en: {report['model_path']}")


if __name__ == "__main__":
    main()
