param([switch]$Challenge, [switch]$Validation, [ValidateSet("short","repeats","threshold","profile")][string]$ValidationMode="short")
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
if ($Validation) { $env:COMPOSE_PROJECT_NAME='cloud-lab-validation-128'; $env:HOST_PORT='18128'; $env:LAB_ID='VALIDATION_ONLY'; $env:WORK_ITERATIONS='162800' }
function Assert-Summary($path) {
  $x=Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
  if (!$x.metrics.http_reqs -or !$x.metrics.http_req_duration -or !$x.metrics.checks -or !$x.metrics.http_req_failed) { throw 'Missing required metrics' }
  $req=$x.metrics.http_reqs
  if ($req.values) { $req=$req.values }
  if ([double]$req.count -le 0) { throw 'No completed HTTP requests' }
}
$envFile=Get-Content .env | Where-Object { $_ -match '^LAB_ID=' } | Select-Object -First 1
$lab=($envFile -replace '^LAB_ID=','').Trim()
if ($Validation) { $lab=$env:LAB_ID }
if (!$lab -or $lab -match 'PENDING|PLACEHOLDER|<|>') { throw 'Set the assigned LAB_ID in .env before final runs.' }
$portable=Get-ChildItem (Join-Path $root 'tools/k6') -Filter k6.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($portable) { $env:PATH="$($portable.DirectoryName);$env:PATH" }
if (-not (Get-Command k6 -ErrorAction SilentlyContinue)) { throw 'k6 is unavailable.' }
& docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker Engine unavailable.' }
$scenarios=if ($Challenge) { @(@('steady',6,'tests/steady_test.js'),@('spike',6,'tests/spike_test.js')) } else { @(@('A',1,'tests/stress_test.js'),@('B',2,'tests/stress_test.js'),@('C',6,'tests/stress_test.js')) }
$folder=if ($Validation -and $ValidationMode -ne 'short') {"validation/$ValidationMode"} elseif ($Validation) {'validation/benchmark'} elseif ($Challenge) {'challenge'} else {'benchmark'}
$port=if ($Validation) {18128} else {8128}
$repeat=if ($Validation -and $ValidationMode -ne 'repeats') {1} else {3}
if ($Validation) {
  $test=if ($ValidationMode -eq 'threshold') {'tests/validation_threshold.js'} elseif ($ValidationMode -eq 'profile') {'tests/stress_test.js'} else {'tests/validation_test.js'}
  if ($ValidationMode -eq 'short') { $scenarios=@(@('A',1,$test),@('B',2,$test),@('C',6,$test)) } else { $scenarios=@(,@('A',1,$test)) }
  New-Item -ItemType Directory -Force "results/$folder", 'results/validation/logs', 'results/validation/resources' | Out-Null
}
$logdir=if ($Validation -and $ValidationMode -ne 'short') {"results/validation/$ValidationMode/logs"} elseif ($Validation) {'results/validation/logs'} else {'results/logs'}
$resdir=if ($Validation -and $ValidationMode -ne 'short') {"results/validation/$ValidationMode/resources"} elseif ($Validation) {'results/validation/resources'} else {'results/resource_monitoring'}
New-Item -ItemType Directory -Force $logdir,$resdir | Out-Null
& docker compose build backend
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
foreach ($s in $scenarios) {
  & docker compose up -d --scale "backend=$($s[1])"
  if ($LASTEXITCODE -ne 0) { throw 'Scaling failed' }
  & docker compose restart loadbalancer
  if ($LASTEXITCODE -ne 0) { throw 'NGINX restart failed' }
  for ($i=1; $i -le $repeat; $i++) {
    $name=if ($Challenge) { "$($s[0])_$i" } else { "$($s[0])$i" }
    $out="results/$folder/$name.json"
    if (Test-Path $out) {
      try { Assert-Summary $out }
      catch { throw "Existing result $out is invalid; preserve and inspect before resuming: $_" }
      Write-Warning "$out exists and has required metrics; skipped; verify provenance before reuse"; continue
    }
    $containers=@(& docker compose ps -q backend)
    if ($containers.Count -ne $s[1]) { throw 'Replica count differs from expected' }
    $health=Invoke-RestMethod "http://127.0.0.1:$port/health" -TimeoutSec 5
    if ($health.status -ne 'healthy') { throw 'Health check failed' }
    & "$PSScriptRoot/verify_routing.ps1" -Expected $s[1] -Port $port | Tee-Object "$logdir/${name}_routing.txt"
    for ($w=0;$w -lt 5;$w++) { $v=Invoke-RestMethod "http://127.0.0.1:$port/work" -TimeoutSec 30; if ($v.lab_id -ne $lab -or $v.iterations -ne 162800) { throw 'Work response mismatch' } }
    if (!$Validation) { Start-Sleep -Seconds 10 }
    $monitor=Start-Process powershell -WindowStyle Hidden -PassThru -ArgumentList @('-NoProfile','-File',"`"$PSScriptRoot/monitor_resources.ps1`"",'-Output',"`"$root/$resdir/$name.tsv`"")
    try {
      & k6 run -e "LAB_PORT=$port" -e "LAB_ID=$lab" -e PEAK_VUS=58 -e WORK_ITERATIONS=162800 "--summary-export=$out" $s[2] 2>&1 | Tee-Object "$logdir/$name.txt"
      $code=$LASTEXITCODE
    } finally { if (!$monitor.HasExited) { Stop-Process -Id $monitor.Id } }
    if (!(Test-Path $out)) { throw "k6 failed ($code), no summary: $name" }
    try { Assert-Summary $out } catch { throw "Invalid summary for $name; preserved for inspection: $_" }
    if ($code -ne 0 -and $code -ne 99) { throw "k6 failed with exit code $code; summary preserved" }
    [ordered]@{last_completed=$name; timestamp=(Get-Date -Format o); k6_exit=$code; note='Review reference PDFs and record provenance before final submission'} | ConvertTo-Json | Set-Content $(if ($Validation -and $ValidationMode -ne 'short') {"results/validation/$ValidationMode/checkpoint.json"} elseif ($Validation) {'results/validation/checkpoint.json'} else {'documentation/benchmark_checkpoint.json'})
  }
}
