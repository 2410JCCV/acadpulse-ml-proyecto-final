"""Pruebas de integración de endpoints FastAPI."""

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_health_endpoint_returns_instance_id() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["instance_id"]
    assert "X-Instance-ID" in resp.headers


def test_etl_train_and_predict_end_to_end() -> None:
    proc = client.post("/data/process")
    assert proc.status_code == 200
    assert proc.json()["report"]["after"]["rows"] >= 200

    train = client.post("/ml/train")
    assert train.status_code == 200
    ml_report = train.json()["report"]
    assert len(ml_report["comparison_table"]) == 4

    pred_resp = client.post(
        "/ml/predict",
        json={
            "edad": 20,
            "semestre": 4,
            "carrera": "Ciencia de Datos",
            "modalidad": "Presencial",
            "turno": "Matutino",
            "beca": "Sí",
            "asistencia_pct": 94.0,
            "horas_estudio_sem": 15.0,
            "tareas_entregadas_pct": 92.0,
            "calificacion_parcial_1": 89.0,
            "calificacion_parcial_2": 91.0,
            "materias_reprobadas_prev": 0,
        },
    )
    assert pred_resp.status_code == 200
    prediction = pred_resp.json()["prediction"]
    assert prediction["prediction"] in (0, 1)
    assert 0.0 <= prediction["risk_probability"] <= 1.0
