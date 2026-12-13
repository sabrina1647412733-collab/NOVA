$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
if ((Resolve-Path -LiteralPath $novaRoot).Path -ne 'C:\NOVA') {throw 'Unexpected NOVA root'}
if (Get-ScheduledTask -TaskName 'NOVA-Staging' -ErrorAction SilentlyContinue) {throw 'Staging task remains'}
if (-not (Test-Path -LiteralPath 'C:\NOVA\backups\release-v03-20261109-045735\nova.db')) {throw 'Rollback snapshot missing'}
$stageRoot='C:\NOVA\staging-v03'
if (Get-Process -Name NOVA-Server -ErrorAction SilentlyContinue | Where-Object Path -EQ ($stageRoot+'\NOVA-Server.exe')) {throw 'Staging still running'}
# These are exclusively this deployment's temporary copies. Preserve production and backups.
foreach ($target in @('C:\NOVA\staging-v03','C:\NOVA\nova-cloud-v03.zip','C:\NOVA\nova-cloud-v03-fix.zip')) {
 if (Test-Path -LiteralPath $target) {
  $resolved=(Resolve-Path -LiteralPath $target).Path
  if ($resolved -ne $target) {throw 'Unexpected cleanup path'}
  if ((Get-Item -LiteralPath $target).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Refusing reparse point'}
  Remove-Item -LiteralPath $target -Recurse -Force
 }
}
$bytes=(Get-ChildItem -LiteralPath $novaRoot -Recurse -File | Measure-Object Length -Sum).Sum
[PSCustomObject]@{temporary_stage_removed=$true;rollback_preserved=$true;cloud_nova_bytes=$bytes} | ConvertTo-Json -Compress
