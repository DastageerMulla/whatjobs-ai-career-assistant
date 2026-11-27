$ErrorActionPreference = "Stop"
$projectPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonPath = Join-Path $projectPath ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $pythonPath -PathType Leaf)) {
    throw "Project interpreter not found: $pythonPath"
}

$listeners = @(
    Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue |
        Where-Object { $_.LocalPort -in @(5000, 5001) }
)
foreach ($listener in $listeners) {
    $processIdToStop = $listener.OwningProcess
    Write-Host "Stopping stale process $processIdToStop on port $($listener.LocalPort)..."
    Stop-Process -Id $processIdToStop -Force
}

Set-Location -LiteralPath $projectPath
Write-Host "Starting WhatJobs Feature Lab from $projectPath"
& $pythonPath "wsgi.py"
