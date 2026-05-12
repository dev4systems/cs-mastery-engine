$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$RuntimeDir = Join-Path $ProjectRoot ".codex-runtime"
$ZipPath = Join-Path $RuntimeDir "ollama-windows-amd64.zip"
$OllamaDir = Join-Path $RuntimeDir "ollama"
$ModelDir = Join-Path $RuntimeDir "ollama-models"
$Model = if ($env:OLLAMA_MODEL) { $env:OLLAMA_MODEL } else { "qwen2.5:3b" }

New-Item -ItemType Directory -Force $RuntimeDir | Out-Null
New-Item -ItemType Directory -Force $ModelDir | Out-Null

$Release = Invoke-RestMethod -Uri "https://api.github.com/repos/ollama/ollama/releases/latest"
$Asset = $Release.assets | Where-Object { $_.name -eq "ollama-windows-amd64.zip" } | Select-Object -First 1

if (-not $Asset) {
    throw "Could not find ollama-windows-amd64.zip in the latest Ollama release."
}

Write-Host "Downloading Ollama $($Release.tag_name). This file is large: $([math]::Round($Asset.size / 1GB, 2)) GB."
Write-Host "Destination: $ZipPath"

curl.exe -L -C - -o $ZipPath $Asset.browser_download_url

if (Test-Path $OllamaDir) {
    Remove-Item -Recurse -Force $OllamaDir
}

New-Item -ItemType Directory -Force $OllamaDir | Out-Null
Expand-Archive -Path $ZipPath -DestinationPath $OllamaDir -Force

$OllamaExe = Get-ChildItem -Path $OllamaDir -Recurse -Filter "ollama.exe" | Select-Object -First 1
if (-not $OllamaExe) {
    throw "Downloaded archive did not contain ollama.exe."
}

Write-Host "Ollama installed at $($OllamaExe.FullName)"
Write-Host "Starting Ollama server..."
$env:OLLAMA_MODELS = $ModelDir
$env:OLLAMA_LLM_LIBRARY = "cpu"
Start-Process -FilePath $OllamaExe.FullName -ArgumentList "serve" -WindowStyle Hidden
Start-Sleep -Seconds 5

Write-Host "Pulling model: $Model"
& $OllamaExe.FullName pull $Model

Write-Host "Ollama setup complete."
