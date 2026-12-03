"""Dashboard interactivo AcadPulse ML (Streamlit + Plotly + FastAPI)."""

from __future__ import annotations

import os
import time
from collections import Counter
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

from src.dashboard.reports import (
    export_csv_bytes,
    export_excel_bytes,
    export_pdf_bytes,
)

API_URL = os.getenv("API_URL", "http://nginx:80").rstrip("/")

st.set_page_config(
    page_title="AcadPulse ML | Rendimiento Académico",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .metric-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
        color: #ffffff;
        padding: 1.25rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .metric-banner h1 { margin: 0; font-size: 1.85rem; color: #ffffff; }
    .metric-banner p { margin: 0.35rem 0 0 0; color: #cbd5e1; font-size: 0.96rem; }
    .replica-badge {
        display: inline-block;
        background-color: #0ea5e9;
        color: #0f172a;
        font-weight: 700;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_get(path: str, timeout: int = 20) -> dict[str, Any]:
    resp = requests.get(f"{API_URL}{path}", timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def api_post(path: str, json_data: dict[str, Any] | None = None, timeout: int = 60) -> dict[str, Any]:
    resp = requests.post(f"{API_URL}{path}", json=json_data, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


@st.cache_data(ttl=30, show_spinner=False)
def load_clean_dataset() -> tuple[pd.DataFrame, str]:
    payload = api_get("/data/clean")
    df = pd.DataFrame(payload["records"])
    return df, payload.get("instance_id", "desconocido")


@st.cache_data(ttl=30, show_spinner=False)
def load_etl_report() -> tuple[dict[str, Any], str]:
    payload = api_get("/data/report")
    return payload["report"], payload.get("instance_id", "desconocido")


@st.cache_data(ttl=30, show_spinner=False)
def load_ml_report() -> tuple[dict[str, Any], str]:
    payload = api_get("/ml/metrics")
    return payload["report"], payload.get("instance_id", "desconocido")


# Encabezado principal
st.markdown(
    """
    <div class="metric-banner">
        <h1>AcadPulse ML — Análisis de Rendimiento Académico y Riesgo de Reprobación</h1>
        <p>Pipeline ETL automatizado · Dashboard interactivo Plotly · AutoML (4 algoritmos) · Microservicios Docker escalables</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Conexión inicial con la API balanceada
try:
    health = api_get("/health", timeout=8)
    clean_df, data_instance = load_clean_dataset()
    etl_report, _ = load_etl_report()
    ml_report, _ = load_ml_report()
except Exception as exc:
    st.error(
        f"No se pudo conectar con el servicio API en `{API_URL}`. "
        f"Verifica que los contenedores Docker estén activos. Detalle: {exc}"
    )
    st.stop()

# Barra lateral: Estado de servicios y 4 filtros interactivos
with st.sidebar:
    st.header("Panel de Control")
    st.success(f"API Activa · Réplica: `{health['instance_id']}`")
    st.caption(f"Endpoint interno: `{API_URL}`")
    st.divider()

    st.subheader("Filtros Interactivos")
    carreras_opts = sorted(clean_df["carrera"].dropna().unique().tolist())
    semestres_opts = sorted(clean_df["semestre"].dropna().astype(int).unique().tolist())
    modalidades_opts = sorted(clean_df["modalidad"].dropna().unique().tolist())
    turnos_opts = sorted(clean_df["turno"].dropna().unique().tolist())

    sel_carreras = st.multiselect(
        "1. Carrera", options=carreras_opts, default=carreras_opts
    )
    sel_semestres = st.slider(
        "2. Rango de Semestre",
        min_value=int(min(semestres_opts)),
        max_value=int(max(semestres_opts)),
        value=(int(min(semestres_opts)), int(max(semestres_opts))),
    )
    sel_modalidades = st.multiselect(
        "3. Modalidad", options=modalidades_opts, default=modalidades_opts
    )
    sel_turnos = st.multiselect(
        "4. Turno", options=turnos_opts, default=turnos_opts
    )

    if st.button("Actualizar datos desde API", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

filtered_df = clean_df[
    (clean_df["carrera"].isin(sel_carreras))
    & (clean_df["semestre"].between(sel_semestres[0], sel_semestres[1]))
    & (clean_df["modalidad"].isin(sel_modalidades))
    & (clean_df["turno"].isin(sel_turnos))
].copy()

active_filters_summary = {
    "Carreras": ", ".join(sel_carreras) if sel_carreras else "Ninguna",
    "Semestre": f"{sel_semestres[0]} a {sel_semestres[1]}",
    "Modalidad": ", ".join(sel_modalidades) if sel_modalidades else "Ninguna",
    "Turno": ", ".join(sel_turnos) if sel_turnos else "Ninguno",
}

tabs = st.tabs(
    [
        "1. Dashboard Analítico",
        "2. Importación y Limpieza (ETL)",
        "3. Aprendizaje Automático (AutoML)",
        "4. Predictor en Tiempo Real",
        "5. Docker: Escalado y Resiliencia",
    ]
)

# ==============================================================================
# TAB 1: DASHBOARD ANALÍTICO (6 KPIs, 6 GRÁFICAS / 5 TIPOS, FILTROS, REPORTES)
# ==============================================================================
with tabs[0]:
    st.subheader("Indicadores Clave de Desempeño (KPIs)")

    if filtered_df.empty:
        st.warning(
            "Los filtros actuales no devuelven registros. Ajusta los filtros en la barra lateral."
        )
    else:
        total_est = int(len(filtered_df))
        promedio_gen = float(filtered_df["calificacion_final"].mean())
        tasa_aprob = float((filtered_df["calificacion_final"] >= 70.0).mean() * 100)
        tasa_riesgo = float(filtered_df["en_riesgo"].mean() * 100)
        asist_prom = float(filtered_df["asistencia_pct"].mean())
        horas_prom = float(filtered_df["horas_estudio_sem"].mean())

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        k1.metric("Total Estudiantes", f"{total_est:,}")
        k2.metric("Promedio General", f"{promedio_gen:.1f} / 100")
        k3.metric("Tasa de Aprobación", f"{tasa_aprob:.1f}%")
        k4.metric("En Riesgo", f"{tasa_riesgo:.1f}%")
        k5.metric("Asistencia Promedio", f"{asist_prom:.1f}%")
        k6.metric("Estudio Semanal", f"{horas_prom:.1f} h")

        kpis_dict = {
            "Total de estudiantes analizados": f"{total_est}",
            "Promedio general de calificacion final": f"{promedio_gen:.2f} / 100",
            "Tasa de aprobacion (>= 70)": f"{tasa_aprob:.2f}%",
            "Tasa de estudiantes en riesgo": f"{tasa_riesgo:.2f}%",
            "Asistencia promedio": f"{asist_prom:.2f}%",
            "Horas promedio de estudio semanal": f"{horas_prom:.2f} hrs",
        }

        st.divider()
        st.subheader("Visualizaciones Interactivas (6 Gráficas · 5 Tipos)")

        plot_df = filtered_df.copy()
        plot_df["Estado"] = plot_df["en_riesgo"].map(
            {0: "Sin Riesgo", 1: "En Riesgo"}
        )

        # Fila 1: Histograma + Barras agrupadas
        c1, c2 = st.columns(2)
        with c1:
            fig_hist = px.histogram(
                plot_df,
                x="calificacion_final",
                color="Estado",
                nbins=22,
                barmode="overlay",
                title="1. Distribución de Calificación Final (Histograma)",
                labels={
                    "calificacion_final": "Calificación Final",
                    "count": "Estudiantes",
                },
                color_discrete_map={
                    "Sin Riesgo": "#10b981",
                    "En Riesgo": "#ef4444",
                },
            )
            fig_hist.update_layout(height=380, legend_title_text="Condición")
            st.plotly_chart(fig_hist, use_container_width=True)

        with c2:
            career_agg = (
                plot_df.groupby("carrera", as_index=False)
                .agg(
                    Promedio=("calificacion_final", "mean"),
                    Riesgo_Pct=("en_riesgo", lambda s: s.mean() * 100),
                )
                .melt(
                    id_vars="carrera",
                    value_vars=["Promedio", "Riesgo_Pct"],
                    var_name="Métrica",
                    value_name="Valor",
                )
            )
            career_agg["Métrica"] = career_agg["Métrica"].map(
                {"Promedio": "Promedio Final", "Riesgo_Pct": "% En Riesgo"}
            )
            fig_bar = px.bar(
                career_agg,
                x="carrera",
                y="Valor",
                color="Métrica",
                barmode="group",
                title="2. Promedio Final vs. % En Riesgo por Carrera (Barras)",
                labels={"carrera": "Carrera", "Valor": "Puntaje / %"},
                color_discrete_map={
                    "Promedio Final": "#3b82f6",
                    "% En Riesgo": "#f97316",
                },
            )
            fig_bar.update_layout(height=380, xaxis_tickangle=-18)
            st.plotly_chart(fig_bar, use_container_width=True)

        # Fila 2: Dispersión (Scatter) + Boxplot
        c3, c4 = st.columns(2)
        with c3:
            fig_scatter = px.scatter(
                plot_df,
                x="asistencia_pct",
                y="calificacion_final",
                color="Estado",
                size="horas_estudio_sem",
                hover_data=["id_estudiante", "carrera", "tareas_entregadas_pct"],
                title="3. Asistencia vs. Calificación Final (Dispersión)",
                labels={
                    "asistencia_pct": "Asistencia (%)",
                    "calificacion_final": "Calificación Final",
                },
                color_discrete_map={
                    "Sin Riesgo": "#10b981",
                    "En Riesgo": "#ef4444",
                },
            )
            fig_scatter.update_layout(height=380)
            st.plotly_chart(fig_scatter, use_container_width=True)

        with c4:
            fig_box = px.box(
                plot_df,
                x="modalidad",
                y="calificacion_final",
                color="modalidad",
                points="outliers",
                title="4. Dispersión de Calificaciones por Modalidad (Boxplot)",
                labels={
                    "modalidad": "Modalidad",
                    "calificacion_final": "Calificación Final",
                },
            )
            fig_box.update_layout(height=380, showlegend=False)
            st.plotly_chart(fig_box, use_container_width=True)

        # Fila 3: Mapa de Calor (Heatmap) + Donut (Pie)
        c5, c6 = st.columns(2)
        with c5:
            corr_cols = [
                "asistencia_pct",
                "horas_estudio_sem",
                "tareas_entregadas_pct",
                "calificacion_parcial_1",
                "calificacion_parcial_2",
                "materias_reprobadas_prev",
                "calificacion_final",
            ]
            corr_matrix = plot_df[corr_cols].corr().round(2)
            short_labels = [
                "Asistencia",
                "Hrs Estudio",
                "Tareas",
                "Parcial 1",
                "Parcial 2",
                "Reprob Prev",
                "Calif Final",
            ]
            fig_heat = px.imshow(
                corr_matrix.values,
                x=short_labels,
                y=short_labels,
                text_auto=True,
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1,
                title="5. Matriz de Correlación Académica (Mapa de Calor)",
            )
            fig_heat.update_layout(height=390)
            st.plotly_chart(fig_heat, use_container_width=True)

        with c6:
            level_counts = (
                plot_df["nivel_desempeno"]
                .value_counts()
                .reset_index()
            )
            level_counts.columns = ["Nivel", "Estudiantes"]
            fig_donut = px.pie(
                level_counts,
                names="Nivel",
                values="Estudiantes",
                hole=0.48,
                title="6. Proporción por Nivel de Desempeño (Gráfico Donut)",
                color="Nivel",
                color_discrete_map={
                    "Excelente": "#10b981",
                    "Satisfactorio": "#3b82f6",
                    "En Riesgo": "#ef4444",
                },
            )
            fig_donut.update_layout(height=390)
            st.plotly_chart(fig_donut, use_container_width=True)

        # Exportación de reportes
        st.divider()
        st.subheader("Exportar Reporte del Dashboard Filtrado")
        d1, d2, d3 = st.columns(3)
        d1.download_button(
            label="Descargar Reporte CSV",
            data=export_csv_bytes(filtered_df),
            file_name="reporte_acadpulse_filtrado.csv",
            mime="text/csv",
            use_container_width=True,
        )
        d2.download_button(
            label="Descargar Reporte Excel (.xlsx)",
            data=export_excel_bytes(filtered_df, kpis_dict),
            file_name="reporte_acadpulse_filtrado.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        d3.download_button(
            label="Descargar Reporte Ejecutivo PDF",
            data=export_pdf_bytes(filtered_df, kpis_dict, active_filters_summary),
            file_name="reporte_acadpulse_filtrado.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

# ==============================================================================
# TAB 2: IMPORTACIÓN, LIMPIEZA Y TRANSFORMACIÓN DE DATOS (ETL)
# ==============================================================================
with tabs[1]:
    st.subheader("Importación de CSV, Limpieza y 5 Transformaciones Automatizadas")

    up_col, btn_col = st.columns([2, 1])
    with up_col:
        uploaded_file = st.file_uploader(
            "Sube un archivo CSV con la estructura académica para procesarlo en vivo",
            type=["csv"],
        )
    with btn_col:
        st.write("")
        st.write("")
        if uploaded_file is not None:
            if st.button("Procesar CSV Subido", type="primary", use_container_width=True):
                with st.spinner("Ejecutando limpieza y transformaciones en la API..."):
                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "text/csv",
                        )
                    }
                    r = requests.post(
                        f"{API_URL}/data/upload", files=files, timeout=30
                    )
                    if r.status_code == 200:
                        st.success(
                            f"CSV procesado por réplica `{r.json()['instance_id']}`."
                        )
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error(f"Error al procesar CSV: {r.text}")
        else:
            if st.button(
                "Re-ejecutar ETL sobre Dataset Base",
                type="primary",
                use_container_width=True,
            ):
                with st.spinner("Ejecutando pipeline ETL..."):
                    res = api_post("/data/process")
                    st.success(
                        f"Pipeline ETL ejecutado por réplica `{res['instance_id']}`."
                    )
                    st.cache_data.clear()
                    st.rerun()

    before = etl_report["before"]
    after = etl_report["after"]
    summary = etl_report["cleaning_summary"]

    st.markdown("### Comparativa: Datos Originales vs. Datos Procesados")
    comp_df = pd.DataFrame(
        [
            {
                "Dimensión de Calidad": "Total de Registros",
                "Datos Originales (Raw)": before["rows"],
                "Datos Procesados (Clean)": after["rows"],
                "Acción Aplicada": f"-{summary['duplicates_removed']} duplicados, -{summary['invalid_records_removed']} inválidos",
            },
            {
                "Dimensión de Calidad": "Total de Columnas",
                "Datos Originales (Raw)": before["columns"],
                "Datos Procesados (Clean)": after["columns"],
                "Acción Aplicada": f"+{len(summary['new_columns_created'])} columnas derivadas",
            },
            {
                "Dimensión de Calidad": "Valores Nulos",
                "Datos Originales (Raw)": before["missing_values"],
                "Datos Procesados (Clean)": after["missing_values"],
                "Acción Aplicada": f"{summary['missing_values_imputed']} imputados (mediana/moda)",
            },
            {
                "Dimensión de Calidad": "Duplicados por ID",
                "Datos Originales (Raw)": before["id_duplicates"],
                "Datos Procesados (Clean)": after["id_duplicates"],
                "Acción Aplicada": "Eliminación automática",
            },
            {
                "Dimensión de Calidad": "Formatos Inconsistentes",
                "Datos Originales (Raw)": before["format_inconsistencies"],
                "Datos Procesados (Clean)": 0,
                "Acción Aplicada": "Normalización ISO, % y categorías",
            },
        ]
    )
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    st.markdown("### 5 Operaciones Automatizadas de Transformación")
    for t in etl_report["transformations"]:
        st.markdown(f"- **T{t['id']} — {t['name']}:** {t['description']}")

    st.markdown("### Muestra Comparativa de Registros")
    s1, s2 = st.columns(2)
    with s1:
        st.caption("Datos Originales (con inconsistencias de formato, nulos y duplicados)")
        st.dataframe(pd.DataFrame(before["sample_rows"]), use_container_width=True)
    with s2:
        st.caption("Datos Limpios y Transformados")
        st.dataframe(pd.DataFrame(after["sample_rows"]), use_container_width=True)

    st.download_button(
        label="Descargar Dataset Limpio (rendimiento_academico_limpio.csv)",
        data=export_csv_bytes(clean_df),
        file_name="rendimiento_academico_limpio.csv",
        mime="text/csv",
        type="primary",
    )

# ==============================================================================
# TAB 3: APRENDIZAJE AUTOMÁTICO (AUTOML — 4 ALGORITMOS + SELECCIÓN AUTOMÁTICA)
# ==============================================================================
with tabs[2]:
    st.subheader("Entrenamiento, Comparación y Selección Automática de Modelos")

    top_left, top_right = st.columns([2, 1])
    with top_left:
        st.info(
            f"**Problema:** {ml_report['problem_type']}  \n"
            f"**Variable objetivo (`y`):** `{ml_report['target_column']}` · "
            f"**Split:** {ml_report['dataset_split']['train_samples']} entrenamiento / "
            f"{ml_report['dataset_split']['test_samples']} prueba (80% / 20% estratificado)  \n"
            f"**Criterio de selección automática:** {ml_report['selection_criterion']}"
        )
    with top_right:
        st.write("")
        if st.button(
            "Re-entrenar y Comparar 4 Modelos",
            type="primary",
            use_container_width=True,
        ):
            with st.spinner("Entrenando y evaluando 4 algoritmos en la API..."):
                tr = api_post("/ml/train")
                st.success(
                    f"Modelo ganador: **{tr['report']['best_model']}** "
                    f"(procesado por réplica `{tr['instance_id']}`)"
                )
                st.cache_data.clear()
                st.rerun()

    best_m = ml_report["best_metrics"]
    st.success(
        f"Modelo Seleccionado y Persistido: **{ml_report['best_model']}** | "
        f"F1-Score: **{best_m['f1_score']:.4f}** | "
        f"Accuracy: **{best_m['accuracy']:.4f}** | "
        f"ROC-AUC: **{best_m['roc_auc']:.4f}** | "
        f"Archivo: `{ml_report['model_path']}`"
    )

    with st.expander("Ver variables de entrada (X) utilizadas por el pipeline"):
        st.write("**Numéricas (escaladas con StandardScaler):**", ", ".join(ml_report["input_features"]["numeric"]))
        st.write("**Categóricas (codificadas con OneHotEncoder):**", ", ".join(ml_report["input_features"]["categorical"]))

    st.markdown("### Tabla Comparativa de Algoritmos")
    comp_models_df = pd.DataFrame(ml_report["comparison_table"])
    comp_models_df.columns = [
        "Algoritmo",
        "Accuracy",
        "Precision",
        "Recall",
        "F1-Score",
        "ROC-AUC",
    ]
    st.dataframe(comp_models_df, use_container_width=True, hide_index=True)

    m_col1, m_col2 = st.columns([3, 2])
    with m_col1:
        melted_m = comp_models_df.melt(
            id_vars="Algoritmo",
            value_vars=["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
            var_name="Métrica",
            value_name="Puntaje",
        )
        fig_models = px.bar(
            melted_m,
            x="Algoritmo",
            y="Puntaje",
            color="Métrica",
            barmode="group",
            title="Comparativa de Métricas por Algoritmo",
            range_y=[0, 1.05],
        )
        fig_models.update_layout(height=380)
        st.plotly_chart(fig_models, use_container_width=True)

    with m_col2:
        cm = ml_report["confusion_matrix"]
        fig_cm = px.imshow(
            cm,
            x=["Pred: Sin Riesgo", "Pred: En Riesgo"],
            y=["Real: Sin Riesgo", "Real: En Riesgo"],
            text_auto=True,
            color_continuous_scale="Blues",
            title=f"Matriz de Confusión — {ml_report['best_model']}",
        )
        fig_cm.update_layout(height=380)
        st.plotly_chart(fig_cm, use_container_width=True)

# ==============================================================================
# TAB 4: PREDICTOR EN TIEMPO REAL
# ==============================================================================
with tabs[3]:
    st.subheader("Predicción Real de Riesgo de Reprobación para Nuevo Estudiante")
    st.caption(
        "Los datos se envían al microservicio FastAPI (balanceado por Nginx), que evalúa el modelo entrenado `best_model.joblib`."
    )

    with st.form("student_prediction_form"):
        f1, f2, f3 = st.columns(3)
        with f1:
            p_carrera = st.selectbox("Carrera", options=carreras_opts)
            p_modalidad = st.selectbox("Modalidad", options=modalidades_opts)
            p_turno = st.selectbox("Turno", options=turnos_opts)
            p_beca = st.selectbox("¿Cuenta con beca?", options=["Sí", "No"])
        with f2:
            p_edad = st.number_input("Edad", min_value=16, max_value=70, value=21)
            p_semestre = st.number_input("Semestre", min_value=1, max_value=12, value=5)
            p_asistencia = st.slider("Asistencia (%)", 0.0, 100.0, 82.0, 0.5)
            p_horas = st.slider("Horas de estudio semanal", 0.0, 40.0, 10.0, 0.5)
        with f3:
            p_tareas = st.slider("Tareas entregadas (%)", 0.0, 100.0, 80.0, 0.5)
            p_parcial1 = st.slider("Calificación Parcial 1", 0.0, 100.0, 78.0, 0.5)
            p_parcial2 = st.slider("Calificación Parcial 2", 0.0, 100.0, 76.0, 0.5)
            p_reprob = st.number_input(
                "Materias reprobadas previamente", min_value=0, max_value=15, value=0
            )

        submitted = st.form_submit_button(
            "Calcular Predicción Real", type="primary", use_container_width=True
        )

    if submitted:
        payload = {
            "edad": int(p_edad),
            "semestre": int(p_semestre),
            "carrera": p_carrera,
            "modalidad": p_modalidad,
            "turno": p_turno,
            "beca": p_beca,
            "asistencia_pct": float(p_asistencia),
            "horas_estudio_sem": float(p_horas),
            "tareas_entregadas_pct": float(p_tareas),
            "calificacion_parcial_1": float(p_parcial1),
            "calificacion_parcial_2": float(p_parcial2),
            "materias_reprobadas_prev": int(p_reprob),
        }
        with st.spinner("Consultando modelo entrenado vía Nginx → FastAPI..."):
            res = api_post("/ml/predict", json_data=payload)
            pred = res["prediction"]
            serving_instance = res["instance_id"]

        r_left, r_right = st.columns([1, 1])
        with r_left:
            if pred["prediction"] == 1:
                st.error(f"### Resultado: {pred['label']}")
            else:
                st.success(f"### Resultado: {pred['label']}")

            st.markdown(
                f"- **Nivel de riesgo:** `{pred['risk_level']}`\n"
                f"- **Probabilidad estimada de riesgo:** `{pred['risk_probability_pct']:.2f}%`\n"
                f"- **Modelo ejecutado:** `{pred['model_used']}`\n"
                f"- **Promedio de parciales calculado:** `{pred['computed_features']['promedio_parciales']}`\n"
                f"- **Índice de compromiso calculado:** `{pred['computed_features']['indice_compromiso']}`\n"
                f"- **Contenedor réplica que atendió la petición:** `{serving_instance}`"
            )
            st.markdown("#### Recomendaciones Académicas")
            for rec in pred["recommendations"]:
                st.markdown(f"- {rec}")

        with r_right:
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=pred["risk_probability_pct"],
                    number={"suffix": "%"},
                    title={"text": "Probabilidad de Riesgo de Reprobación"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#1e3a5f"},
                        "steps": [
                            {"range": [0, 35], "color": "#bbf7d0"},
                            {"range": [35, 65], "color": "#fef08a"},
                            {"range": [65, 100], "color": "#fecaca"},
                        ],
                    },
                )
            )
            fig_gauge.update_layout(height=340)
            st.plotly_chart(fig_gauge, use_container_width=True)

# ==============================================================================
# TAB 5: MONITOR DOCKER (ESCALADO HORIZONTAL Y TOLERANCIA A FALLOS)
# ==============================================================================
with tabs[4]:
    st.subheader("Demostración en Vivo de Escalado Horizontal y Failover (Nginx + FastAPI x2)")
    st.markdown(
        """
        Esta vista envía múltiples solicitudes consecutivas al endpoint `/health` a través del balanceador **Nginx**.
        - Con el sistema escalado a **2 réplicas** (`docker compose up -d --scale api=2`), observarás cómo las solicitudes se distribuyen entre dos `instance_id` distintos.
        - Si detienes una instancia con `docker kill <contenedor>`, el balanceador redirige el tráfico automáticamente a la réplica sana mientras Docker reinicia el contenedor caído (`restart: unless-stopped`).
        """
    )

    n_requests = st.slider("Número de solicitudes de prueba", 6, 30, 12, 2)
    if st.button("Probar Balanceo de Carga Ahora", type="primary"):
        logs = []
        counts: Counter[str] = Counter()
        progress = st.progress(0)
        for i in range(n_requests):
            t0 = time.perf_counter()
            try:
                r = requests.get(f"{API_URL}/health", timeout=5)
                dt_ms = round((time.perf_counter() - t0) * 1000, 1)
                data = r.json()
                inst = data.get("instance_id", "desconocido")
                counts[inst] += 1
                logs.append(
                    {
                        "Solicitud #": i + 1,
                        "HTTP": r.status_code,
                        "Réplica (instance_id)": inst,
                        "Latencia (ms)": dt_ms,
                    }
                )
            except Exception as err:
                logs.append(
                    {
                        "Solicitud #": i + 1,
                        "HTTP": "ERROR",
                        "Réplica (instance_id)": str(err),
                        "Latencia (ms)": "-",
                    }
                )
            progress.progress((i + 1) / n_requests)

        st.success(
            f"Completadas {n_requests} solicitudes · Réplicas activas detectadas: **{len(counts)}**"
        )
        g1, g2 = st.columns([1, 1])
        with g1:
            dist_df = pd.DataFrame(
                [
                    {"Réplica (instance_id)": k, "Solicitudes Atendidas": v}
                    for k, v in counts.items()
                ]
            )
            fig_lb = px.bar(
                dist_df,
                x="Réplica (instance_id)",
                y="Solicitudes Atendidas",
                color="Réplica (instance_id)",
                title="Distribución de Carga entre Réplicas FastAPI",
            )
            fig_lb.update_layout(height=320, showlegend=False)
            st.plotly_chart(fig_lb, use_container_width=True)
        with g2:
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
