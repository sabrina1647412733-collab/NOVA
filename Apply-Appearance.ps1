$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
$distRoot='C:\NOVA\_internal\frontend\dist'
$stageRoot='C:\NOVA\appearance-staging'
if ((Resolve-Path -LiteralPath $novaRoot).Path -ne 'C:\NOVA') {throw 'Unexpected NOVA root'}
if ((Resolve-Path -LiteralPath $distRoot).Path -ne $distRoot) {throw 'Unexpected frontend path'}
if (Test-Path -LiteralPath $stageRoot) {throw 'Appearance staging exists; inspect before retry'}
$expected=(Get-Content -LiteralPath 'C:\NOVA\appearance.sha256' -Raw).Trim()
if ((Get-FileHash -LiteralPath 'C:\NOVA\appearance.zip').Hash -ne $expected) {throw 'Appearance package hash mismatch'}
Expand-Archive -LiteralPath 'C:\NOVA\appearance.zip' -DestinationPath $stageRoot
if (-not (Test-Path -LiteralPath ($stageRoot+'\index.html'))) {throw 'Missing frontend index'}
$backupRoot=Join-Path $novaRoot ('backups\appearance-'+(Get-Date -Format yyyyMMdd-HHmmss))
Copy-Item -LiteralPath $distRoot -Destination $backupRoot -Recurse
try {
 # Copy new hashed assets first; update index last so open pages retain valid old assets.
 foreach ($directory in @('assets','icons')) {Copy-Item -LiteralPath (Join-Path $stageRoot $directory) -Destination $distRoot -Recurse -Force}
 foreach ($file in @('manifest.webmanifest','sw.js','offline.html')) {Copy-Item -LiteralPath (Join-Path $stageRoot $file) -Destination $distRoot -Force}
 Copy-Item -LiteralPath ($stageRoot+'\index.html') -Destination $distRoot -Force
 Write-Output ('APPEARANCE_UPDATED '+$backupRoot)
} catch {
 Copy-Item -Path ($backupRoot+'\*') -Destination $distRoot -Recurse -Force
 throw
}
