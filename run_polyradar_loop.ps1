$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$logDir = Join-Path $scriptDir "runtime\polyradar"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
$log = Join-Path $logDir "loop.log"

while ($true) {
  $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
  Add-Content -Path $log -Value "[$ts] cycle_start"
  try {
    $out = python (Join-Path $scriptDir "polyradar_mvp.py") 2>&1
    Add-Content -Path $log -Value "[$ts] $out"
  } catch {
    Add-Content -Path $log -Value "[$ts] error: $($_.Exception.Message)"
  }
  Start-Sleep -Seconds 300
}
