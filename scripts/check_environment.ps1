$ErrorActionPreference = 'Continue'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$dest = 'documentation/environment_check.txt'
& {
  "Recorded: $(Get-Date -Format o)"
  "OS: $([System.Runtime.InteropServices.RuntimeInformation]::OSDescription)"
  "Logical processors: $([Environment]::ProcessorCount)"
  try { Get-CimInstance Win32_Processor -ErrorAction Stop | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | Format-List | Out-String } catch { "CPU details unavailable: $_" }
  try { Get-CimInstance Win32_ComputerSystem -ErrorAction Stop | Select-Object Model,TotalPhysicalMemory | Format-List | Out-String } catch { "RAM details unavailable: $_" }
  foreach ($port in 8080,8128) { try { $l = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback,$port); $l.Start(); $l.Stop(); "Port ${port}: bind available" } catch { "Port ${port}: bind failed: $_" } }
  foreach ($cmd in @(@('docker','version'),@('docker','compose','version'),@('docker','info'),@('docker','stats','--no-stream'),@('k6','version'),@('python','--version'),@('wsl','--status'))) {
    "> $($cmd -join ' ')"
    try { & $cmd[0] $cmd[1..($cmd.Length-1)] 2>&1 | Out-String; "exit: $LASTEXITCODE" } catch { "Unavailable: $_" }
  }
} | Out-File $dest -Encoding utf8
Write-Host "Saved $dest"

