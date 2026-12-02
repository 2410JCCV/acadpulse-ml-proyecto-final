"""Pipeline automatizado de importación, limpieza y transformación de datos académicos."""

from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_RAW_PATH = BASE_DIR / "storage" / "raw" / "rendimiento_academico_raw.csv"
DEFAULT_CLEAN_PATH = (
    BASE_DIR / "storage" / "processed" / "rendimiento_academico_limpio.csv"
)

REQUIRED_COLUMNS = [
    "id_estudiante",
    "fecha_registro",
    "edad",
    "carrera",
    "semestre",
    "modalidad",
    "turno",
    "asistencia_pct",
    "horas_estudio_sem",
    "tareas_entregadas_pct",
    "calificacion_parcial_1",
    "calificacion_parcial_2",
    "materias_reprobadas_prev",
    "beca",
    "calificacion_final",
]

NULL_TOKENS = {"", "na", "n/a", "null", "none", "nan", "-"}

CARRERA_MAP = {
    "ingenieria en sistemas": "Ingeniería en Sistemas",
    "ing. sistemas": "Ingeniería en Sistemas",
    "ing sistemas": "Ingeniería en Sistemas",
    "sistemas": "Ingeniería en Sistemas",
    "ciencia de datos": "Ciencia de Datos",
    "lic. ciencia de datos": "Ciencia de Datos",
    "ingenieria industrial": "Ingeniería Industrial",
    "ing. industrial": "Ingeniería Industrial",
    "ing industrial": "Ingeniería Industrial",
    "administracion de empresas": "Administración de Empresas",
    "admin. empresas": "Administración de Empresas",
    "administracion": "Administración de Empresas",
    "contaduria publica": "Contaduría Pública",
    "contaduria": "Contaduría Pública",
}

MODALIDAD_MAP = {
    "presencial": "Presencial",
    "hibrida": "Híbrida",
    "en linea": "En Línea",
    "linea": "En Línea",
    "online": "En Línea",
}

TURNO_MAP = {
    "matutino": "Matutino",
    "vespertino": "Vespertino",
    "nocturno": "Nocturno",
}

BECA_MAP = {
    "si": "Sí",
    "yes": "Sí",
    "1": "Sí",
    "true": "Sí",
    "no": "No",
    "0": "No",
    "false": "No",
}

NUMERIC_RANGES: dict[str, tuple[float, float]] = {
    "edad": (15.0, 80.0),
    "semestre": (1.0, 14.0),
    "asistencia_pct": (0.0, 100.0),
    "horas_estudio_sem": (0.0, 70.0),
    "tareas_entregadas_pct": (0.0, 100.0),
    "calificacion_parcial_1": (0.0, 100.0),
    "calificacion_parcial_2": (0.0, 100.0),
    "materias_reprobadas_prev": (0.0, 20.0),
    "calificacion_final": (0.0, 100.0),
}

NUMERIC_COLUMNS = list(NUMERIC_RANGES.keys())
CATEGORICAL_COLUMNS = ["carrera", "modalidad", "turno", "beca"]


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _normalize_key(val: Any) -> str | None:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    cleaned = re.sub(r"\s+", " ", str(val).strip())
    if cleaned.lower() in NULL_TOKENS:
        return None
    return _strip_accents(cleaned).lower()


def _parse_numeric(val: Any) -> float:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return np.nan
    s = str(val).strip()
    if s.lower() in NULL_TOKENS:
        return np.nan
    s = s.replace("%", "").replace(",", ".").strip()
    try:
        return float(s)
    except ValueError:
        return np.nan


def _parse_date_iso(val: Any) -> str | None:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).strip()
    if s.lower() in NULL_TOKENS:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def _map_category(val: Any, mapping: dict[str, str]) -> str | None:
    key = _normalize_key(val)
    if key is None:
        return None
    return mapping.get(key, str(val).strip().title())


@dataclass
class ETLResult:
    clean_df: pd.DataFrame
    report: dict[str, Any]
    output_path: Path | None = None


