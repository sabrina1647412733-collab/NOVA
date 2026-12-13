$ErrorActionPreference='Stop'
$newApk='C:\NOVA\tmp\NOVA-Android-0.1.0.apk.new'
$target='C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk'
if ((Resolve-Path -LiteralPath (Split-Path $target)).Path -ne 'C:\NOVA\_internal\downloads') {throw 'Unexpected APK directory'}
if ((Get-FileHash -LiteralPath $newApk -Algorithm SHA256).Hash.ToLower() -ne '8874d75584933aa5f6642dc6a6d320e3be0b5264ee790d88c880274dce4b4b78') {throw 'APK checksum mismatch'}
Move-Item -LiteralPath $newApk -Destination $target -Force
Write-Output 'ANDROID_PACKAGE_VERIFIED'
