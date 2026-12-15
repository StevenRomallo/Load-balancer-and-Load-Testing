$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
$base='results/validation/challenge_load'
New-Item -ItemType Directory -Force $base | Out-Null
$exe=Get-ChildItem tools/k6 -Recurse -Filter k6.exe | Select-Object -First 1
if (!$exe) { throw 'k6 unavailable' }
$env:COMPOSE_PROJECT_NAME='cloud-lab-challenge-validation-128'
$env:HOST_PORT='18131'; $env:LAB_ID='VALIDATION_ONLY'; $env:WORK_ITERATIONS='162800'
try {
  & docker compose up -d --build --scale backend=6
  if ($LASTEXITCODE -ne 0) { throw 'Deployment failed' }
  & docker compose restart loadbalancer
  if ($LASTEXITCODE -ne 0) { throw 'Restart failed' }
  & "$PSScriptRoot/verify_routing.ps1" -Expected 6 -Port 18131 | Tee-Object "$base/routing.txt"
  foreach ($profile in 'steady','spike') {
    $output="$base/$profile.json"
    if (Test-Path $output) { throw "$output already exists; preserve for inspection" }
    $count=@(& docker compose ps -q backend).Count
    if ($count -ne 6) { throw 'Expected six replicas' }
    $health=Invoke-RestMethod 'http://127.0.0.1:18131/health' -TimeoutSec 5
    if ($health.status -ne 'healthy') { throw 'Unhealthy application' }
    for($i=0;$i -lt 5;$i++) {
      $v=Invoke-RestMethod 'http://127.0.0.1:18131/work' -TimeoutSec 30
      if ($v.lab_id -ne 'VALIDATION_ONLY' -or $v.iterations -ne 162800) { throw 'Work response mismatch' }
    }
    Start-Sleep -Seconds 10
    $monitor=Start-Process powershell -WindowStyle Hidden -PassThru -ArgumentList @('-NoProfile','-File',"`"$PSScriptRoot/monitor_resources.ps1`"",'-Output',"`"$root/$base/$profile.tsv`"")
    try {
      & $exe.FullName run -e LAB_PORT=18131 -e LAB_ID=VALIDATION_ONLY -e PEAK_VUS=58 -e WORK_ITERATIONS=162800 "--summary-export=$output" "tests/${profile}_test.js" 2>&1 | Tee-Object "$base/$profile.log"
      $code=$LASTEXITCODE
    } finally { if (!$monitor.HasExited) { Stop-Process -Id $monitor.Id } }
    if (!(Test-Path $output)) { throw "No summary; exit $code" }
    $summary=Get-Content $output -Raw | ConvertFrom-Json
    if (!$summary.metrics.http_reqs -or !$summary.metrics.checks -or [double]$summary.metrics.http_reqs.count -le 0) { throw 'Invalid summary' }
    if ($code -ne 0 -and $code -ne 99) { throw "k6 error $code" }
    [ordered]@{profile=$profile;k6_exit=$code;finished=(Get-Date -Format o);classification='validation only; not a final challenge run'} | ConvertTo-Json | Set-Content "$base/${profile}_status.json"
  }
} finally {
  & docker compose down
  Remove-Item Env:COMPOSE_PROJECT_NAME,Env:HOST_PORT,Env:LAB_ID,Env:WORK_ITERATIONS -ErrorAction SilentlyContinue
}
