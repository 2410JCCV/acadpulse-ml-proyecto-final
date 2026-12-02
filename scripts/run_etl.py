"""Ejecutor CLI del pipeline ETL para generar el dataset limpio y reporte JSON."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.data.etl import AcademicDataPipeline, DEFAULT_CLEAN_PATH, DEFAULT_RAW_PATH


def main() -> None:
    pipeline = AcademicDataPipeline()
    result = pipeline.run(source=DEFAULT_RAW_PATH, output_path=DEFAULT_CLEAN_PATH)
    report_path = DEFAULT_CLEAN_PATH.parent / "etl_report.json"
    report_path.write_text(
        json.dumps(result.report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Datos limpios guardados en: {result.output_path}")
    print(
        f"Registros antes: {result.report['before']['rows']} -> "
        f"Registros válidos después: {result.report['after']['rows']}"
    )


if __name__ == "__main__":
    main()
