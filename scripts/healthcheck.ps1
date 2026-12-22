Write-Host '--- Docker Compose containers ---' -ForegroundColor Cyan
docker compose ps
Write-Host '--- FastAPI health ---' -ForegroundColor Cyan
try { Invoke-RestMethod -Uri http://localhost:8000/api/health | ConvertTo-Json -Depth 4 }
catch { Write-Error "API is unavailable: $($_.Exception.Message)" }
Write-Host 'Web: http://localhost:5173' -ForegroundColor Green
Write-Host 'Swagger: http://localhost:8000/docs' -ForegroundColor Green
Write-Host 'DBeaver: localhost:5433' -ForegroundColor Green
