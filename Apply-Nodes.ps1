$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
$stageRoot=Join-Path $novaRoot 'staging-v070'
if ((Resolve-Path -LiteralPath $novaRoot).Path -ne 'C:\NOVA') {throw 'Unexpected NOVA root'}
python C:\NOVA\nodes_release_check.py stage
if ($LASTEXITCODE -ne 0) {throw 'Staging validation failed; production untouched'}
Stop-ScheduledTask -TaskName 'NOVA-Staging'
Start-Sleep -Seconds 2
$stageProcesses=Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ (Join-Path $stageRoot 'NOVA-Server.exe')
foreach ($stageProcess in $stageProcesses) {Stop-Process -Id $stageProcess.Id;Wait-Process -Id $stageProcess.Id -ErrorAction SilentlyContinue}
Unregister-ScheduledTask -TaskName 'NOVA-Staging' -Confirm:$false
$stamp=Get-Date -Format yyyyMMdd-HHmmss
$backupRoot=Join-Path $novaRoot ('backups\release-v070-'+$stamp)
New-Item -ItemType Directory -Path $backupRoot | Out-Null
Copy-Item -LiteralPath (Join-Path $novaRoot 'NOVA-Server.exe') -Destination $backupRoot
Copy-Item -LiteralPath (Join-Path $novaRoot '_internal') -Destination $backupRoot -Recurse
Copy-Item -LiteralPath (Join-Path $novaRoot 'server-config.json') -Destination $backupRoot
# Stop only NOVA's backend; Caddy, IIS and other projects keep running.
Stop-ScheduledTask -TaskName 'NOVA-Server'
Start-Sleep -Seconds 2
$oldProcess=Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ (Join-Path $novaRoot 'NOVA-Server.exe')
foreach ($novaProcess in $oldProcess) {Stop-Process -Id $novaProcess.Id;Wait-Process -Id $novaProcess.Id -ErrorAction SilentlyContinue}
# A final consistent snapshot immediately before any schema change.
$env:NOVA_UPGRADE_BACKUP=$backupRoot
python C:\NOVA\nodes_release_snapshot.py
if ($LASTEXITCODE -ne 0) {Start-ScheduledTask -TaskName 'NOVA-Server';throw 'Snapshot failed; old service restarted'}
try {
 Copy-Item -LiteralPath (Join-Path $stageRoot 'NOVA-Server.exe') -Destination (Join-Path $novaRoot 'NOVA-Server.exe') -Force
 Copy-Item -Path (Join-Path $stageRoot '_internal\*') -Destination (Join-Path $novaRoot '_internal') -Recurse -Force
 Start-ScheduledTask -TaskName 'NOVA-Server'
 for ($novaStartAttempt=0;$novaStartAttempt -lt 25;$novaStartAttempt++) {
  if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) {break}
  Start-Sleep -Seconds 2
 }
 python C:\NOVA\nodes_release_check.py live
 if ($LASTEXITCODE -ne 0) {throw 'Post-upgrade verification failed'}
 Write-Output ('UPGRADE_VERIFIED '+$backupRoot)
} catch {
 Stop-ScheduledTask -TaskName 'NOVA-Server'
 Start-Sleep -Seconds 2
 Copy-Item -LiteralPath (Join-Path $backupRoot 'NOVA-Server.exe') -Destination (Join-Path $novaRoot 'NOVA-Server.exe') -Force
 Copy-Item -Path (Join-Path $backupRoot '_internal\*') -Destination (Join-Path $novaRoot '_internal') -Recurse -Force
 python C:\NOVA\nodes_release_snapshot.py restore
 Start-ScheduledTask -TaskName 'NOVA-Server'
 throw
}
