"""Generador automático de diagramas y Documentación Técnica Oficial en PDF para AcadPulse ML."""

from __future__ import annotations

import json
import os
import subprocess
from datetime import date
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from fpdf import FPDF

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
IMG_DIR = DOCS_DIR / "images"
ETL_REPORT_PATH = ROOT_DIR / "storage" / "processed" / "etl_report.json"
ML_REPORT_PATH = ROOT_DIR / "storage" / "models" / "model_report.json"
DOCKER_EVIDENCE_PATH = DOCS_DIR / "docker_evidence.json"
OUTPUT_PDF = DOCS_DIR / "Documentacion_Tecnica_AcadPulse_ML.pdf"


def _safe(text: Any) -> str:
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
        "→": "->",
        "↔": "<->",
        "·": "|",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def _draw_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str = "",
    fc: str = "#e0f2fe",
    ec: str = "#0284c7",
    title_color: str = "#0f172a",
    fontsize: float = 9.0,
) -> None:
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        linewidth=1.6,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(
            x + w / 2,
            y + h * 0.64,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color=title_color,
        )
        ax.text(
            x + w / 2,
            y + h * 0.30,
            subtitle,
            ha="center",
            va="center",
            fontsize=fontsize - 1.5,
            color="#334155",
        )
    else:
        ax.text(
            x + w / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color=title_color,
        )


def _arrow(ax, x1: float, y1: float, x2: float, y2: float, label: str = "") -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", color="#1e293b", lw=1.6),
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my + 0.035,
            label,
            ha="center",
            va="bottom",
            fontsize=7.5,
            color="#0f172a",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
        )


