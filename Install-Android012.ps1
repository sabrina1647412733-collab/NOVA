$ErrorActionPreference='Stop'
$source='C:\NOVA\tmp\NOVA-Android-0.1.2.apk.new'
$hash='8d7e96a951884e737dc7d37159fa3267f8d5577ab1d4ea5a77dd2061e855e259'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLower() -ne $hash) {throw 'APK checksum mismatch'}
$backup='C:\NOVA\backups\android-012-'+(Get-Date -Format yyyyMMdd-HHmmss)
New-Item -ItemType Directory -Path $backup | Out-Null
$old='C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk'
if (Test-Path -LiteralPath $old) {Copy-Item -LiteralPath $old -Destination $backup}
$targets=@('C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk','C:\NOVA\_internal\downloads\NOVA-Android.apk','C:\NOVA\_internal\frontend\dist\assets\NOVA-Android-0.1.2.apk')
foreach ($target in $targets) {
 $folder=(Resolve-Path -LiteralPath (Split-Path $target)).Path
 if (-not $folder.StartsWith('C:\NOVA\_internal\')) {throw 'Unexpected APK destination'}
 $temporary=$target+'.new'
 Copy-Item -LiteralPath $source -Destination $temporary -Force
 if ((Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash.ToLower() -ne $hash) {throw 'Copied APK checksum mismatch'}
 Move-Item -LiteralPath $temporary -Destination $target -Force
}
Write-Output ('ANDROID_012_VERIFIED '+$backup)
