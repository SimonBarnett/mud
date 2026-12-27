$log = 'C:\mud\_deploy-disc-fix.log'
function L([string]$m) {
    Add-Content -Path $log -Value ("{0} {1}" -f (Get-Date -Format o), $m)
}
L 'restart start'
Start-Sleep -Seconds 2
try {
    Get-Process -Name disc -ErrorAction SilentlyContinue | Stop-Process -Force
    $deadline = (Get-Date).AddSeconds(15)
    while ((Get-Process -Name disc -ErrorAction SilentlyContinue) -and ((Get-Date) -lt $deadline)) {
        Start-Sleep -Milliseconds 300
    }
    if (Get-Process -Name disc -ErrorAction SilentlyContinue) {
        throw 'disc still running'
    }
    if (-not (Test-Path C:\mud\disc.dll) -or ((Get-Item C:\mud\disc.dll).Length -lt 139000)) {
        Copy-Item -Force C:\mud\host\app\disc.dll C:\mud\disc.dll
        Copy-Item -Force C:\mud\host\app\disc.pdb C:\mud\disc.pdb
    }
    Start-Process -FilePath C:\mud\disc.exe -WorkingDirectory C:\mud
    Start-Sleep -Seconds 4
    $play = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'play_session\.py' }
    L ("play_session=" + [bool]$play)
    L ("disc=" + [bool](Get-Process -Name disc -ErrorAction SilentlyContinue))
    $bytes = [IO.File]::ReadAllBytes('C:\mud\disc.dll')
    $text = [Text.Encoding]::Unicode.GetString($bytes)
    L ("marker=" + $text.Contains('Agent restarted in a new session.'))
    L ("dll=" + (Get-Item C:\mud\disc.dll).Length)
    L 'restart done'
}
catch {
    L ("restart fault " + $_.Exception.Message)
    if (-not (Get-Process -Name disc -ErrorAction SilentlyContinue)) {
        Start-Process -FilePath C:\mud\disc.exe -WorkingDirectory C:\mud
        L 'disc restarted after fault'
    }
}
