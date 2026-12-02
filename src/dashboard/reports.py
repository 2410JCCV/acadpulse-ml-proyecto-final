"""Generación de reportes descargables en formato CSV, Excel (.xlsx) y PDF."""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any

import pandas as pd
from fpdf import FPDF


def _latin1_safe(text: Any) -> str:
    s = str(text)
    replacements = {
        "—": "-",
        "–": "-",
        "•": "*",
        "“": '"',
        "”": '"',
        "’": "'",
        "‘": "'",
        "≥": ">=",
        "≤": "<=",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def export_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def export_excel_bytes(df: pd.DataFrame, kpis: dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    kpi_df = pd.DataFrame(
        [{"Indicador KPI": k, "Valor": v} for k, v in kpis.items()]
    )
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        kpi_df.to_excel(writer, sheet_name="Resumen_KPIs", index=False)
        df.to_excel(writer, sheet_name="Datos_Filtrados", index=False)
    buffer.seek(0)
    return buffer.getvalue()


def export_pdf_bytes(
    df: pd.DataFrame, kpis: dict[str, Any], active_filters: dict[str, str]
) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    # Encabezado
    pdf.set_fill_color(20, 42, 74)
    pdf.rect(0, 0, 210, 28, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(12, 7)
    pdf.cell(0, 8, _latin1_safe("AcadPulse ML - Reporte Analitico de Rendimiento"))
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(12, 16)
    pdf.cell(
        0,
        6,
        _latin1_safe(
            f"Generado el {datetime.now().strftime('%Y-%m-%d %H:%M')} | Registros filtrados: {len(df)}"
        ),
    )

    pdf.set_text_color(30, 30, 30)
    pdf.set_y(34)

    # Filtros aplicados
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, _latin1_safe("Filtros Aplicados"), ln=True)
    pdf.set_font("Helvetica", "", 9)
    for fname, fval in active_filters.items():
        pdf.cell(0, 5.5, _latin1_safe(f"- {fname}: {fval}"), ln=True)

    pdf.ln(3)

    # Tabla de KPIs
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, _latin1_safe("Indicadores Clave de Desempeno (KPIs)"), ln=True)
    pdf.set_fill_color(235, 241, 248)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(120, 7, _latin1_safe("Indicador"), border=1, fill=True)
    pdf.cell(65, 7, _latin1_safe("Valor Calculado"), border=1, fill=True, ln=True)

    pdf.set_font("Helvetica", "", 9.5)
    for k, v in kpis.items():
        pdf.cell(120, 6.5, _latin1_safe(k), border=1)
        pdf.cell(65, 6.5, _latin1_safe(v), border=1, ln=True)

    pdf.ln(4)

    # Resumen por carrera
    if not df.empty and "carrera" in df.columns:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, _latin1_safe("Resumen por Carrera"), ln=True)
        grouped = (
            df.groupby("carrera", as_index=False)
            .agg(
                estudiantes=("id_estudiante", "count"),
                promedio=("calificacion_final", "mean"),
                asistencia=("asistencia_pct", "mean"),
                riesgo_pct=("en_riesgo", lambda s: s.mean() * 100),
            )
            .sort_values("promedio", ascending=False)
        )
        pdf.set_fill_color(235, 241, 248)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(72, 6.5, _latin1_safe("Carrera"), border=1, fill=True)
        pdf.cell(25, 6.5, _latin1_safe("Alumnos"), border=1, fill=True)
        pdf.cell(30, 6.5, _latin1_safe("Promedio"), border=1, fill=True)
        pdf.cell(30, 6.5, _latin1_safe("Asistencia"), border=1, fill=True)
        pdf.cell(28, 6.5, _latin1_safe("% Riesgo"), border=1, fill=True, ln=True)

        pdf.set_font("Helvetica", "", 8.5)
        for _, row in grouped.iterrows():
            pdf.cell(72, 6, _latin1_safe(row["carrera"]), border=1)
            pdf.cell(25, 6, _latin1_safe(int(row["estudiantes"])), border=1)
            pdf.cell(30, 6, _latin1_safe(f"{row['promedio']:.1f}"), border=1)
            pdf.cell(30, 6, _latin1_safe(f"{row['asistencia']:.1f}%"), border=1)
            pdf.cell(28, 6, _latin1_safe(f"{row['riesgo_pct']:.1f}%"), border=1, ln=True)

    pdf.ln(4)

    # Muestra de estudiantes en mayor riesgo
    if not df.empty:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(
            0,
            7,
            _latin1_safe("Muestra de Estudiantes con Menor Calificacion Final (Top 12)"),
            ln=True,
        )
        sample = df.sort_values("calificacion_final", ascending=True).head(12)
        pdf.set_fill_color(235, 241, 248)
        pdf.set_font("Helvetica", "B", 8)
        widths = [24, 52, 16, 22, 22, 22, 27]
        headers = ["ID", "Carrera", "Sem", "Asist%", "Final", "Riesgo", "Nivel"]
        for w, h in zip(widths, headers):
            pdf.cell(w, 6, _latin1_safe(h), border=1, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 8)
        for _, r in sample.iterrows():
            vals = [
                r["id_estudiante"],
                str(r["carrera"])[:28],
                int(r["semestre"]),
                f"{float(r['asistencia_pct']):.1f}%",
                f"{float(r['calificacion_final']):.1f}",
                "Si" if int(r["en_riesgo"]) == 1 else "No",
                r["nivel_desempeno"],
            ]
            for w, val in zip(widths, vals):
                pdf.cell(w, 5.5, _latin1_safe(val), border=1)
            pdf.ln()

    output = pdf.output()
    if isinstance(output, str):
        return output.encode("latin-1")
    return bytes(output)
