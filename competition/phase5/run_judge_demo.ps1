[CmdletBinding()]
param(
    [ValidateRange(1,65535)][int]$Port = 8501,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path

function Find-VeriLessonPython {
    if ($env:VERILESSON_PYTHON) {
        if (Test-Path -LiteralPath $env:VERILESSON_PYTHON -PathType Leaf) {
            return (Resolve-Path -LiteralPath $env:VERILESSON_PYTHON).Path
        }
        throw "VERILESSON_PYTHON must point to the environment's python.exe."
    }
    if ($env:CONDA_PREFIX -and (Split-Path $env:CONDA_PREFIX -Leaf) -eq "verilesson") {
        $active = Join-Path $env:CONDA_PREFIX "python.exe"
        if (Test-Path -LiteralPath $active -PathType Leaf) { return $active }
    }
    $prefixes = @()
    $conda = $env:CONDA_EXE
    if (-not $conda) {
        $conda = (Get-Command conda.exe -ErrorAction SilentlyContinue).Source
    }
    if ($conda -and (Test-Path -LiteralPath $conda)) {
        try {
            $info = & $conda env list --json | ConvertFrom-Json
            $prefixes += @($info.envs | Where-Object { $_ -and (Split-Path $_ -Leaf) -eq "verilesson" })
        } catch { Write-Verbose "Conda discovery unavailable." }
    }
    foreach ($base in "miniconda3","anaconda3","miniforge3",".conda") {
        $prefixes += Join-Path $env:USERPROFILE "$base\envs\verilesson"
    }
    foreach ($prefix in $prefixes) {
        $candidate = Join-Path $prefix "python.exe"
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
    }
    throw "Activate the verilesson Conda environment or set VERILESSON_PYTHON. See README.md for installation."
}

function Test-JudgePort([int]$Number) {
    $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $Number)
    try {
        $listener.ExclusiveAddressUse = $true
        $listener.Start()
        return $true
    } catch { return $false } finally { $listener.Stop() }
}

if (-not (Test-JudgePort $Port)) {
    if ($PSBoundParameters.ContainsKey("Port")) { throw "Port $Port is unavailable. Choose another with -Port." }
    $Port = 8502..8520 | Where-Object { Test-JudgePort $_ } | Select-Object -First 1
    if (-not $Port) { throw "No free port in 8501-8520. Choose another with -Port." }
}
$url = "http://127.0.0.1:$Port/?judge=1"
$python = Find-VeriLessonPython

Write-Host "VeriLesson Judge Demo"
Write-Host "Environment: $python"
Write-Host "Mode: MOCK, offline and zero API calls"
Write-Host "URL: $url"

$arguments = @(
    "-m", "streamlit", "run", "app.py",
    "--server.headless", "true", "--server.address", "127.0.0.1", "--server.port", "$Port",
    "--browser.gatherUsageStats", "false"
)
$previousMode = $env:VERILESSON_JUDGE_ONLY
$previousSite = $env:PYTHONNOUSERSITE
try {
    $env:VERILESSON_JUDGE_ONLY = "1"
    $env:PYTHONNOUSERSITE = "1"
    $process = Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $repo -PassThru -NoNewWindow
} finally {
    $env:VERILESSON_JUDGE_ONLY = $previousMode
    $env:PYTHONNOUSERSITE = $previousSite
}

$healthUrl = "http://127.0.0.1:$Port/_stcore/health"
$ready = $false
for ($attempt = 1; $attempt -le 30; $attempt++) {
    Start-Sleep -Seconds 1
    if ($process.HasExited) {
        throw "Streamlit exited before the Judge Demo became ready. Exit code: $($process.ExitCode)"
    }
    try {
        $response = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200 -and $response.Content.Trim() -eq "ok" -and -not $process.HasExited) {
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

Write-Host "Judge Demo is ready. Challenge the AI or try Mathematics or Physics."
Write-Host "Approve every content item and slide to unlock the DEMO COPY READY PowerPoint."
Write-Host "Streamlit process ID: $($process.Id)"
Write-Host "To stop it later, run: Stop-Process -Id $($process.Id)"
