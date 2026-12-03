# Guía de Flujo de Trabajo en GitHub (6 Issues + 4 Pull Requests)

> **Nota sobre modalidad individual:** El repositorio ya contiene localmente la estructura de ramas (`main`, `develop`, `feature/data-pipeline`, `feature/ml-engine`, `feature/dashboard-ui`, `feature/docker-orchestration`) y más de 20 commits significativos bajo tu cuenta de Git.

---

## Paso 1: Crear el repositorio vacío en GitHub
1. Entra a https://github.com/new
2. Nombre sugerido: `acadpulse-ml-proyecto-final`
3. Visibilidad: **Public** (o **Private** invitando al docente en *Settings → Collaborators*).
4. **NO** marques *Add a README*, *.gitignore* ni *License* (para evitar conflictos al subir el historial existente).

---

## Paso 2: Crear las 6 Etiquetas y los 6 Issues en GitHub

En la pestaña **Issues → Labels**, asegúrate de contar con las etiquetas:
`data`, `machine-learning`, `ui`, `devops`, `documentation`, `testing`

Crea estos **6 Issues** (copia y pega título, etiqueta y descripción):

### Issue #1 — `[ETL] Pipeline de importación, limpieza y 5 transformaciones de datos`
- **Etiquetas:** `data`, `enhancement`
- **Descripción:**
  > Generar dataset sintético reproducible con ≥ 200 registros válidos y anomalías controladas (duplicados, nulos, inválidos y formatos inconsistentes). Implementar `AcademicDataPipeline` con 5 transformaciones automatizadas, comparativa antes vs. después y exportación de `rendimiento_academico_limpio.csv`.

### Issue #2 — `[ML] Entrenamiento automatizado, comparación de 4 algoritmos y predictor real`
- **Etiquetas:** `machine-learning`, `enhancement`
- **Descripción:**
  > Implementar `AcademicAutoML` para clasificación de riesgo de reprobación (`en_riesgo`), separando entrenamiento y prueba (80/20 estratificado), entrenando y comparando `LogisticRegression`, `RandomForestClassifier`, `GradientBoostingClassifier` y `SVC`, seleccionando automáticamente el mejor por `F1-Score` y almacenándolo en `storage/models/best_model.joblib`.

### Issue #3 — `[UI] Dashboard interactivo Streamlit con 6 KPIs, 6 gráficas Plotly y reportes`
- **Etiquetas:** `ui`, `enhancement`
- **Descripción:**
  > Desarrollar interfaz en Streamlit conectada a FastAPI con 6 KPIs automáticos, 6 gráficas de 5 tipos distintos (Histograma, Barras, Dispersión, Boxplot, Mapa de Calor y Donut), 4 filtros interactivos, descarga de reportes (CSV, Excel y PDF) y formulario de predicción en tiempo real.

### Issue #4 — `[DevOps] Contenerización Docker Compose, Nginx LB, escalado x2 y failover`
- **Etiquetas:** `devops`, `enhancement`
- **Descripción:**
  > Crear `Dockerfile.api`, `Dockerfile.dashboard`, balanceador de carga `nginx/nginx.conf` y `docker-compose.yml` con red dedicada, volumen compartido, escalado horizontal a 2 réplicas de `api` y scripts PowerShell de demostración de escalado y recuperación ante fallos.

### Issue #5 — `[Testing] Pruebas automatizadas unitarias y de integración con pytest`
- **Etiquetas:** `testing`
- **Descripción:**
  > Crear suite `pytest` cubriendo `test_etl.py`, `test_automl.py` y `test_api.py` para validar limpieza, transformaciones, entrenamiento de los 4 modelos y predicciones reales de extremo a extremo.

### Issue #6 — `[Docs] Documentación técnica PDF, arquitectura Kubernetes/GCP y guion de video`
- **Etiquetas:** `documentation`
- **Descripción:**
  > Elaborar `README.md`, documentación técnica completa en PDF con arquitectura Docker y propuesta Kubernetes en Google Cloud Platform (GCP), además del guion cronometrado para el video demostrativo de 8–12 minutos.

---

## Paso 3: Subir ramas y generar los 4 Pull Requests reales en GitHub

Para que GitHub registre los **4 Pull Requests** abiertos y mergeados (con historial de revisión y cierre automático de issues), ejecuta estos comandos en PowerShell desde la carpeta del proyecto (reemplazando `<TU_USUARIO>`):

```powershell
# 1. Conectar tu repositorio remoto
git remote add origin https://github.com/<TU_USUARIO>/acadpulse-ml-proyecto-final.git

# 2. Subir primero main y develop desde el commit base inicial (antes de los merges)
$BASE_COMMIT = git rev-list --max-parents=0 HEAD
git push -u origin "${BASE_COMMIT}:refs/heads/main"
git push -u origin "${BASE_COMMIT}:refs/heads/develop"

# 3. Subir las 4 ramas de funcionalidades
git push -u origin feature/data-pipeline
git push -u origin feature/ml-engine
git push -u origin feature/dashboard-ui
git push -u origin feature/docker-orchestration
```

Ahora, en GitHub (**Pull Requests → New pull request**), crea y haz **Merge** en orden:
1. **PR #1:** `feature/data-pipeline` → `develop` — Descripción: `Implementa dataset sintético, ETL automatizado y pruebas. Closes #1`
2. **PR #2:** `feature/ml-engine` → `develop` — Descripción: `Implementa AutoML con 4 algoritmos, comparación y persistencia. Closes #2`
3. **PR #3:** `feature/dashboard-ui` → `develop` — Descripción: `Implementa API FastAPI, dashboard Streamlit, 6 gráficas y pruebas. Closes #3, Closes #5`
4. **PR #4:** `feature/docker-orchestration` → `develop` — Descripción: `Implementa Docker Compose, Nginx LB, escalado x2, failover y docs PDF. Closes #4, Closes #6`
5. **PR #5 (Release Final):** `develop` → `main` — Descripción: `Release v1.0.0 — Integración final de AcadPulse ML.`

Al terminar en GitHub, sincroniza tu repo local:
```powershell
git fetch origin
git checkout main
git pull origin main --ff-only
```
