<#
.SYNOPSIS
Start a new Hermes chat with the existing furnace Wiki and llm-wiki skill.
#>
[CmdletBinding()]
param(
    [string]$HermesDataDir = "D:\HermesData"
)

$ErrorActionPreference = "Stop"

$projectDir = Split-Path -Parent $PSScriptRoot
$wikiDir = Join-Path $projectDir "knowledge\wiki"
$hermesExecutable = Join-Path $HermesDataDir "bin\hermes.exe"

foreach ($requiredFile in @(
    $hermesExecutable,
    (Join-Path $wikiDir ".hermes.md"),
    (Join-Path $wikiDir "SCHEMA.md"),
    (Join-Path $wikiDir "index.md")
)) {
    if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
        throw "Required file not found: $requiredFile"
    }
}

$env:HERMES_HOME = $HermesDataDir
$env:WIKI_PATH = $wikiDir

Write-Host "Wiki: $wikiDir"
Write-Host "Skill: llm-wiki | Mode: query (instructions in .hermes.md)"
Write-Host "Ask your question directly after Hermes starts."

Push-Location -LiteralPath $wikiDir
try {
    & $hermesExecutable chat --in $wikiDir --skills "llm-wiki" --toolsets "file,skills"
    $hermesExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}

if ($hermesExitCode -ne 0) {
    throw "Hermes exited with code $hermesExitCode. Review the message above."
}
