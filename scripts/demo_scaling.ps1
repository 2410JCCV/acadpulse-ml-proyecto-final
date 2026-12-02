<#
.SYNOPSIS
    Demuestra el escalado horizontal (2 instancias del servicio API) detrás de Nginx.
#>
$ErrorActionPreference = "Stop"

Write-Host "=== 1. Estado actual de los contenedores (2 réplicas de api) ===" -ForegroundColor Cyan
docker compose ps

Write-Host "`n=== 2. Enviando 10 peticiones al balanceador Nginx (http://localhost:8080/health) ===" -ForegroundColor Cyan
$counts = @{}
for ($i = 1; $i -le 10; $i++) {
    $resp = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get
    $inst = $resp.instance_id
    if (-not $counts.ContainsKey($inst)) { $counts[$inst] = 0 }
    $counts[$inst]++
    Write-Host ("  Petición #{0:D2} -> status={1} | réplica={2}" -f $i, $resp.status, $inst)
}

Write-Host "`n=== 3. Resumen de distribución de carga ===" -ForegroundColor Green
foreach ($k in $counts.Keys) {
    Write-Host ("  Réplica {0}: {1} peticiones" -f $k, $counts[$k])
}
Write-Host ("Total de réplicas distintas detectadas: {0}" -f $counts.Keys.Count) -ForegroundColor Yellow
