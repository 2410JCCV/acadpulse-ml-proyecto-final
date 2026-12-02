# Guion para Video Demostrativo — AcadPulse ML (Duración objetivo: 9 a 11 minutos)

> **Recomendación de grabación:** Usa OBS Studio o Microsoft Teams (reunión individual con grabación de pantalla y micrófono en 1080p). Ten abiertas previamente:
> 1. Tu repositorio en GitHub.
> 2. Visual Studio Code o terminal PowerShell en `HSN_proyecto_final`.
> 3. El navegador en `http://localhost:8501` (Dashboard) y `http://localhost:8080/docs` (Swagger API).

---

## Minuto 0:00 – 1:15 | Presentación, Problemática y Arquitectura
- **Qué mostrar:** Portada del PDF técnico y diagrama de arquitectura en `README.md`.
- **Qué decir:**
  - Saludo, nombre completo, aclaración de desarrollo individual y nombre del sistema: **AcadPulse ML** (Sistema de Análisis de Rendimiento Académico y Predicción de Riesgo de Reprobación).
  - Problemática: muchas instituciones detectan el riesgo de reprobación demasiado tarde; este sistema integra limpieza automatizada de datos, analítica interactiva, Machine Learning automatizado y microservicios contenerizados.
  - Explicar brevemente los 3 servicios Docker (`dashboard`, `nginx` y `api` con 2 réplicas) + el volumen compartido `./storage`.

## Minuto 1:15 – 2:45 | Gestión de Repositorio con Git y GitHub
- **Qué mostrar:** Navegador en GitHub (ramas, commits, 6 Issues con etiquetas y 4+ Pull Requests) + `git log --all --graph --oneline -n 25` en terminal.
- **Qué decir:**
  - Mostrar las 6 ramas: `main`, `develop` y las 4 ramas `feature/*`.
  - Mostrar los más de 20 commits descriptivos siguiendo Conventional Commits.
  - Mostrar los 6 Issues clasificados con etiquetas (`data`, `machine-learning`, `ui`, `devops`, `testing`, `documentation`) y los Pull Requests integrados hacia `develop` y `main`.
  - Mostrar brevemente `.gitignore` y `README.md`.

## Minuto 2:45 – 4:30 | Importación, Limpieza y Transformación de Datos (ETL)
- **Qué mostrar:** Pestaña **2. Importación y Limpieza (ETL)** en `http://localhost:8501`.
- **Qué decir:**
  - Explicar la procedencia del dataset sintético reproducible (`scripts/generate_dataset.py`: 560 registros brutos, 15 columnas, con duplicados, nulos, registros inválidos y formatos inconsistentes).
  - Subir el archivo `storage/raw/rendimiento_academico_raw.csv` (o dar clic en **Re-ejecutar ETL sobre Dataset Base**).
  - Mostrar la tabla **Comparativa Antes vs. Después**: cómo bajan los duplicados, inválidos y nulos a cero, quedando más de 500 registros válidos.
  - Explicar las **5 transformaciones automatizadas** y descargar en vivo el archivo `rendimiento_academico_limpio.csv`.

## Minuto 4:30 – 6:30 | Dashboard Interactivo, KPIs, 6 Gráficas y Reportes
- **Qué mostrar:** Pestaña **1. Dashboard Analítico** en `http://localhost:8501`.
- **Qué decir:**
  - Señalar los **6 KPIs automáticos** en la parte superior.
  - Mover los **4 filtros interactivos** en la barra lateral (`Carrera`, `Semestre`, `Modalidad`, `Turno`) para demostrar que KPIs y gráficas se actualizan dinámicamente.
  - Recorrer las **6 gráficas de 5 tipos distintos** en Plotly (Histograma, Barras agrupadas, Dispersión, Boxplot, Mapa de calor y Donut), resaltando un hallazgo real (p. ej. la fuerte correlación entre asistencia/tareas y calificación final).
  - Hacer clic en descargar **Reporte Ejecutivo PDF** (y mostrarlo abierto) y mencionar que también exporta en **CSV** y **Excel**.

## Minuto 6:30 – 8:15 | Aprendizaje Automático (AutoML) y Predictor Real
- **Qué mostrar:** Pestaña **3. Aprendizaje Automático (AutoML)** y Pestaña **4. Predictor en Tiempo Real**.
- **Qué decir:**
  - Explicar variables de entrada (`X`), variable objetivo binaria (`en_riesgo`) y separación 80% entrenamiento / 20% prueba estratificado.
  - Hacer clic en **Re-entrenar y Comparar 4 Modelos** (`Logistic Regression`, `Random Forest`, `Gradient Boosting`, `SVC`).
  - Mostrar la tabla comparativa con Accuracy, Precision, Recall, F1-Score y ROC-AUC, el modelo ganador seleccionado automáticamente, la matriz de confusión y su archivo `best_model.joblib`.
  - Pasar a **Predictor en Tiempo Real**: probar dos casos contrastantes:
    1. Estudiante con asistencia 95%, parciales 90 y 0 reprobadas → muestra **Sin Riesgo** con probabilidad baja.
    2. Estudiante con asistencia 55%, parciales 50 y 3 reprobadas → muestra **En Riesgo de Reprobación** con probabilidad alta y recomendaciones.
  - Destacar el **`instance_id`** del contenedor réplica que procesó la predicción.

## Minuto 8:15 – 10:15 | Docker, Escalado Horizontal (x2), Failover y Propuesta Kubernetes/GCP
- **Qué mostrar:** Terminal PowerShell + Pestaña **5. Docker: Escalado y Resiliencia** + diagrama Kubernetes del PDF.
- **Qué decir:**
  - Mostrar `docker compose ps` evidenciando las **2 instancias de `api`**, `nginx` y `dashboard`.
  - Ejecutar `.\scripts\demo_scaling.ps1` (o el botón de la Pestaña 5) para comprobar que las solicitudes se balancean entre las **2 réplicas**.
  - Ejecutar `.\scripts\demo_failover.ps1`: se ve el `docker kill` de una réplica, cómo el servicio **sigue respondiendo HTTP 200 OK** sin caída gracias a la segunda réplica y Nginx, y cómo Docker reinicia automáticamente el contenedor caído (`restart: unless-stopped`).
  - Cerrar mostrando el **diagrama de arquitectura Kubernetes sobre Google Cloud Platform (GKE Autopilot)** en el PDF y resumiendo las conclusiones individuales.
