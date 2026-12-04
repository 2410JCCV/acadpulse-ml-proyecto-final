# Guion Teleprompter (Palabra por Palabra) — Salir en 1 Sola Toma (~8:45 min)

> **Truco para grabarlo sin sufrir:** Abre este archivo en tu **celular** (o en una segunda pantalla / ventana flotante que no estés compartiendo) y **literalmente solo lee los bloques entre comillas** a ritmo normal mientras haces los clics marcados en **[ACCIÓN]**.  
> **Duración calculada leyendo normal:** **8 min 30 s a 9 min 15 s** (cumple el rango obligatorio de **8 a 12 minutos** sin alargarte de más).

---

## Preparación de 30 segundos ANTES de darle "Grabar"

1. Abre una terminal **PowerShell** en la carpeta `HSN_proyecto_final` y asegúrate de que los contenedores estén arriba corriendo esto:
   ```powershell
   docker compose up -d --scale api=2
   ```
2. Deja abiertas en tu navegador **3 pestañas en este orden**:
   - **Pestaña A:** `https://github.com/2410JCCV/acadpulse-ml-proyecto-final`
   - **Pestaña B:** `http://localhost:8501` *(Dashboard AcadPulse ML)*
   - **Pestaña C:** El archivo PDF abierto (`docs/Documentacion_Tecnica_AcadPulse_ML.pdf`) en la **Página 1 (Portada)**.
3. Deja lista tu ventana de **PowerShell** limpia (`clear`) en la carpeta del proyecto.
4. Dale **Iniciar grabación** en OBS o Teams y empieza a leer:

---

## BLOQUE 1 — Presentación y Arquitectura (0:00 – 1:00)

**[ACCIÓN]:** Muestra el PDF en la **Página 1 (Portada)** y a mitad del texto baja a la **Página 3 (Diagrama Docker)**.

> "Buen día. Mi nombre es **Juan Carlos Carrillo Viveros**, con matrícula **217O02237**, del **Instituto Tecnológico Superior de Xalapa**. Presento de manera individual mi proyecto final integrador titulado **AcadPulse ML**, un sistema contenerizado de análisis de rendimiento académico y predicción automatizada de riesgo de reprobación.
>
> La problemática que resuelve el sistema es la detección tardía de alumnos en riesgo de reprobar debido a datos dispersos, sucios o sin modelos predictivos en producción.
>
> **[Baja a la Página 3 del PDF para mostrar el diagrama de arquitectura Docker]**
>
> Como se observa en el diagrama de arquitectura, la solución integra tres servicios sobre una red privada de Docker llamada `acadpulse_net`: un contenedor **Streamlit con Plotly** para el dashboard en el puerto 8501, un balanceador de carga **Nginx** en el puerto 8080, y un microservicio **FastAPI con Pandas y Scikit-learn** escalado horizontalmente a **dos réplicas**, compartiendo almacenamiento persistente en el volumen `./storage` para conservar los datasets y el modelo entrenado."

---

## BLOQUE 2 — Repositorio Git y GitHub (1:00 – 2:15)

**[ACCIÓN]:** Cambia al navegador en **GitHub** (`https://github.com/2410JCCV/acadpulse-ml-proyecto-final`).

> "Pasando al punto uno, la administración del repositorio en Git y GitHub. Aquí se encuentra el repositorio exclusivo del proyecto.
>
> **[Haz clic en el botón de ramas `branches` arriba a la izquierda]**
> Primero, contamos con las **seis ramas** solicitadas: la rama principal `main`, la rama de integración `develop`, y las cuatro ramas de funcionalidades: `feature/data-pipeline`, `feature/ml-engine`, `feature/dashboard-ui` y `feature/docker-orchestration`.
>
> **[Regresa a `Code` y haz clic en `32 Commits`]**
> Contamos con **32 commits significativos y descriptivos** siguiendo la convención *Conventional Commits*, superando el mínimo de veinte.
>
> **[Haz clic en la pestaña `Issues` y luego en `Closed`]**
> En la sección de Issues tenemos los **seis Issues** del proyecto debidamente clasificados mediante etiquetas personalizadas como `data`, `machine-learning`, `ui`, `devops`, `testing` y `documentation`.
>
> **[Haz clic en la pestaña `Pull Requests` y luego en `Closed`]**
> Y en Pull Requests tenemos **cinco Pull Requests fusionados**: los cuatro correspondientes a cada rama funcional hacia `develop`, más el Pull Request de lanzamiento final de `develop` hacia `main`.
>
> **[Regresa a la pestaña `Code` y baja rápido por el `README.md`]**
> Finalmente, el repositorio cuenta con su `.gitignore` configurado y un `README.md` completo con arquitectura, tecnologías e instrucciones de ejecución."

---

## BLOQUE 3 — Importación, Limpieza y Transformación ETL (2:15 – 3:55)

**[ACCIÓN]:** Cambia a la pestaña del **Dashboard** (`http://localhost:8501`) y entra a la pestaña **`2. Importación y Limpieza (ETL)`**.

