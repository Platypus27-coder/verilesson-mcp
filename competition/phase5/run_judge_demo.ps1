[CmdletBinding()]
param(
    [int]$Port = 8501,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$url = "http://127.0.0.1:$Port/?judge=1"

function Find-VeriLessonPython {
    $candidates = @(
        (Join-Path $env:USERPROFILE "miniconda3\envs\verilesson\python.exe"),
        (Join-Path $env:USERPROFILE "anaconda3\envs\verilesson\python.exe")
    ) | Where-Object { Test-Path $_ }
    if (-not $candidates) {
        throw "The verilesson Conda environment was not found. Create it from requirements.lock first."
    }
    return ($candidates | Select-Object -First 1)
}

$python = Find-VeriLessonPython
$env:PYTHONNOUSERSITE = "1"
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = "false"

Write-Host "VeriLesson Judge Demo"
Write-Host "Environment: verilesson"
Write-Host "Mode: MOCK, offline and zero API calls"
Write-Host "URL: $url"

$arguments = @(
    "-m", "streamlit", "run", "app.py",
    "--server.headless", "true", "--server.port", "$Port",
    "--browser.gatherUsageStats", "false"
)
$process = Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $repo -PassThru -NoNewWindow

$healthUrl = "http://127.0.0.1:$Port/_stcore/health"
$ready = $false
for ($attempt = 1; $attempt -le 30; $attempt++) {
    Start-Sleep -Seconds 1
    if ($process.HasExited) {
        throw "Streamlit exited before the Judge Demo became ready. Exit code: $($process.ExitCode)"
    }
    try {
        $response = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            $ready = $true
            break
        }
    } catch {
        # Streamlit is still starting.
    }
}

if (-not $ready) {
    Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    throw "Streamlit did not become ready within 30 seconds."
}

if (-not $NoBrowser) {
    Start-Process $url | Out-Null
}

Write-Host "Judge Demo is ready. Choose Mathematics or Physics."
Write-Host "Approve every content item and slide to unlock the DEMO COPY READY PowerPoint."
Write-Host "Streamlit process ID: $($process.Id)"
Write-Host "To stop it later, run: Stop-Process -Id $($process.Id)"
