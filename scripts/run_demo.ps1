param([ValidateRange(1024,65535)][int]$Port=8080, [switch]$Validation)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
$portable=Get-ChildItem (Join-Path $root 'tools/k6') -Filter k6.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($portable) { $env:PATH="$($portable.DirectoryName);$env:PATH" }
if (-not (Get-Command k6 -ErrorAction SilentlyContinue)) { throw 'k6 unavailable' }
& docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker Engine unavailable' }
$env:COMPOSE_PROJECT_NAME=if ($Validation) {'cloud-lab-demo-validation-128'} else {'cloud-lab-demo-128'}
$env:HOST_PORT="$Port"
$env:WORK_ITERATIONS='150000'
$env:LAB_ID='DEMO_PLACEHOLDER'
$folder=if ($Validation) {'results/validation/demo'} elseif ($Port -ne 8080) {'results/demo_alternative'} else {'results/demo'}
$logdir=if ($Validation) {'results/validation/logs'} elseif ($Port -ne 8080) {'results/demo_alternative/logs'} else {'results/logs'}
New-Item -ItemType Directory -Force $logdir | Out-Null
New-Item -ItemType Directory -Force $folder | Out-Null
$repeat=if ($Validation) {1} else {3}
$testScript=if ($Validation) {'tests/validation_test.js'} else {'tests/stress_test.js'}
try {
  & docker compose build backend
  if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
  foreach ($scenario in @(@('A',1),@('B',4))) {
    & docker compose up -d --scale "backend=$($scenario[1])"
    if ($LASTEXITCODE -ne 0) { throw 'Scale failed' }
    & docker compose restart loadbalancer
    if ($LASTEXITCODE -ne 0) { throw 'Restart failed' }
    for ($i=1; $i -le $repeat; $i++) {
      $name="demo_$($scenario[0])$i"; $path="$folder/$name.json"
      if (Test-Path $path) { Write-Warning "$path exists; inspect before rerunning"; continue }
      & "$PSScriptRoot/verify_routing.ps1" -Expected $scenario[1] -Port $Port | Tee-Object "$logdir/${name}_routing.txt"
      for ($w=0;$w -lt 5;$w++) { $v=Invoke-RestMethod "http://127.0.0.1:$Port/work" -TimeoutSec 30; if ($v.lab_id -ne $env:LAB_ID -or $v.iterations -ne 150000) { throw 'Demo response mismatch' } }
      if (!$Validation) { Start-Sleep -Seconds 10 }
      & k6 run -e "LAB_PORT=$Port" -e LAB_ID=DEMO_PLACEHOLDER -e PEAK_VUS=50 -e WORK_ITERATIONS=150000 "--summary-export=$path" $testScript 2>&1 | Tee-Object "$logdir/$name.txt"
      $code=$LASTEXITCODE
      if (!(Test-Path $path)) { throw "Missing summary: $name ($code)" }
      $summary=Get-Content $path -Raw | ConvertFrom-Json
      if (!$summary.metrics.http_reqs -or !$summary.metrics.http_req_duration -or ($code -ne 0 -and $code -ne 99)) { throw "Inspect failed demo $name (code $code)" }
    }
  }
} finally {
  & docker compose down
  Remove-Item Env:COMPOSE_PROJECT_NAME,Env:HOST_PORT,Env:WORK_ITERATIONS,Env:LAB_ID -ErrorAction SilentlyContinue
}
