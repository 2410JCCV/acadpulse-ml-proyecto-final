# AcadPulse ML — Sistema de Análisis de Rendimiento Académico y Predicción de Riesgo

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.5-F7931E)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)

> **Proyecto Final Integrador (Desarrollo Individual)**  
> **Autor:** Juan Carlos Carrillo Viveros (`217O02237`)  
> **Institución:** Instituto Tecnológico Superior de Xalapa  
> **Docente:** Miguel González García  
> **Repositorio:** https://github.com/2410JCCV/acadpulse-ml-proyecto-final  
> Sistema contenerizado de extremo a extremo para importar, limpiar, transformar, analizar y visualizar datos académicos, además de entrenar, comparar y seleccionar automáticamente un modelo de aprendizaje automático para predecir el riesgo de reprobación estudiantil.

---

## Arquitectura del Sistema

El sistema se ejecuta mediante **Docker Compose** con 3 servicios colaborando sobre la red `acadpulse_net` y un volumen persistente compartido (`./storage:/app/storage`):

1. **`dashboard` (Streamlit + Plotly)** — Interfaz interactiva accesible en `http://localhost:8501`.
2. **`nginx` (Reverse Proxy & Load Balancer)** — Balanceador Round-Robin con tolerancia a fallos expuesto en `http://localhost:8080`.
3. **`api` (FastAPI + Pandas + Scikit-learn)** — Microservicio REST escalable horizontalmente (`--scale api=2`) encargado del pipeline ETL, AutoML y predicción en tiempo real.

---

## Funcionalidades Principales

- **ETL Automatizado (`src/data/etl.py`)**:
  - Dataset sintético reproducible (`scripts/generate_dataset.py`) con 560 registros brutos y 15 columnas (más de 490 registros válidos tras limpieza).
  - Detección y tratamiento de duplicados, valores nulos, registros fuera de rango y formatos inconsistentes.
  - 5 transformaciones automatizadas, comparativa antes vs. después y exportación de `rendimiento_academico_limpio.csv`.
- **Dashboard Analítico (`src/dashboard/app.py`)**:
  - 6 indicadores KPI calculados automáticamente.
  - 6 gráficas interactivas en Plotly utilizando 5 tipos diferentes de visualización (Histograma, Barras agrupadas, Dispersión, Boxplot, Mapa de calor y Donut).
  - 4 filtros interactivos (Carrera, Semestre, Modalidad y Turno).
  - Exportación de reportes en **CSV**, **Excel (`.xlsx`)** y **PDF**.
- **Aprendizaje Automático Automatizado (`src/ml/automl.py`)**:
  - Clasificación binaria (`en_riesgo`: `0 = Sin Riesgo`, `1 = En Riesgo`).
  - Entrenamiento y comparación automática de **4 algoritmos**: `LogisticRegression`, `RandomForestClassifier`, `GradientBoostingClassifier` y `SVC`.
  - Selección automática del mejor modelo según `F1-Score`, persistencia con `joblib` e interfaz de predicción real en tiempo real.
- **Contenedores, Escalado y Tolerancia a Fallos**:
  - Imágenes personalizadas (`Dockerfile.api`, `Dockerfile.dashboard`).
  - Escalado horizontal a 2 réplicas del servicio `api`.
  - Recuperación automática ante fallos (`restart: unless-stopped` + `healthcheck` + failover en Nginx).

---

## Tecnologías Utilizadas

- **Lenguaje:** Python 3.11
- **Procesamiento de datos:** Pandas, NumPy
- **Visualización y Dashboard:** Streamlit, Plotly
- **Machine Learning:** Scikit-learn, Joblib
- **Backend API:** FastAPI, Uvicorn, Pydantic
- **Reportes y Documentación:** OpenPyXL, FPDF2, Matplotlib
- **Contenedores y Orquestación:** Docker, Docker Compose, Nginx
- **Control de versiones:** Git y GitHub (GitFlow simplificado)

---

## Instrucciones de Ejecución

### Requisitos previos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) en ejecución.
- Git instalado.

### 1. Clonar el repositorio
```bash
git clone https://github.com/2410JCCV/acadpulse-ml-proyecto-final.git
cd acadpulse-ml-proyecto-final
```

### 2. Levantar el sistema con escalado horizontal (2 réplicas de la API)
```powershell
docker compose up -d --build --scale api=2
```

### 3. Acceder a los servicios
- **Dashboard Interactivo (Streamlit):** http://localhost:8501
- **API Balanceada (Nginx → FastAPI x2):** http://localhost:8080/health
- **Documentación Swagger de la API:** http://localhost:8080/docs

### 4. Ejecutar pruebas automatizadas (`pytest`)
```powershell
docker compose run --rm api pytest -v tests/
```

### 5. Demostración de escalado horizontal y recuperación ante fallos
```powershell
# Probar balanceo entre las 2 instancias de la API
.\scripts\demo_scaling.ps1

# Simular caída de un contenedor (docker kill) y validar continuidad + auto-recuperación
.\scripts\demo_failover.ps1
```

### 6. Detener los servicios
```powershell
docker compose down
```

---

## Estructura del Repositorio

```text
├── docker-compose.yml
├── Dockerfile.api
├── Dockerfile.dashboard
├── nginx/nginx.conf
├── src/
│   ├── data/etl.py
│   ├── ml/automl.py
│   ├── api/main.py
│   └── dashboard/
│       ├── app.py
│       └── reports.py
├── scripts/
│   ├── generate_dataset.py
│   ├── demo_scaling.ps1
│   ├── demo_failover.ps1
│   ├── build_docs_pdf.py
│   └── create_deliverable_zip.ps1
├── tests/
│   ├── test_etl.py
│   └── test_automl.py
├── storage/
│   ├── raw/
│   ├── processed/
│   └── models/
└── docs/
```

---

## Documentación Adicional

- Documentación técnica completa (PDF): [`docs/Documentacion_Tecnica_AcadPulse_ML.pdf`](docs/Documentacion_Tecnica_AcadPulse_ML.pdf)
- Guía de flujo GitHub (6 Issues y 4 Pull Requests): [`docs/github_workflow_guide.md`](docs/github_workflow_guide.md)
- Guion para video demostrativo (8–12 min): [`docs/guion_video.md`](docs/guion_video.md)
