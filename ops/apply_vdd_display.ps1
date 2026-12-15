# Run at console logon: wait for the VDD to be ready, make it PRIMARY 1920x1080, then set 125% DPI.
$py  = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
$logDir = Join-Path $PSScriptRoot "logs"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }
$log = Join-Path $logDir "apply_vdd_display.log"
function Write-Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File -FilePath $log -Append -Encoding utf8 }

$session = (Get-Process -Id $PID).SessionId
Write-Log "start (session $session)"
$vdd = $null
for ($i = 0; $i -lt 30; $i++) {
    $vdd = Get-PnpDevice -Class Display -ErrorAction SilentlyContinue | Where-Object { $_.FriendlyName -like '*Virtual*' -and $_.Status -eq 'OK' }
    if ($vdd) { break }
    Start-Sleep 2
}
if (-not $vdd) { Write-Log "VDD not OK after 60s - continuing anyway" } else { Write-Log "VDD ready" }
Start-Sleep 3
& $py (Join-Path $PSScriptRoot "set_vdd_primary.py") *>&1 | ForEach-Object { Write-Log "primary: $_" }
Start-Sleep 2
& $py (Join-Path $PSScriptRoot "set_vdd_dpi.py") *>&1 | ForEach-Object { Write-Log "dpi: $_" }
Write-Log "done"
