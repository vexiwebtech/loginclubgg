# Single-instance guard: before the launcher starts a new worker, stop any worker chain that is
# still running (e.g. an orphaned watchdog whose parent cmd already exited, which 'schtasks /End'
# can't reach). Matches the watchdog script and the worker script, plus their descendants, so the
# live view server, keep-parked helper and ClubGG are never touched. Runs elevated via the worker task.
$ErrorActionPreference = 'SilentlyContinue'
$all = Get-CimInstance Win32_Process
$roots = $all | Where-Object { $_.CommandLine -like '*watch_worker.ps1*' -or $_.CommandLine -like '*run_session_worker.py*' }
$kill = New-Object System.Collections.Generic.HashSet[int]
$queue = New-Object System.Collections.Generic.Queue[int]
foreach ($r in $roots) { if ($kill.Add([int]$r.ProcessId)) { $queue.Enqueue([int]$r.ProcessId) } }
while ($queue.Count -gt 0) {
    $parent = $queue.Dequeue()
    foreach ($c in ($all | Where-Object { $_.ParentProcessId -eq $parent })) {
        if ($c.Name -in @('ClubGG.exe', 'launcher.exe')) { continue }   # never kill the game itself
        if ($kill.Add([int]$c.ProcessId)) { $queue.Enqueue([int]$c.ProcessId) }
    }
}
$kill.Remove([int]$PID) | Out-Null
foreach ($id in $kill) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }
