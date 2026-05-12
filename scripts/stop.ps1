$ErrorActionPreference = "SilentlyContinue"

Get-CimInstance Win32_Process -Filter "name = 'python.exe'" |
    Where-Object { $_.CommandLine -like "*uvicorn app.main:app*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

Get-Process ollama | Stop-Process -Force

Write-Host "Stopped Deep CS Learning Agent and local Ollama processes."
