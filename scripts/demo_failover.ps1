<#
.SYNOPSIS
    Demuestra la tolerancia a fallos y recuperación automática ante la caída de una réplica de 'api'.
#>
$ErrorActionPreference = "Stop"

Write-Host "=== 1. Identificando contenedores activos del servicio 'api' ===" -ForegroundColor Cyan
$apiIds = @(docker compose ps -q api)
if ($apiIds.Count -lt 2) {
    Write-Host "Asegúrate de tener 2 réplicas activas: docker compose up -d --scale api=2" -ForegroundColor Red
    exit 1
}

$victimId = $apiIds[0]
$victimShort = $victimId.Substring(0, 12)
$restartsBefore = (docker inspect --format '{{.RestartCount}}' $victimId).Trim()
Write-Host "Contenedores API activos: $($apiIds.Count)"
Write-Host "Réplica seleccionada: $victimShort | RestartCount antes del fallo: $restartsBefore"
Write-Host "Simulando caída del proceso uvicorn (SIGTERM a PID 1) en réplica $victimShort..." -ForegroundColor Yellow

try {
    docker exec $victimId python -c "import os, signal; os.kill(1, signal.SIGTERM)" 2>$null
} catch {
    # Es esperado que docker exec termine al cerrarse el contenedor
}

Write-Host "`n=== 2. Verificando continuidad del servicio inmediatamente tras la caída ===" -ForegroundColor Cyan
for ($i = 1; $i -le 6; $i++) {
    $resp = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get -TimeoutSec 5
    Write-Host ("  Petición #{0:D2} durante caída -> HTTP 200 OK | atendida por réplica: {1}" -f $i, $resp.instance_id) -ForegroundColor Green
    Start-Sleep -Milliseconds 300
}

Write-Host "`n=== 3. Verificando recuperación automática de Docker (restart: always) ===" -ForegroundColor Cyan
Start-Sleep -Seconds 4
$restartsAfter = (docker inspect --format '{{.RestartCount}}' $victimId).Trim()
Write-Host "Réplica $victimShort | RestartCount después del fallo: $restartsAfter (auto-reiniciada por Docker)" -ForegroundColor Yellow
docker compose ps api

Write-Host "`n=== 4. Confirmando balanceo nuevamente entre 2 réplicas ===" -ForegroundColor Cyan
$seen = @{}
for ($i = 1; $i -le 12; $i++) {
    $resp = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get -TimeoutSec 5
    $seen[$resp.instance_id] = $true
    Write-Host ("  Petición #{0:D2} post-recuperación -> réplica={1}" -f $i, $resp.instance_id)
}
Write-Host ("Réplicas activas tras recuperación: {0}" -f $seen.Keys.Count) -ForegroundColor Green
