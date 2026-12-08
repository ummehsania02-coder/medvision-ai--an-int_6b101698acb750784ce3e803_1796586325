param(
    [switch]$DownloadModelWeights
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-Python {
    $candidates = @()
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) {
        foreach ($version in @("3.12", "3.11")) {
            try {
                $result = & py -$version --version 2>$null
                if ($LASTEXITCODE -eq 0) { return ,@("py", "-$version") }
            } catch { }
        }
    }
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        $versionText = & python --version 2>&1
        if ($versionText -match "Python 3\.(1[1-9]|[2-9]\d)") { return ,@("python") }
    }
    throw "Python 3.11 or newer is required. Install it from https://www.python.org/downloads/windows/ and rerun setup.ps1."
}

$pythonCommand = Find-Python
if ($pythonCommand.Count -eq 1) { $pythonExecutable = $pythonCommand[0]; $pythonArgs = @() }
else { $pythonExecutable = $pythonCommand[0]; $pythonArgs = @($pythonCommand[1]) }

$node = Get-Command node -ErrorAction SilentlyContinue
$npm = Get-Command npm -ErrorAction SilentlyContinue
if (-not $node -or (-not $npm -and -not (Get-Command pnpm -ErrorAction SilentlyContinue))) {
    throw "Node.js 24 LTS with npm is required. Install it from https://nodejs.org/en/download and rerun setup.ps1."
}
$nodeVersion = (& node --version).Trim()
if ($nodeVersion -notmatch '^v(\d+)\.' -or [int]$Matches[1] -lt 24) {
    throw "Node.js 24 or newer is required; found $nodeVersion."
}
$env:NODE_USE_SYSTEM_CA = "1"

$venvPython = Join-Path $projectRoot "backend\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    New-Item -ItemType Directory -Force -Path (Split-Path $venvPython) | Out-Null
    & $pythonExecutable @pythonArgs -m venv (Join-Path $projectRoot "backend\.venv")
}
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
& $venvPython -m pip install -r (Join-Path $projectRoot "backend\requirements.txt")

Push-Location (Join-Path $projectRoot "frontend")
try {
    if (Get-Command pnpm -ErrorAction SilentlyContinue) { & pnpm install --store-dir .pnpm-store --frozen-lockfile }
    else { & npm install }
} finally { Pop-Location }

if ($DownloadModelWeights) {
    Push-Location (Join-Path $projectRoot "backend")
    try { & $venvPython scripts\download_model_weights.py } finally { Pop-Location }
}

Write-Host "Setup complete. Start both services with .\start.ps1"
