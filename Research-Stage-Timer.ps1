$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$stageRoot='C:\NOVA\staging-v03'
if ((Resolve-Path -LiteralPath $stageRoot).Path -ne $stageRoot) {throw 'Unexpected stage path'}
Stop-ScheduledTask -TaskName 'NOVA-Staging'
Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ ($stageRoot+'\NOVA-Server.exe') | Stop-Process
$script=Join-Path $stageRoot 'start-stage.ps1'
$body=Get-Content -LiteralPath $script -Raw
$body.Replace("NOVA_SCHEDULER_ENABLED='0'","NOVA_SCHEDULER_ENABLED='1'") | Set-Content -LiteralPath $script -Encoding UTF8
Start-ScheduledTask -TaskName 'NOVA-Staging'
'STAGE_REAL_TIMER_ENABLED'
