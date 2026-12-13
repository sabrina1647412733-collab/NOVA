param([ValidateSet('app','https')][string]$Component)
$ErrorActionPreference='Stop'
$novaRoot='C:\NOVA'
Set-Location -LiteralPath $novaRoot
$env:TEMP=Join-Path $novaRoot 'tmp';$env:TMP=$env:TEMP
$env:APPDATA=Join-Path $novaRoot 'runtime-config'
$env:LOCALAPPDATA=Join-Path $novaRoot 'runtime-cache'
foreach ($directory in @('logs','tmp','runtime-config','runtime-cache')) {New-Item -ItemType Directory -Path (Join-Path $novaRoot $directory) -Force | Out-Null}
$outputLog=Join-Path $novaRoot "logs/$Component.out.log"
$errorLog=Join-Path $novaRoot "logs/$Component.err.log"
foreach ($path in @($outputLog,$errorLog)) {
    if ((Test-Path -LiteralPath $path) -and (Get-Item -LiteralPath $path).Length -gt 5MB) {Move-Item -LiteralPath $path -Destination ($path+'.previous') -Force}
}
if ($Component -eq 'app') {
    $process=Start-Process -FilePath (Join-Path $novaRoot 'NOVA-Server.exe') -WorkingDirectory $novaRoot -WindowStyle Hidden -RedirectStandardOutput $outputLog -RedirectStandardError $errorLog -PassThru
} else {
    $process=Start-Process -FilePath (Join-Path $novaRoot 'caddy.exe') -ArgumentList @('run','--config','C:\NOVA\Caddyfile','--adapter','caddyfile') -WorkingDirectory $novaRoot -WindowStyle Hidden -RedirectStandardOutput $outputLog -RedirectStandardError $errorLog -PassThru
}
$process.PriorityClass='BelowNormal'
$process.WaitForExit()
exit $process.ExitCode
