param([switch]$Check)
$ErrorActionPreference = 'Stop'
$wiqayaProject = $PSScriptRoot
$wiqayaPython = Join-Path $wiqayaProject '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $wiqayaPython)) { $wiqayaPython = Join-Path $wiqayaProject '..\.venv\Scripts\python.exe' }
if (-not (Test-Path -LiteralPath $wiqayaPython)) { throw 'Prepared Python environment not found. Run the project setup first.' }
$wiqayaCheckDir = Join-Path $wiqayaProject '..\ai-activation'
New-Item -ItemType Directory -Path $wiqayaCheckDir -Force | Out-Null
function Set-WiqayaStatus($value) {
    $value | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $wiqayaCheckDir 'status.json') -Encoding UTF8
}
& $wiqayaPython -c 'import flask, openai, playwright'
if ($LASTEXITCODE -ne 0) { throw 'A required Python package is missing.' }
if ($Check) { Write-Host 'WIQAYA AI launcher: dependencies ready. No API request made.'; exit 0 }

Write-Host ''
try { $Host.UI.RawUI.WindowTitle = 'WIQAYA - ACTIVER IA SANS PLAFOND' } catch {}
Write-Host 'WIQAYA - ACTIVATION DE L IA' -ForegroundColor Green
Write-Host 'La cle reste dans cette session. Elle ne sera ni enregistree ni affichee.'
Write-Host 'Aucun plafond total de requetes dans WIQAYA. Verification : au maximum 2 appels IA.'
Write-Host 'Une cle OpenAI avec un acces API et un credit disponible est necessaire.'
Write-Host ''
Set-WiqayaStatus @{status='waiting_for_private_key'}
$wiqayaSecret = $null
try {
    if ([string]::IsNullOrWhiteSpace($env:OPENAI_API_KEY)) {
        $wiqayaSecret = Read-Host 'Collez votre cle API OpenAI ici, puis appuyez sur Entree' -AsSecureString
        $env:OPENAI_API_KEY = ([System.Net.NetworkCredential]::new('', $wiqayaSecret)).Password.Trim()
    }
    if ([string]::IsNullOrWhiteSpace($env:OPENAI_API_KEY)) { throw 'No key entered. The existing server was left unchanged.' }

    # Replace only the identified local WIQAYA Python server.
    try {
        $wiqayaListeners = @(Get-NetTCPConnection -LocalPort 5050 -State Listen -ErrorAction Stop | Select-Object -ExpandProperty OwningProcess -Unique)
    } catch {
        # netstat can identify the listener without elevated network-query permissions.
        $wiqayaListeners = @(& netstat.exe -ano -p TCP | ForEach-Object {
            if ($_ -match '^\s*TCP\s+127\.0\.0\.1:5050\s+0\.0\.0\.0:0\s+\S+\s+(\d+)\s*$') { [int]$Matches[1] }
        } | Select-Object -Unique)
    }
    if ($wiqayaListeners.Count -gt 0) {
        if ($wiqayaListeners.Count -ne 1) { throw 'Cannot safely identify one server on port 5050.' }
        $wiqayaHtml = (Invoke-WebRequest 'http://127.0.0.1:5050/' -UseBasicParsing -TimeoutSec 3).Content
        $wiqayaInfo = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $wiqayaListeners[0])
        if (-not $wiqayaHtml.Contains('/static/js/wiqaya-academy.js') -or $wiqayaInfo.Name -notmatch '^python(w)?\.exe$' -or $wiqayaInfo.CommandLine -notmatch 'app\.py') {
            throw 'The process on port 5050 is not the identified WIQAYA server. It was left unchanged.'
        }
        Stop-Process -Id $wiqayaListeners[0] -ErrorAction Stop
        Start-Sleep -Milliseconds 500
    }
    # Never start a second listener when the old process was not actually stopped.
    $wiqayaProbe = New-Object System.Net.Sockets.TcpClient
    $wiqayaPortBusy = $false
    try { $wiqayaProbe.Connect('127.0.0.1',5050); $wiqayaPortBusy = $true } catch {} finally { $wiqayaProbe.Dispose() }
    if ($wiqayaPortBusy) { throw 'Port 5050 is still occupied. No second server was started.' }
    $env:WIQAYA_PORT = '5050'
    $env:WIQAYA_AI_CALL_LIMIT = 'unlimited'
    $env:WIQAYA_AI_CHECK_DIR = $wiqayaCheckDir
    $env:PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH = 'C:\Users\NS\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe'
    $wiqayaServer = Start-Process -FilePath $wiqayaPython -ArgumentList 'app.py' -WorkingDirectory $wiqayaProject -WindowStyle Hidden -RedirectStandardOutput (Join-Path $wiqayaCheckDir 'server.stdout.log') -RedirectStandardError (Join-Path $wiqayaCheckDir 'server.stderr.log') -PassThru
    Set-WiqayaStatus @{status='starting';process_id=$wiqayaServer.Id}
    $wiqayaReady = $false
    for ($wiqayaAttempt = 0; $wiqayaAttempt -lt 30; $wiqayaAttempt++) {
        try {
            $wiqayaResponse = Invoke-WebRequest 'http://127.0.0.1:5050/api/wiqaya/media' -UseBasicParsing -TimeoutSec 1
            if ($wiqayaResponse.StatusCode -eq 200) { $wiqayaReady = $true; break }
        } catch {}
        Start-Sleep -Milliseconds 300
    }
    if (-not $wiqayaReady) { throw 'The WIQAYA server did not become ready.' }
    Write-Host 'Serveur redemarre. Verification du plan et du simulateur...' -ForegroundColor Cyan
    & $wiqayaPython (Join-Path $wiqayaProject 'verify_live_ai.py')
    $wiqayaCheckExit = $LASTEXITCODE
    if ($wiqayaCheckExit -eq 0) {
        Write-Host 'SUCCES : plan et simulateur generes par IA, sans plafond total WIQAYA.' -ForegroundColor Green
        Write-Host 'Actualisez http://127.0.0.1:5050 et analysez DEMO000001 de nouveau.'
        Write-Host 'Les anciens profils expirent au redemarrage. Le serveur reste actif.'
    } else {
        $wiqayaStatus = Get-Content -LiteralPath (Join-Path $wiqayaCheckDir 'status.json') -Raw | ConvertFrom-Json
        Write-Host ('Verification incomplete. Code : ' + $wiqayaStatus.reason) -ForegroundColor Yellow
        Write-Host 'authentication : cle refusee. quota : credit API ou plafond du compte. model_unavailable : acces au modele.'
        Write-Host 'Ne collez jamais la cle dans le chat. Indiquez seulement le code affiche.'
    }
} catch {
    Set-WiqayaStatus @{status='launcher_error';error_type=$_.Exception.GetType().Name}
    Write-Host 'Activation interrompue. Consultez le diagnostic dans Codex, sans partager la cle.' -ForegroundColor Yellow
} finally {
    Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
    if ($null -ne $wiqayaSecret) { $wiqayaSecret.Dispose() }
}
Read-Host 'Appuyez sur Entree pour fermer cette fenetre. Le serveur reste actif'
