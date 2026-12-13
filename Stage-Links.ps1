$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
$stageRoot=Join-Path $novaRoot 'staging-v04'
if ((Resolve-Path -LiteralPath $novaRoot).Path -ne 'C:\NOVA') {throw 'Unexpected NOVA root'}
if (Test-Path -LiteralPath $stageRoot) {throw 'Stage already exists; inspect before retry'}
Expand-Archive -LiteralPath (Join-Path $novaRoot 'nova-cloud-v04.zip') -DestinationPath $stageRoot
python C:\NOVA\links_release_check.py prepare
if ($LASTEXITCODE -ne 0) {throw 'Stage prepare failed'}
& C:\NOVA\Start-LinksStage.ps1