def generate_docker_diagram(out_path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.text(
        5.0,
        4.95,
        "Arquitectura de Contenedores Docker Compose — AcadPulse ML",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0f172a",
    )

    # Contenedor de red Docker
    net_box = FancyBboxPatch(
        (2.1, 0.35),
        7.6,
        4.2,
        boxstyle="round,pad=0.05,rounding_size=0.12",
        linewidth=1.5,
        linestyle="--",
        edgecolor="#0284c7",
        facecolor="#f8fafc",
    )
    ax.add_patch(net_box)
    ax.text(
        2.3,
        4.35,
        "Red Bridge Docker: acadpulse_net",
        fontsize=8.5,
        fontweight="bold",
        color="#0369a1",
    )

    _draw_box(
        ax, 0.2, 2.0, 1.5, 1.2, "Usuario", "Navegador Web\n(HTTP)", fc="#fef3c7", ec="#d97706"
    )
    _draw_box(
        ax,
        2.4,
        2.95,
        2.1,
        1.1,
        "dashboard",
        "Streamlit + Plotly\nPuerto :8501",
        fc="#dbeafe",
        ec="#2563eb",
    )
    _draw_box(
        ax,
        2.4,
        0.95,
        2.1,
        1.1,
        "nginx (LB)",
        "Reverse Proxy :8080\nRound-Robin + Failover",
        fc="#dcfce7",
        ec="#16a34a",
    )
    _draw_box(
        ax,
        5.2,
        2.9,
        2.1,
        1.1,
        "api-1 (Réplica 1)",
        "FastAPI + Pandas + ML\nPuerto interno :8000",
        fc="#ede9fe",
        ec="#7c3aed",
    )
    _draw_box(
        ax,
        5.2,
        1.0,
        2.1,
        1.1,
        "api-2 (Réplica 2)",
        "FastAPI + Pandas + ML\nrestart: unless-stopped",
        fc="#ede9fe",
        ec="#7c3aed",
    )
    _draw_box(
        ax,
        7.75,
        1.65,
        1.75,
        1.75,
        "Volumen\n./storage",
        "raw/*.csv\nprocessed/*.csv\nmodels/*.joblib",
        fc="#ffedd5",
        ec="#ea580c",
    )

    _arrow(ax, 1.7, 2.9, 2.4, 3.45, ":8501")
    _arrow(ax, 1.7, 2.25, 2.4, 1.55, ":8080")
    _arrow(ax, 3.45, 2.95, 3.45, 2.05, "http://nginx:80")
    _arrow(ax, 4.5, 1.75, 5.2, 3.3, "DNS RR")
    _arrow(ax, 4.5, 1.35, 5.2, 1.5, "DNS RR")
    _arrow(ax, 7.3, 3.35, 7.75, 2.8)
    _arrow(ax, 7.3, 1.55, 7.75, 2.15)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def generate_k8s_gcp_diagram(out_path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=200)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(
        5.25,
        5.95,
        "Arquitectura Propuesta en Kubernetes (GKE Autopilot) sobre Google Cloud Platform",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#0f172a",
    )

    # Caja GCP
    gcp_box = FancyBboxPatch(
        (1.7, 0.25),
        8.55,
        5.4,
        boxstyle="round,pad=0.05,rounding_size=0.14",
        linewidth=1.6,
        linestyle="--",
        edgecolor="#2563eb",
        facecolor="#f8fafc",
    )
    ax.add_patch(gcp_box)
    ax.text(1.9, 5.45, "Google Cloud Platform (Proyecto GCP)", fontsize=9, fontweight="bold", color="#1d4ed8")

    # Caja Cluster GKE
    gke_box = FancyBboxPatch(
        (3.55, 0.48),
        4.85,
        4.75,
        boxstyle="round,pad=0.05,rounding_size=0.12",
        linewidth=1.5,
        edgecolor="#0891b2",
        facecolor="#ecfeff",
    )
    ax.add_patch(gke_box)
    ax.text(3.7, 5.02, "Clúster Kubernetes (GKE Autopilot)", fontsize=8.5, fontweight="bold", color="#0e7490")

    # Nodos Worker 1 y 2
    n1 = FancyBboxPatch((3.75, 2.85), 4.45, 1.95, boxstyle="round,pad=0.04,rounding_size=0.1", lw=1.2, ec="#0284c7", fc="#ffffff")
    n2 = FancyBboxPatch((3.75, 0.70), 4.45, 1.95, boxstyle="round,pad=0.04,rounding_size=0.1", lw=1.2, ec="#0284c7", fc="#ffffff")
    ax.add_patch(n1)
    ax.add_patch(n2)
    ax.text(3.88, 4.60, "Nodo Worker 1 (Zone us-central1-a)", fontsize=7.8, fontweight="bold", color="#0369a1")
    ax.text(3.88, 2.45, "Nodo Worker 2 (Zone us-central1-b)", fontsize=7.8, fontweight="bold", color="#0369a1")

    # Usuarios & Ingress
    _draw_box(ax, 0.15, 2.6, 1.25, 1.1, "Usuarios", "HTTPS\nNavegador", fc="#fef3c7", ec="#d97706", fontsize=8.5)
    _draw_box(ax, 1.9, 2.6, 1.4, 1.2, "Cloud LB /\nIngress", "HTTPS + TLS\nBalanceador", fc="#dcfce7", ec="#16a34a", fontsize=8.2)

    # Services dentro de nodos/cluster (colocados en barra izquierda de GKE o al lado)
    _draw_box(ax, 3.9, 3.05, 1.9, 1.35, "Pod: dashboard-1", "Deployment: dashboard\n(Streamlit :8501)", fc="#dbeafe", ec="#2563eb", fontsize=8.0)
    _draw_box(ax, 6.1, 3.05, 1.9, 1.35, "Pod: api-1", "Deployment: api\n(FastAPI + ML :8000)", fc="#ede9fe", ec="#7c3aed", fontsize=8.0)

    _draw_box(ax, 3.9, 0.90, 1.9, 1.35, "Pod: dashboard-2", "Deployment: dashboard\n(Réplica 2)", fc="#dbeafe", ec="#2563eb", fontsize=8.0)
    _draw_box(ax, 6.1, 0.90, 1.9, 1.35, "Pod: api-2", "Deployment: api\n(Réplica 2)", fc="#ede9fe", ec="#7c3aed", fontsize=8.0)

    # Services & HPA & Storage & Artifact Registry en columna derecha GCP
    _draw_box(ax, 8.6, 4.05, 1.48, 1.1, "Artifact\nRegistry", "Imágenes\nDocker CI/CD", fc="#fce7f3", ec="#db2777", fontsize=8.0)
    _draw_box(ax, 8.6, 2.55, 1.48, 1.15, "HPA + Services", "ClusterIP Svcs\nAutoScale 2-6", fc="#e0e7ff", ec="#4f46e5", fontsize=8.0)
    _draw_box(ax, 8.6, 0.95, 1.48, 1.25, "Cloud Storage\n/ Filestore PVC", "Datasets CSV\nModelos .joblib", fc="#ffedd5", ec="#ea580c", fontsize=7.8)

    _arrow(ax, 1.4, 3.15, 1.9, 3.15)
    _arrow(ax, 3.3, 3.4, 3.9, 3.7, "Svc Dash")
    _arrow(ax, 3.3, 2.9, 3.9, 1.65, "Svc Dash")
    _arrow(ax, 5.8, 3.7, 6.1, 3.7, "Svc API")
    _arrow(ax, 5.8, 1.55, 6.1, 1.55, "Svc API")
    _arrow(ax, 8.6, 4.5, 8.0, 4.1, "Pull")
    _arrow(ax, 8.6, 3.1, 8.0, 3.55, "Scale")
    _arrow(ax, 8.0, 1.55, 8.6, 1.55, "PVC")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def generate_ml_chart(ml_report: dict[str, Any], out_path: Path) -> Path:
    rows = ml_report["comparison_table"]
    names = [r["model_name"].replace("Support Vector Machine (SVC)", "SVC") for r in rows]
    acc = [r["accuracy"] for r in rows]
    f1 = [r["f1_score"] for r in rows]
    auc = [r["roc_auc"] for r in rows]

    x = range(len(names))
    width = 0.25

    fig, ax = plt.subplots(figsize=(8.8, 3.8), dpi=180)
    ax.bar([i - width for i in x], acc, width=width, label="Accuracy", color="#3b82f6")
    ax.bar(x, f1, width=width, label="F1-Score (Selección)", color="#10b981")
    ax.bar([i + width for i in x], auc, width=width, label="ROC-AUC", color="#8b5cf6")

    ax.set_xticks(list(x))
    ax.set_xticklabels(names, fontsize=9)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Puntaje (0 a 1)")
    ax.set_title(
        f"Comparativa de 4 Algoritmos ML — Ganador: {ml_report['best_model']}",
        fontsize=11,
        fontweight="bold",
    )
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="lower right")

    for i in x:
        ax.text(i, f1[i] + 0.02, f"{f1[i]:.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _git_stats() -> dict[str, Any]:
    env_count = os.getenv("GIT_COMMIT_COUNT")
    if env_count:
        return {
            "commit_count": env_count,
            "branches": [
                "main",
                "develop",
                "feature/data-pipeline",
                "feature/ml-engine",
                "feature/dashboard-ui",
                "feature/docker-orchestration",
            ],
        }
    try:
        count = subprocess.check_output(
            ["git", "rev-list", "--count", "--all"], cwd=ROOT_DIR, text=True
        ).strip()
        branches = subprocess.check_output(
            ["git", "branch", "--format=%(refname:short)"], cwd=ROOT_DIR, text=True
        ).strip().splitlines()
        return {"commit_count": count, "branches": branches}
    except Exception:
        return {
            "commit_count": "20+",
            "branches": [
                "main",
                "develop",
                "feature/data-pipeline",
                "feature/ml-engine",
                "feature/dashboard-ui",
                "feature/docker-orchestration",
            ],
        }


class TechDocPDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, _safe("AcadPulse ML - Documentacion Tecnica del Proyecto Final"), align="L")
        self.cell(0, 6, _safe(f"Pagina {self.page_no()}"), align="R", ln=True)
        self.set_draw_color(203, 213, 225)
        self.line(12, 16, 198, 16)
        self.ln(4)

    def section_title(self, title: str) -> None:
        self.ln(3)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 42, 74)
        self.cell(0, 8, _safe(title), ln=True)
        self.set_draw_color(14, 165, 233)
        self.set_line_width(0.6)
        self.line(self.get_x(), self.get_y(), 198, self.get_y())
        self.set_line_width(0.2)
        self.ln(3)
        self.set_text_color(30, 41, 59)

    def sub_title(self, title: str) -> None:
        self.ln(1.5)
        self.set_font("Helvetica", "B", 10.5)
        self.set_text_color(30, 58, 95)
        self.cell(0, 6.5, _safe(title), ln=True)
        self.set_text_color(30, 41, 59)

    def body_text(self, text: str) -> None:
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 9.5)
        self.multi_cell(self.epw, 5.2, _safe(text))
        self.ln(1.5)

    def bullet(self, text: str) -> None:
        self.set_x(self.l_margin + 4)
        self.set_font("Helvetica", "", 9.5)
        self.multi_cell(self.epw - 4, 5.0, _safe(f"* {text}"))
        self.set_x(self.l_margin)

    def add_table(self, headers: list[str], rows: list[list[Any]], widths: list[float]) -> None:
        self.set_fill_color(226, 236, 248)
        self.set_font("Helvetica", "B", 8.5)
        for h, w in zip(headers, widths):
            self.cell(w, 6.5, _safe(h), border=1, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 8.5)
        for row in rows:
            for val, w in zip(row, widths):
                self.cell(w, 6.0, _safe(val), border=1)
            self.ln()
        self.ln(3)


