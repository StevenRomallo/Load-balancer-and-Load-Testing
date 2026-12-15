$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
& "$PSScriptRoot/check_environment.ps1"
Write-Warning 'Draft: review both reference PDFs and supply Lab ID before final experiments.'
& "$PSScriptRoot/run_demo.ps1"
& "$PSScriptRoot/run_benchmark.ps1"
& "$PSScriptRoot/run_benchmark.ps1" -Challenge
& python "$PSScriptRoot/summarize_resources.py" --require-complete
if ($LASTEXITCODE -ne 0) { throw 'Resource summary failed' }
& python "$PSScriptRoot/analyze_results.py"
if ($LASTEXITCODE -ne 0) { throw 'Analysis failed' }
Write-Host 'Review evidence and report; run docker compose down after collecting evidence.'
