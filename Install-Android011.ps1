$ErrorActionPreference='Stop'
$source='C:\NOVA\tmp\NOVA-Android-0.1.1.apk.new'
$hash='e38c6ec1e855feab409b3e0d9cfec5da10d19a8c872b08a0db70ee27b37d344a'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLower() -ne $hash) {throw 'APK checksum mismatch'}
$backup='C:\NOVA\backups\android-011-'+(Get-Date -Format yyyyMMdd-HHmmss)
New-Item -ItemType Directory -Path $backup | Out-Null
$old='C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk'
if (Test-Path -LiteralPath $old) {Copy-Item -LiteralPath $old -Destination $backup}
$targets=@('C:\NOVA\_internal\downloads\NOVA-Android-0.1.0.apk','C:\NOVA\_internal\downloads\NOVA-Android.apk','C:\NOVA\_internal\frontend\dist\assets\NOVA-Android-0.1.1.apk')
foreach ($target in $targets) {
 $folder=(Resolve-Path -LiteralPath (Split-Path $target)).Path
 if (-not $folder.StartsWith('C:\NOVA\_internal\')) {throw 'Unexpected APK destination'}
 $temporary=$target+'.new'
 Copy-Item -LiteralPath $source -Destination $temporary -Force
 if ((Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash.ToLower() -ne $hash) {throw 'Copied APK checksum mismatch'}
 Move-Item -LiteralPath $temporary -Destination $target -Force
}
Write-Output ('ANDROID_011_VERIFIED '+$backup)
