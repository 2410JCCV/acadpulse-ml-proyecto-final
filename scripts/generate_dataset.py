"""Generador reproducible del conjunto de datos sintético de rendimiento académico.

Procedencia documentada:
- Generado de manera sintética con semilla fija (seed=42) para fines académicos.
- Simula 530 estudiantes base + 30 registros duplicados = 560 registros brutos y 15 columnas.
- Inyecta anomalías controladas (duplicados, valores nulos, registros fuera de rango y
  formatos inconsistentes) para validar el módulo automatizado de limpieza y transformación.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = BASE_DIR / "storage" / "raw" / "rendimiento_academico_raw.csv"

CARRERAS_VARIANTES = {
    "Ingeniería en Sistemas": [
        "Ingeniería en Sistemas",
        "ingenieria en sistemas",
        "  ING. SISTEMAS ",
        "Ing Sistemas",
    ],
    "Ciencia de Datos": [
        "Ciencia de Datos",
        "ciencia de datos",
        " CIENCIA DE DATOS ",
        "Lic. Ciencia de Datos",
    ],
    "Ingeniería Industrial": [
        "Ingeniería Industrial",
        "ingenieria industrial",
        "ING. INDUSTRIAL",
        " Ing Industrial ",
    ],
    "Administración de Empresas": [
        "Administración de Empresas",
        "administracion de empresas",
        "ADMIN. EMPRESAS",
        " Administracion ",
    ],
    "Contaduría Pública": [
        "Contaduría Pública",
        "contaduria publica",
        "CONTADURIA",
        " Contaduria Publica ",
    ],
}

MODALIDADES_VARIANTES = {
    "Presencial": ["Presencial", "presencial", " PRESENCIAL ", "Presencial "],
    "Híbrida": ["Híbrida", "hibrida", "HIBRIDA", " Híbrida "],
    "En Línea": ["En Línea", "en linea", "EN LÍNEA", "linea", "Online"],
}

TURNOS_VARIANTES = {
    "Matutino": ["Matutino", "matutino", " MATUTINO "],
    "Vespertino": ["Vespertino", "vespertino", " VESPERTINO "],
    "Nocturno": ["Nocturno", "nocturno", " NOCTURNO "],
}

BECAS_VARIANTES = {
    "Sí": ["Sí", "si", "SI", "Yes", "1"],
    "No": ["No", "no", "NO", "0"],
}


def _clamp(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))


def _format_date_inconsistent(d: date, rng: random.Random) -> str:
    r = rng.random()
    if r < 0.60:
        return d.strftime("%Y-%m-%d")
    if r < 0.82:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y/%m/%d")


def _format_numeric_inconsistent(
    val: float, rng: random.Random, allow_percent: bool = False
) -> str:
    rounded = round(val, 1)
    r = rng.random()
    if allow_percent and r < 0.14:
        return f"{rounded}%"
    if r < 0.25:
        return str(rounded).replace(".", ",")
    return str(rounded)


def generate_raw_dataset(output_path: Path = DEFAULT_OUTPUT, seed: int = 42) -> Path:
    """Genera el archivo CSV bruto con 560 filas y 15 columnas."""
    rng = random.Random(seed)
    carreras = list(CARRERAS_VARIANTES.keys())
    modalidades = list(MODALIDADES_VARIANTES.keys())
    turnos = list(TURNOS_VARIANTES.keys())

    start_date = date(2026, 1, 15)
    rows: list[dict[str, str]] = []

    base_count = 530
    for idx in range(1, base_count + 1):
        student_id = f"EST-{1000 + idx}"
        reg_date = start_date + timedelta(days=rng.randint(0, 180))
        carrera = rng.choice(carreras)
        semestre = rng.randint(1, 9)
        modalidad = rng.choices(modalidades, weights=[0.52, 0.28, 0.20], k=1)[0]
        turno = rng.choices(turnos, weights=[0.48, 0.34, 0.18], k=1)[0]
        edad = _clamp(int(rng.gauss(20 + semestre * 0.45, 2.0)), 17, 38)
        beca = "Sí" if rng.random() < 0.34 else "No"

        # Perfil latente de dedicación académica para correlaciones realistas
        dedication = rng.gauss(0.0, 1.0)
        if beca == "Sí":
            dedication += 0.35
        if modalidad == "En Línea":
            dedication -= 0.15

        asistencia = _clamp(81.0 + dedication * 11.5 + rng.gauss(0, 5.5), 35.0, 100.0)
        horas_estudio = _clamp(10.5 + dedication * 4.2 + rng.gauss(0, 2.5), 1.0, 30.0)
        tareas_pct = _clamp(77.0 + dedication * 13.5 + rng.gauss(0, 7.0), 20.0, 100.0)
        reprobadas_prev = int(
            _clamp(round(1.3 - dedication * 1.1 + rng.gauss(0, 0.8)), 0, 6)
        )

        base_grade = (
            32.0
            + 0.26 * asistencia
            + 0.24 * tareas_pct
            + 0.75 * horas_estudio
            - 3.4 * reprobadas_prev
            + (2.5 if beca == "Sí" else 0.0)
        )
        parcial_1 = _clamp(base_grade + rng.gauss(0, 7.5), 20.0, 100.0)
        parcial_2 = _clamp(base_grade + rng.gauss(0, 7.5), 20.0, 100.0)

        # Calificación final depende de desempeño general + variación natural del examen final
        calificacion_final = _clamp(
            0.34 * parcial_1
            + 0.36 * parcial_2
            + 0.16 * tareas_pct
            + 0.14 * asistencia
            - 1.6 * reprobadas_prev
            + rng.gauss(0, 5.8),
            15.0,
            100.0,
        )

        # Aplicar variaciones de formato realistas
        carrera_str = (
            rng.choice(CARRERAS_VARIANTES[carrera]) if rng.random() < 0.35 else carrera
        )
        modalidad_str = (
            rng.choice(MODALIDADES_VARIANTES[modalidad])
            if rng.random() < 0.35
            else modalidad
        )
        turno_str = (
            rng.choice(TURNOS_VARIANTES[turno]) if rng.random() < 0.25 else turno
        )
        beca_str = rng.choice(BECAS_VARIANTES[beca]) if rng.random() < 0.30 else beca

        rows.append(
            {
                "id_estudiante": student_id,
                "fecha_registro": _format_date_inconsistent(reg_date, rng),
                "edad": str(edad),
                "carrera": carrera_str,
                "semestre": str(semestre),
                "modalidad": modalidad_str,
                "turno": turno_str,
                "asistencia_pct": _format_numeric_inconsistent(
                    asistencia, rng, allow_percent=True
                ),
                "horas_estudio_sem": _format_numeric_inconsistent(horas_estudio, rng),
                "tareas_entregadas_pct": _format_numeric_inconsistent(
                    tareas_pct, rng, allow_percent=True
                ),
                "calificacion_parcial_1": _format_numeric_inconsistent(parcial_1, rng),
                "calificacion_parcial_2": _format_numeric_inconsistent(parcial_2, rng),
                "materias_reprobadas_prev": str(reprobadas_prev),
                "beca": beca_str,
                "calificacion_final": _format_numeric_inconsistent(
                    calificacion_final, rng
                ),
            }
        )

    # Inyectar 24 registros inválidos (fuera de dominio físico/académico)
    invalid_indices = rng.sample(range(base_count), 24)
    for i, row_idx in enumerate(invalid_indices):
        anomaly_type = i % 5
        if anomaly_type == 0:
            rows[row_idx]["edad"] = rng.choice(["-4", "135", "9"])
        elif anomaly_type == 1:
            rows[row_idx]["asistencia_pct"] = rng.choice(["145%", "-12", "210"])
        elif anomaly_type == 2:
            rows[row_idx]["calificacion_final"] = rng.choice(["-15", "118.5", "150"])
        elif anomaly_type == 3:
            rows[row_idx]["horas_estudio_sem"] = rng.choice(["-8", "95"])
        else:
            rows[row_idx]["semestre"] = rng.choice(["0", "-2", "25"])

    # Inyectar valores nulos recuperables en filas válidas
    valid_pool = [i for i in range(base_count) if i not in invalid_indices]
    null_columns = [
        "asistencia_pct",
        "horas_estudio_sem",
        "tareas_entregadas_pct",
        "calificacion_parcial_1",
        "calificacion_parcial_2",
        "modalidad",
        "turno",
    ]
    for _ in range(48):
        r_idx = rng.choice(valid_pool)
        col = rng.choice(null_columns)
        rows[r_idx][col] = rng.choice(["", "N/A", "null"])

    # Inyectar 30 duplicados (20 exactos y 10 por id_estudiante con ligera variación)
    dup_indices = rng.sample(valid_pool, 30)
    for j, d_idx in enumerate(dup_indices):
        copied = dict(rows[d_idx])
        if j >= 20:
            copied["turno"] = "Matutino"
        rows.append(copied)

    rng.shuffle(rows)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return output_path


if __name__ == "__main__":
    out = generate_raw_dataset()
    print(f"Dataset bruto generado exitosamente en: {out}")
