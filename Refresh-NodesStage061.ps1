$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$stageRoot='C:\NOVA\staging-v061'
if ((Resolve-Path -LiteralPath $stageRoot).Path -ne $stageRoot) {throw 'Unexpected stage root'}
Stop-ScheduledTask -TaskName 'NOVA-Staging'
Start-Sleep -Seconds 2
$stageProcesses=Get-Process -Name 'NOVA-Server' -ErrorAction SilentlyContinue | Where-Object Path -EQ (Join-Path $stageRoot 'NOVA-Server.exe')
foreach ($stageProcess in $stageProcesses) {Stop-Process -Id $stageProcess.Id;Wait-Process -Id $stageProcess.Id -ErrorAction SilentlyContinue}
Expand-Archive -LiteralPath 'C:\NOVA\nova-cloud-v061.zip' -DestinationPath $stageRoot -Force
Start-ScheduledTask -TaskName 'NOVA-Staging'
Write-Output 'STAGE_REFRESHED'
