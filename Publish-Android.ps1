$ErrorActionPreference='Stop'
$source='C:\NOVA\tmp\NOVA-Android-0.1.3.apk.new'
$incomingManifest='C:\NOVA\tmp\nova-android-release.json.new'
$expected='c335062ca65e5a68f64b6030124f18794e14aeeca1c6569e8c0f7a5038de9075'
$release=Get-Content -LiteralPath $incomingManifest -Raw | ConvertFrom-Json
if ($release.package_name -ne 'cn.nova.personal' -or $release.version_code -ne 4 -or $release.sha256 -ne $expected -or $release.size -ne (Get-Item -LiteralPath $source).Length -or $release.url -ne 'https://47.114.60.34/assets/NOVA-Android-0.1.3.apk') {throw 'Release metadata mismatch'}
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLower() -ne $expected) {throw 'APK checksum mismatch'}
$asset='C:\NOVA\_internal\frontend\dist\assets\NOVA-Android-0.1.3.apk'
$metadata='C:\NOVA\_internal\frontend\dist\assets\nova-android-release.json'
if (Test-Path -LiteralPath $metadata) {$previous=Get-Content -LiteralPath $metadata -Raw | ConvertFrom-Json;if ([int]$previous.version_code -gt [int]$release.version_code) {throw 'Release downgrade rejected'}}
if ((Test-Path -LiteralPath $asset) -and (Get-FileHash -LiteralPath $asset -Algorithm SHA256).Hash.ToLower() -ne $expected) {throw 'Versioned APK already published with different content; bump version'}
$backup='C:\NOVA\backups\android-0.1.3-'+(Get-Date -Format yyyyMMdd-HHmmss)
New-Item -ItemType Directory -Path $backup | Out-Null
foreach ($old in @('C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk',$metadata)) {if (Test-Path -LiteralPath $old) {Copy-Item -LiteralPath $old -Destination $backup}}
# Publish immutable object before any reader can see its manifest.
$targets=@($asset,'C:\NOVA\_internal\downloads\NOVA-Android.apk','C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk')
foreach ($target in $targets) {
 $folder=(Resolve-Path -LiteralPath (Split-Path $target)).Path
 if (-not $folder.StartsWith('C:\NOVA\_internal\')) {throw 'Unexpected release target'}
 Copy-Item -LiteralPath $source -Destination ($target+'.new') -Force
 Move-Item -LiteralPath ($target+'.new') -Destination $target -Force
}
Copy-Item -LiteralPath $incomingManifest -Destination ($metadata+'.new') -Force
Move-Item -LiteralPath ($metadata+'.new') -Destination $metadata -Force
Write-Output ('ANDROID_RELEASE_PUBLISHED '+$backup)
