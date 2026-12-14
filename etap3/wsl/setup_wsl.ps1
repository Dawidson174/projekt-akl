# Windows: WSL2 + Ubuntu 24.04 dla projektu (SITL ArduPilota działa w Linuksie, jak na macOS).
#   powershell -ExecutionPolicy Bypass -File etap3\wsl\setup_wsl.ps1
# Wymaga: włączonej wirtualizacji i funkcji "Platforma maszyny wirtualnej" (wsl --install, potem restart Windows).
# Tworzy w Ubuntu użytkownika "akl" (sudo bez hasła, tylko na potrzeby tej maszyny deweloperskiej), ustawia sieć WSL
# w trybie mirrored (QGroundControl na Windows widzi SITL na UDP 14550) i uruchamia etap3/wsl/setup_wsl.sh.
param([string]$Distro = "Ubuntu-24.04", [string]$User = "akl", [string]$Branch = "etap3/a-integracja")
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path

function Invoke-Wsl([string]$cmd, [string]$u = $User) {
    wsl.exe -d $Distro -u $u -- bash -lc $cmd
    if ($LASTEXITCODE -ne 0) { throw "WSL: polecenie nieudane ($LASTEXITCODE): $cmd" }
}

# 1. dystrybucja
$installed = (wsl.exe -l -q) -join "`n" -replace "`0", ""
if ($installed -notmatch [regex]::Escape($Distro)) {
    Write-Host "=== Instalacja $Distro"
    wsl.exe --install -d $Distro --no-launch
    wsl.exe --set-default-version 2 | Out-Null
    $installed = (wsl.exe -l -q) -join "`n" -replace "`0", ""
    if ($installed -notmatch [regex]::Escape($Distro)) {
        $exe = Get-Command ("ubuntu" + ($Distro -replace "[^0-9]", "") + ".exe") -ErrorAction SilentlyContinue
        if ($exe) { & $exe.Source install --root } else { throw "Nie udało się zarejestrować $Distro" }
    }
}

# 2. użytkownik projektu (bez wpisywania hasła)
Invoke-Wsl "id $User >/dev/null 2>&1 || (useradd -m -s /bin/bash -G sudo $User && echo '$User ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/$User && chmod 440 /etc/sudoers.d/$User); grep -q '^default=$User' /etc/wsl.conf 2>/dev/null || printf '[user]\ndefault=$User\n' >> /etc/wsl.conf" "root"

# 3. sieć mirrored (localhost wspólny z Windows: QGroundControl / porty 14550)
$cfg = "$env:USERPROFILE\.wslconfig"
$txt = if (Test-Path $cfg) { Get-Content $cfg -Raw } else { "" }
if ($txt -notmatch "networkingMode") {
    if ($txt -notmatch "\[wsl2\]") { $txt += "`n[wsl2]`n" }
    $txt = $txt -replace "\[wsl2\]", "[wsl2]`nnetworkingMode=mirrored"
    Set-Content -Path $cfg -Value $txt.Trim() -Encoding utf8
    wsl.exe --shutdown
}

# 4. środowisko w Linuksie
$src = Invoke-Expression "wsl.exe -d $Distro -u $User -- wslpath -a '$($Repo -replace '\\','/')'"
Write-Host "=== setup_wsl.sh (repo Windows: $src)"
Invoke-Wsl "bash '$src/etap3/wsl/setup_wsl.sh' --src '$src' --branch '$Branch'"
Write-Host "Gotowe. Lot: wsl -d $Distro -- bash -lc 'cd ~/projekt-akl && etap3/run_integrated.sh --dataset zdjecia2 --speedup 4 --map --name I1'"
