<#
.SYNOPSIS
Start the project service: outer model -> native Hermes Wiki analysis -> result.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$OuterModel,
    [string]$HermesDataDir = "D:\HermesData",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$projectDir = Split-Path -Parent $PSScriptRoot
$pythonExecutable = Join-Path $projectDir ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $pythonExecutable -PathType Leaf)) {
    throw "Project Python not found: $pythonExecutable"
}
$env:PYTHONIOENCODING = "utf-8"
Push-Location -LiteralPath $projectDir
try {
    & $pythonExecutable -X utf8 -m furnace_agent.launcher --hermes-home $HermesDataDir --outer-model $OuterModel --port $Port
    $serviceExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($serviceExitCode -ne 0) { throw "Project service exited with code $serviceExitCode" }
