$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$logDir = Join-Path $repoRoot 'handoff/checks/r24_read/codex_logs'
$pidPath = Join-Path $logDir 'runner.pid'
$oldId = [int](Get-Content -LiteralPath $pidPath)
$stdout = Join-Path $logDir 'runner.stdout.log'
$stderr = Join-Path $logDir 'runner.stderr.log'
$old = Get-CimInstance Win32_Process -Filter "ProcessId = $oldId"
if (-not $old -or $old.CommandLine -notlike '*run_codex_r24.py*--workers 1*') {
    throw 'The expected serial Round 24 runner is unavailable.'
}
Write-Output "Waiting for r018 final QA in runner $oldId"
while (-not (Select-String -LiteralPath $stdout -SimpleMatch 'r018 passed final QA' -Quiet)) {
    if (-not (Get-Process -Id $oldId -ErrorAction SilentlyContinue)) {
        throw 'Serial runner exited before r018 passed final QA.'
    }
    if (Select-String -LiteralPath $stdout -SimpleMatch 'r019 started' -Quiet) {
        throw 'r018 did not pass final QA and needs repair before the switch.'
    }
    Start-Sleep -Milliseconds 500
}
Stop-Process -Id $oldId
$inFlight = @(Get-CimInstance Win32_Process -Filter "ParentProcessId = $oldId AND Name = 'cmd.exe'")
foreach ($worker in $inFlight) {
    # The old runner may have started r019 between the QA message and shutdown.
    # Wait for that role to finish writing before the new runner opens the same files.
    Write-Output "Waiting for already-started role $($worker.ProcessId)"
    while (Get-Process -Id $worker.ProcessId -ErrorAction SilentlyContinue) {
        Start-Sleep -Seconds 1
    }
}
Move-Item -LiteralPath $stdout -Destination (Join-Path $logDir 'runner.serial.stdout.log')
Move-Item -LiteralPath $stderr -Destination (Join-Path $logDir 'runner.serial.stderr.log')
$runner = Start-Process -FilePath (Get-Command python).Source -ArgumentList @(
    '-X', 'utf8', 'handoff/round24_tools/run_codex_r24.py', '--start', '19', '--end', '355', '--workers', '3'
) -WorkingDirectory $repoRoot -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden -PassThru
$runner.Id | Set-Content -Encoding ascii -LiteralPath $pidPath
Write-Output "Started three-worker runner $($runner.Id)"
