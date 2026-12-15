param([Parameter(Mandatory)][string]$Output,[int]$Interval=5)
$ErrorActionPreference='Stop'
while ($true) {
  $stamp=(Get-Date).ToUniversalTime().ToString('o')
  $ids = @(& docker compose ps -q)
  if ($LASTEXITCODE -ne 0 -or $ids.Count -eq 0) { throw 'No project containers available for monitoring' }
  $rows = & docker stats --no-stream --format '{{json .}}' $ids 2>$null
  if ($LASTEXITCODE -ne 0) { throw 'docker stats failed' }
  foreach ($row in $rows) { Add-Content -LiteralPath $Output -Value ("$stamp`t$row") -Encoding utf8 }
  Start-Sleep -Seconds $Interval
}
