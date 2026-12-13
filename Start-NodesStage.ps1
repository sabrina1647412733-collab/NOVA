$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$stageRoot='C:\NOVA\staging-v070'
if ((Resolve-Path -LiteralPath $stageRoot).Path -ne 'C:\NOVA\staging-v070') {throw 'Unexpected staging root'}
$existing=Get-ScheduledTask -TaskName 'NOVA-Staging' -ErrorAction SilentlyContinue
if ($existing) {throw 'NOVA-Staging task exists; inspect before retry'}
@'
$env:NOVA_SCHEDULER_ENABLED='0'
& 'C:\NOVA\staging-v070\NOVA-Server.exe'
exit $LASTEXITCODE
'@ | Set-Content -LiteralPath (Join-Path $stageRoot 'start-stage.ps1') -Encoding UTF8
$action=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -NonInteractive -WindowStyle Hidden -File "C:\NOVA\staging-v070\start-stage.ps1"' -WorkingDirectory $stageRoot
$principal=(Get-ScheduledTask -TaskName 'NOVA-Server').Principal
$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
Register-ScheduledTask -TaskName 'NOVA-Staging' -Action $action -Principal $principal -Settings $settings -Description 'Temporary isolated NOVA upgrade validation; scheduler disabled' | Out-Null
Start-ScheduledTask -TaskName 'NOVA-Staging'
Write-Output 'STAGE_TASK_STARTED'
