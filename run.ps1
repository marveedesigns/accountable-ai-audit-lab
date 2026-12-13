$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path .venv/Scripts/python.exe)) { throw 'Create .venv and install requirements.txt first; see README.md.' }
    & .venv/Scripts/python.exe -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
    & .venv/Scripts/python.exe -m auditlab.experiment
    if ($LASTEXITCODE -ne 0) { throw 'Experiment failed' }
} finally { Pop-Location }