> "Ahora pasamos al módulo dos: importación, limpieza y transformación de datos. El sistema utiliza un conjunto de datos sintético reproducible, documentado en el script `generate_dataset.py`, que simula el historial académico estudiantil e inyecta errores reales para auditar el proceso de limpieza.
>
> **[Haz clic en el botón azul `Re-ejecutar ETL sobre Dataset Base` (o sube `storage/raw/rendimiento_academico_raw.csv` y dale procesar)]**
> Al ejecutar el pipeline automatizado a través de la API, podemos ver en pantalla la **comparativa entre los datos originales y los datos procesados**:
> - Iniciamos con **560 registros brutos** y **15 columnas**.
> - El sistema detectó y eliminó automáticamente registros duplicados y registros fuera de rango válido, como edades negativas o calificaciones mayores a cien; imputó los valores nulos mediante mediana y moda, y corrigió todos los formatos inconsistentes.
> - Como resultado obtenemos **506 registros cien por ciento válidos** —más del doble del mínimo de 200 requerido—, **cero valores nulos**, **cero duplicados** y **19 columnas**.
>
> **[Señala con el mouse la lista de las 5 operaciones de transformación y las dos tablas de abajo]**
> Aquí abajo se listan las **cinco transformaciones automatizadas** aplicadas: normalización de texto y categorías; estandarización de números, porcentajes y fechas al formato ISO; depuración e imputación estadística; ingeniería de características creando el promedio de parciales y el índice de compromiso; y discretización del nivel de desempeño junto con la variable objetivo `en_riesgo`.
>
> **[Haz clic en el botón `Descargar Dataset Limpio (rendimiento_academico_limpio.csv)`]**
> También podemos comparar una muestra del antes y después, y descargar directamente el archivo CSV con los datos limpios."

---

## BLOQUE 4 — Dashboard Analítico, KPIs, Filtros, Gráficas y Reportes (3:55 – 5:35)

**[ACCIÓN]:** Haz clic en la pestaña **`1. Dashboard Analítico`**.

> "En el módulo tres tenemos el dashboard interactivo desarrollado con Streamlit y Plotly.
>
> **[Señala con el mouse la fila superior de métricas]**
> En la parte superior se calculan automáticamente **seis indicadores KPI**: el total de estudiantes analizados, el promedio general de calificación, la tasa de aprobación, el porcentaje de estudiantes en riesgo, la asistencia promedio y las horas promedio de estudio semanal.
>
> **[En la barra lateral izquierda, quita una carrera en `1. Carrera` o mueve el slider `2. Rango de Semestre`, espera 1 segundo a que cambien las gráficas, y vuélvelo a dejar completo]**
> En el panel izquierdo contamos con **cuatro filtros interactivos**: carrera, rango de semestre, modalidad y turno. Como se observa, al modificar cualquiera de estos filtros se recalculan en tiempo real tanto los seis KPIs como todas las visualizaciones.
>
> **[Baja despacio mostrando las 6 gráficas de 2 en 2]**
> El tablero incluye **seis gráficas interactivas empleando cinco tipos de visualización distintos**:
> 1. Un **histograma** con la distribución de calificaciones finales separada por condición de riesgo.
> 2. Un **gráfico de barras agrupadas** comparando el promedio final contra el porcentaje de riesgo por carrera.
> 3. Un **diagrama de dispersión** entre asistencia y calificación final, donde el tamaño representa las horas de estudio.
> 4. Un **diagrama de caja o boxplot** para analizar la dispersión de calificaciones según la modalidad presencial, híbrida o en línea.
> 5. Un **mapa de calor** con la matriz de correlación entre las variables numéricas, donde destaca el peso de los parciales, tareas y asistencia.
> 6. Y un **gráfico de dona** con la proporción de alumnos en nivel excelente, satisfactorio y en riesgo.
>
> **[Baja al final de la pestaña y haz clic en `Descargar Reporte Ejecutivo PDF` (y si quieres abre el PDF descargado 2 segundos)]**
> Finalmente, en la parte inferior podemos generar y descargar el reporte de los datos filtrados tanto en **CSV**, como en **Excel** y en **PDF ejecutivo**."

---

## BLOQUE 5 — Aprendizaje Automático y Predictor en Vivo (5:35 – 7:20)

**[ACCIÓN]:** Entra a la pestaña **`3. Aprendizaje Automático (AutoML)`**.

