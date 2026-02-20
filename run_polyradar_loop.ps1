$ErrorActionPreference = 'Continue'
$log = 'C:\Users\sinmb\.openclaw\workspace\runtime\polyradar\loop.log'

while ($true) {
  $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
  Add-Content -Path $log -Value "[$ts] cycle_start"
  try {
    $out = python 'C:\Users\sinmb\.openclaw\workspace\scripts\polymarket\polyradar_mvp.py' 2>&1
    Add-Content -Path $log -Value "[$ts] $out"
  } catch {
    Add-Content -Path $log -Value "[$ts] error: $($_.Exception.Message)"
  }
  Start-Sleep -Seconds 300
}
