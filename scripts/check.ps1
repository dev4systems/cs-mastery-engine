$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

& $Python -m compileall (Join-Path $ProjectRoot "app")
& $Python -c "from app.db import init_db; from app.services.roadmap import seed_roadmap, get_subjects, get_topics; init_db(); seed_roadmap(); print(f'subjects={len(get_subjects())} topics={len(get_topics())}')"
