<#
.SYNOPSIS
    Empaqueta el entregable final en formato ZIP verificando que contenga código fuente,
    dataset original, dataset limpio, modelo entrenado y documentación técnica PDF.
#>
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$ZipPath = Join-Path $Root "AcadPulse_ML_Entregable.zip"
$Staging = Join-Path $env:TEMP "acadpulse_zip_staging"

$RequiredFiles = @(
    "storage\raw\rendimiento_academico_raw.csv",
    "storage\processed\rendimiento_academico_limpio.csv",
    "storage\models\best_model.joblib",
    "storage\models\model_report.json",
    "docs\Documentacion_Tecnica_AcadPulse_ML.pdf",
    "docker-compose.yml",
    "Dockerfile.api",
    "Dockerfile.dashboard",
    "README.md"
)

foreach ($rel in $RequiredFiles) {
    $full = Join-Path $Root $rel
    if (-not (Test-Path $full)) {
        Write-Error "Falta un archivo obligatorio para el entregable: $rel"
        exit 1
    }
}

if (Test-Path $Staging) { Remove-Item -Recurse -Force $Staging }
if (Test-Path $ZipPath) { Remove-Item -Force $ZipPath }
New-Item -ItemType Directory -Path $Staging | Out-Null

$ItemsToCopy = @(
    ".gitignore",
    ".dockerignore",
    ".streamlit",
    "README.md",
    "docker-compose.yml",
    "Dockerfile.api",
    "Dockerfile.dashboard",
    "requirements.api.txt",
    "requirements.dashboard.txt",
    "nginx",
    "src",
    "scripts",
    "tests",
    "storage",
    "docs"
)

foreach ($item in $ItemsToCopy) {
    $src = Join-Path $Root $item
    if (Test-Path $src) {
        Copy-Item -Path $src -Destination (Join-Path $Staging $item) -Recurse -Force
    }
}

# Limpiar cachés Python antes de comprimir
Get-ChildItem -Path $Staging -Include "__pycache__",".pytest_cache","*.pyc" -Recurse -Force | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Compress-Archive -Path (Join-Path $Staging "*") -DestinationPath $ZipPath -CompressionLevel Optimal
Remove-Item -Recurse -Force $Staging

$sizeMB = [math]::Round((Get-Item $ZipPath).Length / 1MB, 2)
Write-Host "ZIP entregable creado exitosamente: $ZipPath ($sizeMB MB)" -ForegroundColor Green
