"""API REST de AcadPulse ML con soporte de escalado horizontal y trazabilidad de réplica."""

from __future__ import annotations

import json
import socket
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.data.etl import (
    AcademicDataPipeline,
    DEFAULT_CLEAN_PATH,
    DEFAULT_RAW_PATH,
)
from src.ml.automl import (
    AcademicAutoML,
    DEFAULT_MODEL_PATH,
    DEFAULT_REPORT_PATH,
)

ETL_REPORT_PATH = DEFAULT_CLEAN_PATH.parent / "etl_report.json"

app = FastAPI(
    title="AcadPulse ML API",
    description=(
        "Microservicio REST para procesamiento ETL, entrenamiento AutoML "
        "y predicción de riesgo de reprobación académica."
    ),
    version="1.0.0",
)


def _instance_id() -> str:
    return socket.gethostname()


def _ensure_clean_data() -> tuple[pd.DataFrame, dict[str, Any]]:
    if not DEFAULT_CLEAN_PATH.exists() or not ETL_REPORT_PATH.exists():
        res = AcademicDataPipeline().run(
            source=DEFAULT_RAW_PATH, output_path=DEFAULT_CLEAN_PATH
        )
        ETL_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        ETL_REPORT_PATH.write_text(
            json.dumps(res.report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return res.clean_df, res.report

    df = pd.read_csv(DEFAULT_CLEAN_PATH)
    report = json.loads(ETL_REPORT_PATH.read_text(encoding="utf-8"))
    return df, report


def _ensure_trained_model() -> dict[str, Any]:
    if not DEFAULT_MODEL_PATH.exists() or not DEFAULT_REPORT_PATH.exists():
        df, _ = _ensure_clean_data()
        return AcademicAutoML().train_and_select(
            df=df,
            model_path=DEFAULT_MODEL_PATH,
            report_path=DEFAULT_REPORT_PATH,
        )
    return json.loads(DEFAULT_REPORT_PATH.read_text(encoding="utf-8"))


class StudentPredictionRequest(BaseModel):
    edad: int = Field(..., ge=15, le=80, examples=[21])
    semestre: int = Field(..., ge=1, le=14, examples=[5])
    carrera: str = Field(..., examples=["Ingeniería en Sistemas"])
    modalidad: str = Field(..., examples=["Presencial"])
    turno: str = Field(..., examples=["Matutino"])
    beca: str = Field(..., examples=["Sí"])
    asistencia_pct: float = Field(..., ge=0.0, le=100.0, examples=[88.5])
    horas_estudio_sem: float = Field(..., ge=0.0, le=70.0, examples=[12.0])
    tareas_entregadas_pct: float = Field(..., ge=0.0, le=100.0, examples=[85.0])
    calificacion_parcial_1: float = Field(..., ge=0.0, le=100.0, examples=[82.0])
    calificacion_parcial_2: float = Field(..., ge=0.0, le=100.0, examples=[84.0])
    materias_reprobadas_prev: int = Field(..., ge=0, le=20, examples=[0])


@app.middleware("http")
async def add_instance_header(request, call_next):
    response = await call_next(request)
    response.headers["X-Instance-ID"] = _instance_id()
    return response


@app.get("/health")
def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "acadpulse-api",
        "instance_id": _instance_id(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/data/process")
def process_default_dataset() -> dict[str, Any]:
    if not DEFAULT_RAW_PATH.exists():
        raise HTTPException(
            status_code=404, detail="No se encontró el archivo CSV original en storage/raw."
        )
    res = AcademicDataPipeline().run(
        source=DEFAULT_RAW_PATH, output_path=DEFAULT_CLEAN_PATH
    )
    ETL_REPORT_PATH.write_text(
        json.dumps(res.report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "instance_id": _instance_id(),
        "report": res.report,
    }


@app.post("/data/upload")
async def upload_and_process_csv(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400, detail="Solo se permiten archivos en formato CSV."
        )
    content = await file.read()
    uploaded_raw_path = DEFAULT_RAW_PATH.parent / "uploaded_raw.csv"
    uploaded_raw_path.parent.mkdir(parents=True, exist_ok=True)
    uploaded_raw_path.write_bytes(content)

    try:
        res = AcademicDataPipeline().run(
            source=content, output_path=DEFAULT_CLEAN_PATH
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    ETL_REPORT_PATH.write_text(
        json.dumps(res.report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "instance_id": _instance_id(),
        "filename": file.filename,
        "report": res.report,
    }


@app.get("/data/report")
def get_etl_report() -> dict[str, Any]:
    _, report = _ensure_clean_data()
    return {
        "instance_id": _instance_id(),
        "report": report,
    }


@app.get("/data/clean")
def get_clean_data() -> dict[str, Any]:
    df, _ = _ensure_clean_data()
    return {
        "instance_id": _instance_id(),
        "rows": int(len(df)),
        "records": df.to_dict(orient="records"),
    }


@app.get("/data/download-clean")
def download_clean_csv() -> Response:
    _ensure_clean_data()
    return FileResponse(
        path=Path(DEFAULT_CLEAN_PATH),
        media_type="text/csv",
        filename="rendimiento_academico_limpio.csv",
    )


@app.post("/ml/train")
def train_models() -> dict[str, Any]:
    df, _ = _ensure_clean_data()
    report = AcademicAutoML().train_and_select(
        df=df,
        model_path=DEFAULT_MODEL_PATH,
        report_path=DEFAULT_REPORT_PATH,
    )
    return {
        "instance_id": _instance_id(),
        "report": report,
    }


@app.get("/ml/metrics")
def get_ml_metrics() -> dict[str, Any]:
    report = _ensure_trained_model()
    return {
        "instance_id": _instance_id(),
        "report": report,
    }


@app.post("/ml/predict")
def predict_risk(payload: StudentPredictionRequest) -> dict[str, Any]:
    _ensure_trained_model()
    result = AcademicAutoML.predict_student(
        student_input=payload.model_dump(),
        model_path=DEFAULT_MODEL_PATH,
        report_path=DEFAULT_REPORT_PATH,
    )
    return {
        "instance_id": _instance_id(),
        "prediction": result,
    }
