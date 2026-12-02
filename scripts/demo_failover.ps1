<#
.SYNOPSIS
    Demuestra la tolerancia a fallos y recuperación automática al matar una réplica de 'api'.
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
Write-Host "Contenedores API activos: $($apiIds.Count)"
Write-Host "Simulando fallo crítico en réplica: $victimShort (docker kill)..." -ForegroundColor Yellow
docker kill $victimId | Out-Null

Write-Host "`n=== 2. Verificando continuidad del servicio inmediatamente tras el fallo ===" -ForegroundColor Cyan
for ($i = 1; $i -le 6; $i++) {
    $resp = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get -TimeoutSec 5
    Write-Host ("  Petición #{0:D2} durante fallo -> HTTP 200 OK | atendida por réplica sana: {1}" -f $i, $resp.instance_id) -ForegroundColor Green
    Start-Sleep -Milliseconds 400
}

Write-Host "`n=== 3. Esperando recuperación automática (restart: unless-stopped) ===" -ForegroundColor Cyan
Start-Sleep -Seconds 6
docker compose ps api

Write-Host "`n=== 4. Confirmando balanceo nuevamente entre 2 réplicas ===" -ForegroundColor Cyan
$seen = @{}
for ($i = 1; $i -le 8; $i++) {
    $resp = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get -TimeoutSec 5
    $seen[$resp.instance_id] = $true
    Write-Host ("  Petición #{0:D2} post-recuperación -> réplica={1}" -f $i, $resp.instance_id)
}
Write-Host ("Réplicas activas tras recuperación: {0}" -f $seen.Keys.Count) -ForegroundColor Green
