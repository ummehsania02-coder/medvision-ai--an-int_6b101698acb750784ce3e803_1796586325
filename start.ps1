$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPython = Join-Path $projectRoot "backend\.venv\Scripts\python.exe"
if (-not (Test-Path $backendPython)) { throw "Backend environment not found. Run .\setup.ps1 first." }
$npm = Get-Command npm -ErrorAction SilentlyContinue
$pnpm = Get-Command pnpm -ErrorAction SilentlyContinue
if (-not $npm -and -not $pnpm) { throw "npm or pnpm was not found. Install Node.js 24 LTS and rerun .\setup.ps1." }

$backend = Start-Process -FilePath $backendPython -ArgumentList @("-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000") -WorkingDirectory (Join-Path $projectRoot "backend") -PassThru -WindowStyle Hidden
try {
    Push-Location (Join-Path $projectRoot "frontend")
    try {
        if ($npm) { & npm run dev }
        else { & pnpm run dev }
    }
    finally { Pop-Location }
}
finally {
    if (-not $backend.HasExited) { Stop-Process -Id $backend.Id -Force }
}
