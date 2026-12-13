$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$stageRoot='C:\NOVA\staging-v03'
if ((Resolve-Path -LiteralPath $stageRoot).Path -ne $stageRoot) {throw 'Unexpected stage path'}
if (-not (Test-Path -LiteralPath ($stageRoot+'\research-live-proof.json'))) {throw 'Real research proof missing'}
Copy-Item -LiteralPath ($stageRoot+'\research-live-proof.json') -Destination 'C:\NOVA\research-stage-live-proof.json'
Stop-ScheduledTask -TaskName 'NOVA-Staging'
Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ ($stageRoot+'\NOVA-Server.exe') | Stop-Process
Start-Sleep -Seconds 2
python C:\NOVA\research_release_check.py prepare
if ($LASTEXITCODE -ne 0) {throw 'Stage reset failed'}
$script=Join-Path $stageRoot 'start-stage.ps1'
$body=Get-Content -LiteralPath $script -Raw
$body.Replace("NOVA_SCHEDULER_ENABLED='1'","NOVA_SCHEDULER_ENABLED='0'") | Set-Content -LiteralPath $script -Encoding UTF8
Start-ScheduledTask -TaskName 'NOVA-Staging'
'STAGE_RESET_TO_PRODUCTION_SNAPSHOT'
