Set-Location 'c:\0_Unidad D\andes\entrega_6\prototipo'

# 1) Found
$body='{"codigo_ciudad":"SCL","fecha_desde":"2026-02-24","fecha_hasta":"2026-02-24","capacidad":1}'
Write-Output "=== Request: Found ==="
try {
  $r=Invoke-RestMethod -Uri 'http://localhost:8000/api/catalog/search' -Method Post -ContentType 'application/json' -Body $body
  Write-Output 'RESPONSE:'
  $r | ConvertTo-Json -Depth 5
} catch {
  Write-Output 'ERROR:'
  Write-Output $_.Exception.Message
  if ($_.Exception.Response) { Write-Output $_.Exception.Response.StatusCode.Value__ }
}

# 2) Not Found
$body='{"codigo_ciudad":"NOEXISTE","fecha_desde":"2026-02-24","fecha_hasta":"2026-02-24","capacidad":1}'
Write-Output "=== Request: Not Found ==="
try {
  $r=Invoke-RestMethod -Uri 'http://localhost:8000/api/catalog/search' -Method Post -ContentType 'application/json' -Body $body
  Write-Output 'RESPONSE:'
  $r | ConvertTo-Json -Depth 5
} catch {
  Write-Output 'ERROR:'
  Write-Output $_.Exception.Message
  if ($_.Exception.Response) { Write-Output $_.Exception.Response.StatusCode.Value__ }
}

# 3) Malformed
$body='{"codigo_ciudad":"SCL","fecha_desde":"2026-02-24","fecha_hasta":"2026-02-24","unknown_field":"bad"}'
Write-Output "=== Request: Malformed ==="
try {
  $r=Invoke-RestMethod -Uri 'http://localhost:8000/api/catalog/search' -Method Post -ContentType 'application/json' -Body $body
  Write-Output 'RESPONSE:'
  $r | ConvertTo-Json -Depth 5
} catch {
  Write-Output 'ERROR:'
  Write-Output $_.Exception.Message
  if ($_.Exception.Response) { Write-Output $_.Exception.Response.StatusCode.Value__ }
}

# Finally, show recent container logs
Write-Output "=== Container logs (last 200 lines) ==="
docker-compose logs prototipo --no-color --tail=200
