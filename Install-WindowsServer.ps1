$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$novaRoot='C:\NOVA'
if (!(Test-Path -LiteralPath (Join-Path $novaRoot 'NOVA-Server.exe'))) {throw 'Deployment bundle not extracted'}
foreach ($port in @(443,8765,2019)) {
    if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {throw "Port $port already in use; no existing service was stopped"}
}
foreach ($name in @('NOVA-Server','NOVA-HTTPS')) {
    if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) {throw "Task $name already exists; no overwrite performed"}
}
$userSid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
& icacls.exe $novaRoot '/inheritance:r' '/grant:r' '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' ("*$($userSid):(OI)(CI)F") | Out-Null
if ($LASTEXITCODE) {throw 'Unable to restrict NOVA directory access'}
foreach ($directory in @('logs','secrets','tmp','caddy-state','runtime-config','runtime-cache')) {New-Item -ItemType Directory -Path (Join-Path $novaRoot $directory) -Force | Out-Null}
Set-Location -LiteralPath $novaRoot
& .\caddy.exe validate --config .\Caddyfile --adapter caddyfile
if ($LASTEXITCODE) {throw 'Caddy validation failed'}
$principal=New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\$env:USERNAME" -LogonType S4U -RunLevel Limited
$trigger=New-ScheduledTaskTrigger -AtStartup
$settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
foreach ($entry in @(@('NOVA-Server','app'),@('NOVA-HTTPS','https'))) {
    if ($entry[1] -eq 'app') {
        $action=New-ScheduledTaskAction -Execute 'C:\NOVA\NOVA-Server.exe' -WorkingDirectory $novaRoot
    } else {
        $action=New-ScheduledTaskAction -Execute 'C:\NOVA\caddy.exe' -Argument 'run --config C:\NOVA\Caddyfile --adapter caddyfile' -WorkingDirectory $novaRoot
    }
    Register-ScheduledTask -TaskName $entry[0] -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'NOVA isolated cloud service' | Out-Null
}
if (!(Get-NetFirewallRule -DisplayName 'NOVA HTTPS 443' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'NOVA HTTPS 443' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 443 -Program 'C:\NOVA\caddy.exe' -Profile Any | Out-Null
}
Start-ScheduledTask -TaskName 'NOVA-Server'
Start-ScheduledTask -TaskName 'NOVA-HTTPS'
Write-Output 'NOVA tasks started. Existing IIS / other services were not changed.'
