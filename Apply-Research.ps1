$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
$stageRoot=Join-Path $novaRoot 'staging-v03'
if ((Resolve-Path -LiteralPath $novaRoot).Path -ne 'C:\NOVA') {throw 'Unexpected NOVA root'}
python C:\NOVA\research_release_check.py stage
if ($LASTEXITCODE -ne 0) {throw 'Staging validation failed; production untouched'}
Stop-ScheduledTask -TaskName 'NOVA-Staging'
Start-Sleep -Seconds 2
$stageProcesses=Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ (Join-Path $stageRoot 'NOVA-Server.exe')
foreach ($stageProcess in $stageProcesses) {Stop-Process -Id $stageProcess.Id;Wait-Process -Id $stageProcess.Id -ErrorAction SilentlyContinue}
Unregister-ScheduledTask -TaskName 'NOVA-Staging' -Confirm:$false
$stamp=Get-Date -Format yyyyMMdd-HHmmss
$backupRoot=Join-Path $novaRoot ('backups\release-v03-'+$stamp)
New-Item -ItemType Directory -Path $backupRoot | Out-Null
Copy-Item -LiteralPath (Join-Path $novaRoot 'NOVA-Server.exe') -Destination $backupRoot
Copy-Item -LiteralPath (Join-Path $novaRoot '_internal') -Destination $backupRoot -Recurse
Copy-Item -LiteralPath (Join-Path $novaRoot 'server-config.json') -Destination $backupRoot
# Stop only NOVA's backend; Caddy, IIS and other projects keep running.
Stop-ScheduledTask -TaskName 'NOVA-Server'
Start-Sleep -Seconds 2
$oldProcess=Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ (Join-Path $novaRoot 'NOVA-Server.exe')
if ($oldProcess) {throw 'NOVA backend has not stopped; refusing to overwrite running files'}
# A final consistent snapshot immediately before any schema change.
$env:NOVA_UPGRADE_BACKUP=$backupRoot
python C:\NOVA\research_release_snapshot.py
if ($LASTEXITCODE -ne 0) {Start-ScheduledTask -TaskName 'NOVA-Server';throw 'Snapshot failed; old service restarted'}
try {
 Copy-Item -LiteralPath (Join-Path $stageRoot 'NOVA-Server.exe') -Destination (Join-Path $novaRoot 'NOVA-Server.exe') -Force
 Copy-Item -Path (Join-Path $stageRoot '_internal\*') -Destination (Join-Path $novaRoot '_internal') -Recurse -Force
 Start-ScheduledTask -TaskName 'NOVA-Server'
 Start-Sleep -Seconds 6
 python C:\NOVA\research_release_check.py live
 if ($LASTEXITCODE -ne 0) {throw 'Post-upgrade verification failed'}
 Write-Output ('UPGRADE_VERIFIED '+$backupRoot)
} catch {
 Stop-ScheduledTask -TaskName 'NOVA-Server'
 Start-Sleep -Seconds 2
 Copy-Item -LiteralPath (Join-Path $backupRoot 'NOVA-Server.exe') -Destination (Join-Path $novaRoot 'NOVA-Server.exe') -Force
 Copy-Item -Path (Join-Path $backupRoot '_internal\*') -Destination (Join-Path $novaRoot '_internal') -Recurse -Force
 python C:\NOVA\research_release_snapshot.py restore
 Start-ScheduledTask -TaskName 'NOVA-Server'
 throw
}
