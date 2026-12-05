param(
    [int]$FrontendPort = 5174,
    [int]$SimulatorPort = 8504
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $ProjectRoot
$env:TEMP = Join-Path $ProjectRoot '.tmp'
$env:TMP = $env:TEMP
$env:npm_config_cache = Join-Path $ProjectRoot '.npm-cache'
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
$Python = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) {
    python -m venv (Join-Path $ProjectRoot '.venv')
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the Python virtual environment.' }
    & $Python -m pip install --no-cache-dir -r (Join-Path $ProjectRoot 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Could not install Python requirements.' }
}
if (-not (Test-Path -LiteralPath (Join-Path $ProjectRoot 'node_modules\vite\bin\vite.js'))) {
    npm ci --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'Could not install frontend requirements.' }
}
# Read user-scoped credentials even when the parent desktop app started before they were configured.
foreach ($credentialName in @('RUNWARE_API_KEY','GEMINI_API_KEY','ANTHROPIC_API_KEY','OPENAI_API_KEY')) {
    if (-not [Environment]::GetEnvironmentVariable($credentialName, 'Process')) {
        $userCredential = [Environment]::GetEnvironmentVariable($credentialName, 'User')
        if ($userCredential) { [Environment]::SetEnvironmentVariable($credentialName, $userCredential, 'Process') }
    }
}
$env:VITE_STREAMLIT_URL = "http://localhost:$SimulatorPort/Simulator?embed=true"
$env:VITE_COACH_API_URL = 'http://localhost:8505/api/coach'
$env:UTILIX_FRONTEND_ORIGIN = "http://localhost:$FrontendPort"
if (-not (Get-NetTCPConnection -State Listen -LocalPort $SimulatorPort -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $Python -WorkingDirectory $ProjectRoot -WindowStyle Hidden -ArgumentList @('-m','streamlit','run','app.py','--server.headless','true','--server.port',"$SimulatorPort") | Out-Null
} else {
    Write-Warning "Port $SimulatorPort is already in use. Verify the existing Streamlit server is this Utilix project."
}
if (-not (Get-NetTCPConnection -State Listen -LocalPort $FrontendPort -ErrorAction SilentlyContinue)) {
    $Vite = Join-Path $ProjectRoot 'node_modules\vite\bin\vite.js'
    Start-Process -FilePath (Get-Command node.exe).Source -WorkingDirectory $ProjectRoot -WindowStyle Hidden -ArgumentList @("`"$Vite`"",'--host','127.0.0.1','--port',"$FrontendPort",'--strictPort') | Out-Null
}
if (-not (Get-NetTCPConnection -State Listen -LocalPort 8505 -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $Python -WorkingDirectory $ProjectRoot -WindowStyle Hidden -ArgumentList @('coach_api.py') | Out-Null
}
$ready = $false
for ($attempt = 0; $attempt -lt 40; $attempt++) {
    try {
        $frontend = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$FrontendPort/experience.html" -TimeoutSec 2
        $simulator = Invoke-RestMethod -Uri "http://localhost:$SimulatorPort/_stcore/health" -TimeoutSec 2
        $coach = Invoke-RestMethod -Uri 'http://127.0.0.1:8505/api/health' -TimeoutSec 2
        if ($frontend.Content -match 'experience-root' -and $simulator -eq 'ok' -and $coach.service -eq 'utilix-coach') {
            $ready = $true
            break
        }
    } catch { }
    Start-Sleep -Milliseconds 300
}
if (-not $ready) { throw 'Utilix services did not become ready. Check for a port conflict or startup error.' }
Write-Output "Open http://localhost:$FrontendPort/experience.html"
Write-Output "The simulated utility workspace runs at http://localhost:$SimulatorPort/"
