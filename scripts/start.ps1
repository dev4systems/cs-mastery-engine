$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Port = if ($env:APP_PORT) { $env:APP_PORT } else { "8000" }
$HostName = if ($env:APP_HOST) { $env:APP_HOST } else { "127.0.0.1" }
$ModelDir = Join-Path $ProjectRoot ".codex-runtime\ollama-models"
$PortableOllama = Get-ChildItem -Path (Join-Path $ProjectRoot ".codex-runtime") -Recurse -Filter "ollama.exe" -ErrorAction SilentlyContinue | Select-Object -First 1

if (-not (Test-Path $Python)) {
    Write-Host "Virtual environment not found. Creating .venv..."
    python -m venv (Join-Path $ProjectRoot ".venv")
}

if ($PortableOllama) {
    $env:Path = "$($PortableOllama.DirectoryName);$env:Path"
    $env:OLLAMA_MODELS = $ModelDir
    $env:OLLAMA_LLM_LIBRARY = "cpu"
    New-Item -ItemType Directory -Force $ModelDir | Out-Null
    try {
        Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 | Out-Null
    } catch {
        Write-Host "Starting local Ollama server..."
        Start-Process -FilePath $PortableOllama.FullName -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 5
    }
}

Write-Host "Installing dependencies..."
& $Python -m pip install -r (Join-Path $ProjectRoot "requirements.txt")

Write-Host "Starting Deep CS Learning Agent at http://$HostName`:$Port"
& $Python -m uvicorn app.main:app --host $HostName --port $Port --reload
