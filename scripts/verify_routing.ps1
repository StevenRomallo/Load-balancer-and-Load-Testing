param([int]$Expected=2,[int]$Port=8128,[int]$Requests=36)
$ErrorActionPreference='Stop'
$ids=@{}
for ($i=0; $i -lt $Requests; $i++) {
  $r=Invoke-RestMethod -Uri "http://127.0.0.1:$Port/" -TimeoutSec 5
  if (-not $r.served_by_container_id) { throw 'Missing container ID' }
  $ids[$r.served_by_container_id]=1
}
if ($ids.Count -ne $Expected) { throw "Routing found $($ids.Count) unique replicas; expected $Expected" }
$ids.Keys | Sort-Object