> "Pasamos al módulo cuatro: aprendizaje automático. El sistema resuelve un problema de **clasificación binaria supervisada** donde la variable objetivo es `en_riesgo`. Como variables de entrada utilizamos diez variables numéricas escaladas con `StandardScaler` y cuatro categóricas codificadas con `OneHotEncoder`, excluyendo la calificación final para evitar fuga de datos. Los datos se dividen de forma estratificada en **80 por ciento entrenamiento**, con 404 muestras, y **20 por ciento prueba**, con 102 muestras.
>
> **[Haz clic en el botón `Re-entrenar y Comparar 4 Modelos`]**
> Al ejecutar el entrenamiento automatizado, el backend entrena y evalúa **cuatro algoritmos distintos**: *Random Forest*, *Support Vector Machine*, *Gradient Boosting* y *Regresión Logística*.
>
> **[Señala la tabla comparativa, la gráfica de barras y la matriz de confusión]**
> En la tabla comparativa se muestran las métricas reales obtenidas, y el sistema selecciona y almacena automáticamente en `best_model.joblib` al ganador por mayor *F1-Score*, que en este caso es **Random Forest** con un **F1-Score de 0.9398**, exactitud de **95.1 por ciento** y **ROC-AUC de 0.9933**, junto con su matriz de confusión.
>
> **[Cambia a la pestaña `4. Predictor en Tiempo Real`]**
> Ahora probamos la interfaz de predicción real consumiendo el modelo guardado:
>
> **[Deja los valores altos/buenos o pon Asistencia `92`, Parcial 1 `88`, Parcial 2 `90`, Reprobadas `0`, y haz clic en `Calcular Predicción Real`]**
> Primero ingresamos un estudiante con buena asistencia, buenos parciales y cero materias reprobadas. El modelo evalúa los datos reales y predice **Sin Riesgo**, con una probabilidad de riesgo cercana al cero por ciento, mostrándonos incluso el identificador del contenedor réplica que procesó la solicitud.
>
> **[Ahora mueve los sliders a Asistencia `55`, Horas `3`, Tareas `45`, Parcial 1 `50`, Parcial 2 `48`, Reprobadas `3`, y vuelve a dar clic en `Calcular Predicción Real`]**
> Ahora cambiamos los datos a un perfil crítico con baja asistencia, bajas calificaciones parciales y materias reprobadas previas. Al calcular nuevamente, el modelo detecta **En Riesgo de Reprobación** con nivel alto, actualiza el medidor de probabilidad y genera recomendaciones académicas específicas."

---

## BLOQUE 6 — Contenedores Docker, Escalado, Failover y Nube (7:20 – 8:55)

**[ACCIÓN]:** Cambia a la pestaña **`5. Docker: Escalado y Resiliencia`** del Dashboard y haz clic en **`Probar Balanceo de Carga Ahora`**.

> "Por último, pasamos al módulo cinco: contenedores, orquestación y arquitectura en la nube. Desde esta pestaña podemos lanzar doce peticiones seguidas hacia Nginx y comprobar gráficamente cómo la carga se reparte entre las **dos instancias activas** del servicio FastAPI.
>
> **[Cambia a tu ventana de `PowerShell` y ejecuta: `docker compose ps`]**
> En la terminal verificamos con `docker compose ps` que están corriendo los cuatro contenedores sobre imágenes personalizadas creadas con `Dockerfile.api` y `Dockerfile.dashboard`, conectados en red y con volumen persistente.
>
> **[Ejecuta en PowerShell: `.\scripts\demo_scaling.ps1`]**
> Con este script confirmamos por consola el escalado horizontal: las diez peticiones responden código 200 y son atendidas alternadamente por las dos réplicas del contenedor API.
>
> **[Ejecuta en PowerShell: `.\scripts\demo_failover.ps1` y deja que corra completo (~8 segundos)]**
> Y ahora demostramos la **recuperación automática ante fallos**. El script detiene abruptamente el proceso principal de una de las dos réplicas. Como se observa en verde, durante la caída el sistema **no pierde ninguna petición**: todas responden `HTTP 200 OK` porque Nginx redirige el tráfico a la réplica sana. Segundos después, gracias a la política `restart: always`, Docker levanta automáticamente el contenedor caído, el contador `RestartCount` sube a uno, y ambas réplicas vuelven a repartirse el tráfico.
>
> **[Cambia al PDF en la `Página 7` donde está el diagrama `Arquitectura Propuesta en Kubernetes (GKE Autopilot) sobre Google Cloud Platform`]**
> Finalmente, en la documentación técnica se incluye nuestra propuesta de despliegue en la nube utilizando **Google Cloud Platform** y **Kubernetes con GKE Autopilot**: las imágenes se almacenan en *Artifact Registry*, un *Cloud Load Balancer* con *Ingress HTTPS* recibe el tráfico externo y lo dirige mediante *Services ClusterIP* hacia los *Deployments* del dashboard y de la API distribuidos en múltiples *Nodos Worker* y *Pods*, con un *HorizontalPodAutoscaler* escalando de dos a seis réplicas y almacenamiento compartido mediante *PersistentVolumeClaims*.
>
> Con esto queda demostrado el funcionamiento integral de **AcadPulse ML**. Muchas gracias."

**[ACCIÓN]:** Detén la grabación. ¡Verifica que el archivo de video marque **entre 8:05 y 11:55 minutos** y súbelo junto con `AcadPulse_ML_Entregable.zip`, `docs/Documentacion_Tecnica_AcadPulse_ML.pdf` y la URL `https://github.com/2410JCCV/acadpulse-ml-proyecto-final`!