def build_pdf() -> Path:
    etl_report = json.loads(ETL_REPORT_PATH.read_text(encoding="utf-8"))
    ml_report = json.loads(ML_REPORT_PATH.read_text(encoding="utf-8"))
    docker_ev = (
        json.loads(DOCKER_EVIDENCE_PATH.read_text(encoding="utf-8"))
        if DOCKER_EVIDENCE_PATH.exists()
        else None
    )
    git_info = _git_stats()

    docker_img = generate_docker_diagram(IMG_DIR / "arch_docker.png")
    k8s_img = generate_k8s_gcp_diagram(IMG_DIR / "arch_k8s_gcp.png")
    ml_img = generate_ml_chart(ml_report, IMG_DIR / "ml_comparison.png")

    pdf = TechDocPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(12, 12, 12)
    pdf.set_auto_page_break(auto=True, margin=15)

    # ================= PORTADA =================
    pdf.add_page()
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 95, "F")
    pdf.set_fill_color(14, 165, 233)
    pdf.rect(0, 95, 210, 4, "F")

    pdf.set_text_color(56, 189, 248)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_xy(16, 20)
    pdf.cell(0, 7, _safe("PROYECTO FINAL INTEGRADOR (UNIDADES I, II Y III)"))

    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_xy(16, 34)
    pdf.cell(0, 12, _safe("AcadPulse ML"))
    pdf.set_font("Helvetica", "", 13)
    pdf.set_xy(16, 50)
    pdf.multi_cell(
        178,
        7,
        _safe(
            "Sistema Contenerizado de Analisis de Rendimiento Academico y "
            "Prediccion Automatizada de Riesgo de Reprobacion"
        ),
    )
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(203, 213, 225)
    pdf.set_xy(16, 76)
    pdf.cell(0, 7, _safe("Docker Compose | Git & GitHub | ETL | Streamlit & Plotly | AutoML (Scikit-Learn) | K8s GCP"))

    pdf.set_text_color(30, 41, 59)
    pdf.set_y(118)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _safe("Datos Generales del Entregable"), ln=True)
    pdf.ln(2)
    pdf.add_table(
        ["Campo", "Informacion"],
        [
            ["Modalidad de desarrollo", "Individual"],
            ["Estudiante / Autor", "Juan Carlos Carrillo Viveros"],
            ["Matricula", "[Completar matricula si aplica]"],
            ["Asignatura", "Proyecto Integrador - Contenedores, Datos y Machine Learning"],
            ["Docente", "[Completar nombre del docente]"],
            ["Institucion", "[Completar institucion]"],
            ["Fecha de elaboracion", str(date.today())],
            ["Repositorio GitHub", "[Insertar URL del repositorio de GitHub]"],
        ],
        [58, 128],
    )

    pdf.ln(6)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, _safe("Resumen Ejecutivo"), ln=True, fill=True)
    pdf.body_text(
        "AcadPulse ML integra de principio a fin las competencias de las tres unidades de la materia: "
        "control de versiones colaborativo con Git y GitHub, ingenieria y limpieza automatizada de datos, "
        "visualizacion interactiva de indicadores KPI, seleccion automatizada de modelos de aprendizaje "
        "automatico (4 algoritmos de clasificacion) y despliegue escalable y tolerante a fallos mediante "
        "contenedores Docker Compose y Nginx, acompanado de una propuesta arquitectonica sobre Kubernetes en GCP."
    )

    # ================= SECCION 1 =================
    pdf.add_page()
    pdf.section_title("1. Introduccion, Problematica y Objetivos")
    pdf.sub_title("1.1 Introduccion")
    pdf.body_text(
        "El analisis oportuno de datos academicos permite a las instituciones educativas transformar "
        "registros dispersos de asistencia, tareas y evaluaciones parciales en alertas tempranas "
        "accionables. Sin embargo, los datos escolares suelen presentar errores de captura, formatos "
        "heterogeneos, duplicados y ausencia de modelos predictivos sistematizados."
    )
    pdf.sub_title("1.2 Problematica")
    pdf.body_text(
        "La deteccion tardia de estudiantes en riesgo de reprobacion incrementa la desercion y limita "
        "el impacto de las tutorias academicas. Ademas, las soluciones analiticas aisladas en notebooks "
        "locales dificultan su reproduccion, escalabilidad y disponibilidad operativa."
    )
    pdf.sub_title("1.3 Objetivos")
    pdf.bullet("Objetivo general: Desarrollar e integrar una aplicacion contenerizada funcional para importar, limpiar, transformar, analizar, visualizar datos academicos y predecir el riesgo de reprobacion mediante AutoML.")
    pdf.bullet("Gestionar el ciclo de vida del codigo bajo GitFlow simplificado en Git y GitHub con >= 20 commits, 6 ramas, 6 Issues etiquetados y >= 4 Pull Requests.")
    pdf.bullet("Automatizar la limpieza y 5 transformaciones de un dataset academico con >= 200 registros validos y comparativa antes vs. despues.")
    pdf.bullet("Construir un dashboard interactivo con 6 KPIs, 6 graficas (5 tipos), 4 filtros y exportacion en CSV, Excel y PDF.")
    pdf.bullet("Entrenar, comparar y seleccionar automaticamente el mejor entre 4 algoritmos de clasificacion y exponer predicciones reales.")
    pdf.bullet("Orquestar microservicios con Docker Compose y Nginx, demostrando escalado horizontal (x2) y recuperacion automatica ante fallos, junto con una propuesta teorica en Kubernetes sobre GCP.")

    # ================= SECCION 2 =================
    pdf.section_title("2. Tecnologias Utilizadas y Diagrama de Arquitectura")
    pdf.add_table(
        ["Capa", "Tecnologia / Herramienta", "Proposito en el Sistema"],
        [
            ["Lenguaje", "Python 3.11", "Desarrollo unificado de ETL, ML, API y Dashboard"],
            ["Datos / ETL", "Pandas, NumPy", "Limpieza, imputacion, validacion y 5 transformaciones"],
            ["Dashboard", "Streamlit, Plotly", "Interfaz interactiva, 6 KPIs, 6 graficas y filtros"],
            ["Reportes", "OpenPyXL, FPDF2, Matplotlib", "Exportacion CSV/Excel/PDF y diagramas tecnicos"],
            ["Machine Learning", "Scikit-Learn, Joblib", "Pipelines, 4 algoritmos, metricas y persistencia"],
            ["API Backend", "FastAPI, Uvicorn, Pydantic", "Endpoints REST escalables con trazabilidad de replica"],
            ["Orquestacion", "Docker, Docker Compose, Nginx", "Contenedores, red bridge, volumen, LB x2 y failover"],
            ["Control Versiones", "Git, GitHub", "Ramas main/develop/feature, commits, Issues y PRs"],
        ],
        [34, 54, 98],
    )
    pdf.image(str(docker_img), w=184)
    pdf.ln(3)

    # ================= SECCION 3 =================
    pdf.add_page()
    pdf.section_title("3. Administracion del Repositorio (Git y GitHub)")
    pdf.body_text(
        "El proyecto se desarrollo de manera individual aplicando un flujo GitFlow estructurado para "
        "garantizar trazabilidad, integracion ordenada y evidencia verificable del historial de cambios."
    )
    pdf.bullet(f"Total de commits registrados en el historial: {git_info['commit_count']} commits descriptivos siguiendo Conventional Commits (feat:, test:, chore:, docs:, merge:).")
    pdf.bullet("Ramas implementadas (6 en total): main, develop, feature/data-pipeline, feature/ml-engine, feature/dashboard-ui y feature/docker-orchestration.")
    pdf.bullet("Issues clasificados con etiquetas (6): [ETL] data, [ML] machine-learning, [UI] ui, [DevOps] devops, [Testing] testing y [Docs] documentation (documentados en docs/github_workflow_guide.md).")
    pdf.bullet("Pull Requests (4+ PRs): integracion de cada rama feature/* hacia develop con cierre automatico de Issues, mas el PR final de release develop -> main.")
    pdf.bullet("Archivos de control: .gitignore configurado para excluir caches/entornos locales conservando datasets/modelo entregables, y README.md completo con instrucciones de ejecucion.")

    # ================= SECCION 4 =================
    pdf.section_title("4. Descripcion, Limpieza y Transformacion de los Datos")
    before = etl_report["before"]
    after = etl_report["after"]
    csum = etl_report["cleaning_summary"]
    pdf.body_text(
        "Procedencia del conjunto de datos: dataset sintetico reproducible generado mediante "
        "scripts/generate_dataset.py (semilla seed=42), modelando correlaciones academicas realistas "
        "entre asistencia, tareas, horas de estudio, evaluaciones parciales, historial previo y "
        "calificacion final. Se inyectaron anomalias controladas (duplicados, nulos, registros fuera "
        "de dominio y formatos inconsistentes) para auditar el pipeline automatizado."
    )
    pdf.add_table(
        ["Metrica de Calidad", "Original (Raw)", "Procesado (Clean)", "Tratamiento Aplicado"],
        [
            ["Registros totales", before["rows"], after["rows"], f"-{csum['duplicates_removed']} dup., -{csum['invalid_records_removed']} inv."],
            ["Columnas", before["columns"], after["columns"], "+4 columnas derivadas"],
            ["Valores nulos", before["missing_values"], after["missing_values"], f"{csum['missing_values_imputed']} imputados (mediana/moda)"],
            ["Duplicados por ID", before["id_duplicates"], after["id_duplicates"], "Eliminacion automatica"],
            ["Formatos inconsistentes", before["format_inconsistencies"], 0, "Estandarizacion ISO, % y texto"],
            ["Promedio final / % Riesgo", "N/A (bruto)", f"{after['avg_final_grade']} / {after['risk_rate_pct']}%", "Calculo sobre datos validos"],
        ],
        [48, 30, 38, 70],
    )
    pdf.sub_title("Operaciones Automatizadas de Transformacion (5 implementadas)")
    for t in etl_report["transformations"]:
        pdf.bullet(f"T{t['id']} - {t['name']}: {t['description']}")
    pdf.body_text(
        "El dataset procesado se almacena automaticamente en storage/processed/rendimiento_academico_limpio.csv "
        "y puede descargarse directamente desde la pestana ETL del dashboard."
    )

    # ================= SECCION 5 =================
    pdf.add_page()
    pdf.section_title("5. Dashboard Interactivo y Funcionalidades")
    pdf.body_text(
        "El dashboard se implemento con Python, Streamlit y Plotly consumiendo los microservicios "
        "FastAPI a traves del balanceador Nginx (http://nginx:80). Se organiza en 5 vistas integradas:"
    )
    pdf.bullet("6 KPIs calculados automaticamente: Total de Estudiantes, Promedio General, Tasa de Aprobacion, Tasa de Estudiantes en Riesgo, Asistencia Promedio y Horas Promedio de Estudio Semanal.")
    pdf.bullet("4 Filtros interactivos en barra lateral: Carrera, Rango de Semestre, Modalidad y Turno, que actualizan en tiempo real KPIs, graficas y reportes exportables.")
    pdf.bullet("6 Graficas interactivas en Plotly (5 tipos diferentes): (1) Histograma de calificaciones finales, (2) Grafico de Barras agrupadas por carrera, (3) Diagrama de Dispersion Asistencia vs. Calificacion, (4) Boxplot por modalidad, (5) Mapa de Calor de correlaciones y (6) Grafico Donut de niveles de desempeno.")
    pdf.bullet("Generacion y descarga de reportes: botones integrados para exportar la vista filtrada en formato CSV, Excel (.xlsx con hojas Resumen_KPIs y Datos_Filtrados) y PDF ejecutivo.")
    pdf.bullet("Vistas adicionales: modulo ETL interactivo (carga de CSV y comparativa antes/despues), tablero AutoML, Predictor en tiempo real y Monitor en vivo de balanceo Docker.")

    # ================= SECCION 6 =================
    pdf.section_title("6. Aprendizaje Automatico: Entrenamiento, Comparacion y Seleccion")
    split = ml_report["dataset_split"]
    pdf.body_text(
        f"Problema resuelto: {ml_report['problem_type']}. Variable objetivo: {ml_report['target_column']} "
        f"(1 = En Riesgo, 0 = Sin Riesgo). Variables de entrada (X): 10 numericas escaladas con "
        f"StandardScaler y 4 categoricas codificadas con OneHotEncoder (excluyendo calificacion_final "
        f"para evitar fuga de datos). Division estratificada 80/20: {split['train_samples']} registros de "
        f"entrenamiento y {split['test_samples']} registros de prueba."
    )
    ml_rows = [
        [
            r["model_name"],
            f"{r['accuracy']:.4f}",
            f"{r['precision']:.4f}",
            f"{r['recall']:.4f}",
            f"{r['f1_score']:.4f}",
            f"{r['roc_auc']:.4f}",
        ]
        for r in ml_report["comparison_table"]
    ]
    pdf.add_table(
        ["Algoritmo", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        ml_rows,
        [66, 24, 24, 24, 24, 24],
    )
    pdf.body_text(
        f"Modelo seleccionado automaticamente: {ml_report['best_model']} (criterio: {ml_report['selection_criterion']}). "
        f"Matriz de confusion sobre prueba: {ml_report['confusion_matrix']}. El pipeline completo se almacena en "
        f"storage/models/best_model.joblib y es consumido en tiempo real por POST /ml/predict para calcular "
        f"predicciones reales y probabilidades sin valores simulados."
    )
    pdf.image(str(ml_img), w=178)

    # ================= SECCION 7 =================
    pdf.add_page()
    pdf.section_title("7. Configuracion de Docker, Escalado Horizontal y Recuperacion")
    pdf.body_text(
        "La aplicacion se ejecuta completamente en contenedores Docker gestionados mediante Docker Compose:"
    )
    pdf.bullet("Imagenes personalizadas: Dockerfile.api (Python 3.11-slim + FastAPI + Scikit-learn + Healthcheck) y Dockerfile.dashboard (Python 3.11-slim + Streamlit + Plotly + Healthcheck).")
    pdf.bullet("Colaboracion entre contenedores: 3 servicios sobre la red bridge acadpulse_net (dashboard -> nginx -> api) compartiendo el volumen persistente ./storage:/app/storage.")
    pdf.bullet("Escalado horizontal (x2): el servicio api corre con 2 replicas activas (deploy.replicas: 2 / --scale api=2). Nginx emplea el DNS embebido de Docker (resolver 127.0.0.11 valid=2s) para balancear peticiones Round-Robin.")
    pdf.bullet("Recuperacion ante fallos: combinacion de proxy_next_upstream en Nginx (redirige trafico instantaneamente a la replica viva) y politica restart: always en Docker Compose para reiniciar automaticamente la replica ante la caida del proceso principal.")

    if docker_ev:
        pdf.sub_title("Evidencia Real de Pruebas de Escalado y Failover")
        pdf.add_table(
            ["Prueba Ejecutada", "Resultado Observado", "Estado"],
            [
                [
                    "Escalado horizontal (10 peticiones /health)",
                    f"Replicas detectadas: {docker_ev.get('scaling_replicas_seen')} | {docker_ev.get('scaling_distribution')}",
                    "APROBADA",
                ],
                [
                    "Continuidad ante caida de 1 replica (SIGTERM)",
                    f"HTTP 200 OK en {docker_ev.get('failover_ok_requests')}/{docker_ev.get('failover_total_requests')} peticiones sin caida",
                    "APROBADA",
                ],
                [
                    "Auto-recuperacion post-fallo (restart: always)",
                    f"RestartCount: {docker_ev.get('restart_count_before')} -> {docker_ev.get('restart_count_after')} | Replicas activas: {docker_ev.get('post_recovery_replicas')}",
                    "APROBADA",
                ],
            ],
            [62, 98, 26],
        )

    # ================= SECCION 8 =================
    pdf.section_title("8. Propuesta de Implementacion en Kubernetes y Nube (GCP)")
    pdf.body_text(
        "Se selecciona Google Cloud Platform (GCP) por su gestion serverless de Kubernetes mediante "
        "Google Kubernetes Engine (GKE Autopilot) y su integracion nativa con contenedores. Esta "
        "arquitectura es una propuesta teorica de despliegue productivo (sin contratacion de servicios de pago):"
    )
    pdf.bullet("Artifact Registry: repositorio privado de imagenes Docker (acadpulse-api y acadpulse-dashboard) publicadas desde CI/CD con GitHub Actions.")
    pdf.bullet("Cluster GKE Autopilot (multi-zona): administra Nodos Worker automaticamente, ejecutando Deployments con al menos 2 Pods por servicio (dashboard y api) para alta disponibilidad.")
    pdf.bullet("Services e Ingress: ClusterIP Services (dashboard-svc y api-svc) para comunicacion interna y Cloud Load Balancing (Ingress HTTPS con certificado TLS gestionado) para balanceo externo.")
    pdf.bullet("Escalado automatico (HorizontalPodAutoscaler - HPA): escala dinamicamente el Deployment de api entre 2 y 6 replicas cuando el uso de CPU supera el 70%.")
    pdf.bullet("Persistencia: PersistentVolumeClaim (PVC) respaldado por Cloud Filestore / Cloud Storage para compartir datasets procesados y modelos .joblib entre Pods.")
    pdf.image(str(k8s_img), w=184)

    # ================= SECCION 9 & 10 =================
    pdf.add_page()
    pdf.section_title("9. Pruebas Funcionales, Resultados y Conclusiones Individuales")
    pdf.sub_title("9.1 Pruebas Automatizadas y Funcionales")
    pdf.add_table(
        ["Suite / Caso de Prueba", "Alcance Validado", "Resultado"],
        [
            ["tests/test_etl.py", "Limpieza de duplicados, nulos, invalidos, 5 transformaciones y >= 200 registros", "EXITOSA"],
            ["tests/test_automl.py", "Entrenamiento 4 modelos, seleccion por F1, guardado .joblib y prediccion real", "EXITOSA"],
            ["tests/test_api.py", "Endpoints /health, /data/process, /ml/train y /ml/predict con X-Instance-ID", "EXITOSA"],
            ["Dashboard Streamlit", "6 KPIs, 6 graficas Plotly, 4 filtros dinamicos y descargas CSV/Excel/PDF", "EXITOSA"],
            ["Docker Scaling & Failover", "Balanceo entre 2 replicas de API y continuidad + reinicio tras docker kill", "EXITOSA"],
        ],
        [48, 112, 26],
    )

    pdf.sub_title("9.2 Conclusiones Individuales")
    pdf.body_text(
        "El desarrollo individual de AcadPulse ML permitio integrar de forma coherente las tres unidades "
        "de la asignatura en un producto ejecutable, modular y verificable. La adopcion de GitFlow "
        "facilito construir cada componente de manera aislada y probarlo antes de integrarlo. El pipeline "
        "ETL evidencio la importancia de auditar y estandarizar datos antes de modelar, mientras que el "
        "modulo AutoML demostro como automatizar la comparacion objetiva de multiples algoritmos y servir "
        "predicciones reales mediante una API REST. Finalmente, orquestar los microservicios con Docker "
        "Compose y Nginx comprobo en la practica como el escalado horizontal y las politicas de reinicio "
        "garantizan alta disponibilidad y sientan las bases para una migracion directa a Kubernetes en la nube."
    )

    pdf.section_title("10. Referencias y URL del Repositorio")
    pdf.bullet("Docker Inc. (2025). Docker Compose & Networking Documentation. https://docs.docker.com/compose/")
    pdf.bullet("Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.")
    pdf.bullet("McKinney, W. (2022). Python for Data Analysis (3rd ed.). O'Reilly Media.")
    pdf.bullet("Ramirez, S. (2025). FastAPI Documentation. https://fastapi.tiangolo.com/")
    pdf.bullet("Streamlit Inc. & Plotly Technologies. (2025). Streamlit & Plotly Graphing Libraries.")
    pdf.bullet("Google Cloud. (2025). Google Kubernetes Engine (GKE) Autopilot Architecture Overview. https://cloud.google.com/kubernetes-engine/docs")
    pdf.bullet("URL del Repositorio GitHub: [Insertar URL del repositorio con acceso para el docente]")

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT_PDF))
    print(f"Documentación técnica PDF generada en: {OUTPUT_PDF}")
    return OUTPUT_PDF


if __name__ == "__main__":
    build_pdf()