class AcademicDataPipeline:
    """Pipeline ETL completo para datos de rendimiento académico."""

    @staticmethod
    def load_raw_csv(source: Path | str | bytes) -> pd.DataFrame:
        if isinstance(source, bytes):
            df = pd.read_csv(
                io.BytesIO(source), dtype=str, keep_default_na=False, encoding="utf-8"
            )
        else:
            df = pd.read_csv(
                source, dtype=str, keep_default_na=False, encoding="utf-8"
            )
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(
                f"El archivo CSV no contiene las columnas requeridas: {missing_cols}"
            )
        return df

    @staticmethod
    def _count_format_inconsistencies(raw_df: pd.DataFrame) -> int:
        issues = 0
        # Fechas no ISO
        iso_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
        for v in raw_df["fecha_registro"]:
            s = str(v).strip()
            if s.lower() not in NULL_TOKENS and not iso_pattern.match(s):
                issues += 1

        # Porcentajes o comas decimales en numéricos
        for col in NUMERIC_COLUMNS:
            for v in raw_df[col]:
                s = str(v).strip()
                if "%" in s or "," in s:
                    issues += 1

        # Categorías fuera de etiqueta canónica
        canonical_sets = {
            "carrera": set(CARRERA_MAP.values()),
            "modalidad": set(MODALIDAD_MAP.values()),
            "turno": set(TURNO_MAP.values()),
            "beca": set(BECA_MAP.values()),
        }
        for col, canon in canonical_sets.items():
            for v in raw_df[col]:
                s = str(v)
                if s.strip().lower() not in NULL_TOKENS and s not in canon:
                    issues += 1
        return issues

    def run(
        self,
        source: Path | str | bytes = DEFAULT_RAW_PATH,
        output_path: Path | None = DEFAULT_CLEAN_PATH,
    ) -> ETLResult:
        raw_df = self.load_raw_csv(source)

        # Auditoría inicial sobre datos brutos
        raw_nulls = int(
            raw_df.apply(
                lambda col: col.map(
                    lambda x: str(x).strip().lower() in NULL_TOKENS
                )
            )
            .sum()
            .sum()
        )
        raw_exact_dups = int(raw_df.duplicated().sum())
        raw_id_dups = int(raw_df.duplicated(subset=["id_estudiante"]).sum())
        format_inconsistencies = self._count_format_inconsistencies(raw_df)
        raw_sample = raw_df.head(8).to_dict(orient="records")

        df = raw_df.copy()

        # Transformación 1: Normalización de texto y homologación de categorías
        df["id_estudiante"] = df["id_estudiante"].astype(str).str.strip().str.upper()
        df["carrera"] = df["carrera"].map(lambda v: _map_category(v, CARRERA_MAP))
        df["modalidad"] = df["modalidad"].map(lambda v: _map_category(v, MODALIDAD_MAP))
        df["turno"] = df["turno"].map(lambda v: _map_category(v, TURNO_MAP))
        df["beca"] = df["beca"].map(lambda v: _map_category(v, BECA_MAP))

        # Transformación 2: Estandarización de tipos numéricos y fechas ISO
        df["fecha_registro"] = df["fecha_registro"].map(_parse_date_iso)
        for col in NUMERIC_COLUMNS:
            df[col] = df[col].map(_parse_numeric)

        # Eliminación de duplicados exactos y por id_estudiante
        before_dedup = len(df)
        df = df.drop_duplicates().drop_duplicates(
            subset=["id_estudiante"], keep="first"
        )
        duplicates_removed = before_dedup - len(df)

        # Detección y eliminación de registros físicamente inválidos (fuera de dominio)
        invalid_mask = pd.Series(False, index=df.index)
        for col, (low, high) in NUMERIC_RANGES.items():
            col_invalid = df[col].notna() & ((df[col] < low) | (df[col] > high))
            invalid_mask |= col_invalid

        # Sin calificación final válida o fecha inválida no se puede conservar el registro
        invalid_mask |= df["calificacion_final"].isna() | df["fecha_registro"].isna()

        invalid_removed = int(invalid_mask.sum())
        df = df.loc[~invalid_mask].copy()

        # Transformación 3: Imputación estadística de valores nulos recuperables
        imputed_count = 0
        for col in NUMERIC_COLUMNS:
            n_missing = int(df[col].isna().sum())
            if n_missing > 0:
                df[col] = df[col].fillna(round(float(df[col].median()), 1))
                imputed_count += n_missing

        for col in CATEGORICAL_COLUMNS:
            n_missing = int(df[col].isna().sum())
            if n_missing > 0:
                mode_val = df[col].mode(dropna=True)
                fill_val = mode_val.iloc[0] if not mode_val.empty else "No especificado"
                df[col] = df[col].fillna(fill_val)
                imputed_count += n_missing

        # Conversión de tipos enteros y redondeo limpio
        for int_col in ("edad", "semestre", "materias_reprobadas_prev"):
            df[int_col] = df[int_col].round().astype(int)
        for float_col in (
            "asistencia_pct",
            "horas_estudio_sem",
            "tareas_entregadas_pct",
            "calificacion_parcial_1",
            "calificacion_parcial_2",
            "calificacion_final",
        ):
            df[float_col] = df[float_col].round(1)

        # Transformación 4: Ingeniería de características (variables derivadas)
        df["promedio_parciales"] = (
            (df["calificacion_parcial_1"] + df["calificacion_parcial_2"]) / 2.0
        ).round(1)
        df["indice_compromiso"] = (
            0.40 * df["asistencia_pct"]
            + 0.40 * df["tareas_entregadas_pct"]
            + 0.20 * np.minimum(df["horas_estudio_sem"] * 5.0, 100.0)
        ).round(1)

        # Transformación 5: Discretización de desempeño y variable objetivo binaria
        df["nivel_desempeno"] = np.select(
            [df["calificacion_final"] >= 85.0, df["calificacion_final"] >= 70.0],
            ["Excelente", "Satisfactorio"],
            default="En Riesgo",
        )
        df["en_riesgo"] = (
            (df["calificacion_final"] < 70.0) | (df["asistencia_pct"] < 75.0)
        ).astype(int)

        df = df.sort_values("id_estudiante").reset_index(drop=True)

        saved_path: Path | None = None
        if output_path is not None:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False, encoding="utf-8")
            saved_path = output_path

        report: dict[str, Any] = {
            "before": {
                "rows": int(len(raw_df)),
                "columns": int(len(raw_df.columns)),
                "missing_values": raw_nulls,
                "exact_duplicates": raw_exact_dups,
                "id_duplicates": raw_id_dups,
                "invalid_records": invalid_removed,
                "format_inconsistencies": format_inconsistencies,
                "sample_rows": raw_sample,
            },
            "after": {
                "rows": int(len(df)),
                "columns": int(len(df.columns)),
                "missing_values": int(df.isna().sum().sum()),
                "exact_duplicates": int(df.duplicated().sum()),
                "id_duplicates": int(df.duplicated(subset=["id_estudiante"]).sum()),
                "avg_final_grade": round(float(df["calificacion_final"].mean()), 2),
                "approval_rate_pct": round(
                    float((df["calificacion_final"] >= 70.0).mean() * 100), 2
                ),
                "risk_rate_pct": round(float(df["en_riesgo"].mean() * 100), 2),
                "sample_rows": df.head(8).to_dict(orient="records"),
            },
            "cleaning_summary": {
                "duplicates_removed": int(duplicates_removed),
                "invalid_records_removed": int(invalid_removed),
                "missing_values_imputed": int(imputed_count),
                "format_inconsistencies_fixed": int(format_inconsistencies),
                "new_columns_created": [
                    "promedio_parciales",
                    "indice_compromiso",
                    "nivel_desempeno",
                    "en_riesgo",
                ],
            },
            "transformations": [
                {
                    "id": 1,
                    "name": "Normalización de texto y homologación categórica",
                    "description": (
                        "Eliminación de espacios extra, normalización de acentos/mayúsculas "
                        "y mapeo canónico de carrera, modalidad, turno y beca."
                    ),
                },
                {
                    "id": 2,
                    "name": "Estandarización numérica y de fechas ISO",
                    "description": (
                        "Eliminación de símbolos '%', conversión de comas decimales a punto "
                        "y unificación de fechas mixtas al estándar YYYY-MM-DD."
                    ),
                },
                {
                    "id": 3,
                    "name": "Depuración de duplicados, inválidos e imputación estadística",
                    "description": (
                        "Eliminación de registros repetidos o fuera de rango válido e "
                        "imputación por mediana (numéricas) y moda (categóricas)."
                    ),
                },
                {
                    "id": 4,
                    "name": "Ingeniería de características académicas",
                    "description": (
                        "Cálculo automático de promedio_parciales e indice_compromiso "
                        "ponderando asistencia, tareas y horas de estudio."
                    ),
                },
                {
                    "id": 5,
                    "name": "Discretización de desempeño y variable objetivo",
                    "description": (
                        "Generación de nivel_desempeno (Excelente/Satisfactorio/En Riesgo) "
                        "y variable objetivo binaria en_riesgo para Machine Learning."
                    ),
                },
            ],
            "output_path": str(saved_path) if saved_path else None,
        }

        return ETLResult(clean_df=df, report=report, output_path=saved_path)
