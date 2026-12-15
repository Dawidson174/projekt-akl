# Lot na żywo do pokazu (Windows + WSL2): SITL z mapą i konsolą MAVProxy, program misji z wizją, raport.
#   powershell -ExecutionPolicy Bypass -File etap3\demo\lot_na_zywo.ps1                 # I1, x4
#   powershell -ExecutionPolicy Bypass -File etap3\demo\lot_na_zywo.ps1 -Lot F5          # awaria: zawieszenie detekcji
#   powershell -ExecutionPolicy Bypass -File etap3\demo\lot_na_zywo.ps1 -Lot F7 -Speedup 8
# Loty: I1, I2 (bez awarii), F1 (brak klatek), F2/F4 (klatki ucięte/czarne), F3 (zawieszenie strumienia),
# F5 (zawieszenie detekcji), F6 (awaria procesu), F7 (brak namiotu), F8 (brak obu), F9 (niewiarygodne dane), F10 (bateria).
# Zmiana tempa w trakcie lotu: w oknie konsoli MAVProxy wpisz np.  param set SIM_SPEEDUP 8   (1 = czas rzeczywisty).
# Log programu przewija się w tym oknie; po locie raport: etap2/runs/<data>_pokaz_<lot>/ (integration.md, map.html).
param(
    [ValidateSet("I1", "I2", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10")][string]$Lot = "I1",
    [int]$Speedup = 4,
    [switch]$NoMap,
    [string]$Distro = "Ubuntu-24.04"
)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.Encoding]::UTF8   # polskie znaki z logu WSL
$flags = @{
    "I1" = "--dataset zdjecia2"; "I2" = "--dataset zdjecia3";
    "F1" = "--dataset zdjecia2 --inject-no-frames-s 0"; "F5" = "--dataset zdjecia2 --inject-detector-hang-s 0";
    "F2" = "--dataset zdjecia2 --inject-corrupt-frames truncated"; "F3" = "--dataset zdjecia2 --inject-stream-hang-s 0";
    "F4" = "--dataset zdjecia2 --inject-corrupt-frames black";
    "F6" = "--dataset zdjecia2 --inject-detector-crash-s 0 --inject-crash-mode exit";
    "F9" = "--dataset zdjecia2 --etap3-config etap3/variants/f9_niewiarygodne.yaml";
    "F7" = "--dataset zdjecia2 --inject-drop-class tent"; "F8" = "--dataset zdjecia2 --inject-drop-class all";
    "F10" = "--dataset zdjecia2 --inject-battery-fail-s 40"
}
$opis = @{
    "I1" = "lot zintegrowany (zdjecia2): cele z wizji, zrzut, lądowanie"; "I2" = "lot zintegrowany (zdjecia3)";
    "F1" = "awaria kamery: brak klatek od początku przeszukiwania"; "F5" = "awaria: zawieszenie procesu detekcji";
    "F2" = "awaria kamery: ucięte pliki JPEG"; "F3" = "awaria kamery: zawieszenie strumienia";
    "F4" = "awaria kamery: czarne klatki"; "F6" = "awaria procesu detekcji (exit 1)";
    "F9" = "niewiarygodne dane wizji (próg R95 2 m)";
    "F7" = "brak wykrycia namiotu"; "F8" = "brak wykrycia obu celów"; "F10" = "niska bateria w czasie przeszukiwania"
}
$map = if ($NoMap) { "" } else { "--map" }
Write-Host "=== Lot $Lot - $($opis[$Lot]) (SITL x$Speedup)" -ForegroundColor Cyan
Write-Host "Okna MAVProxy (mapa, konsola) otworzą się po ok. 20 s. Tempo w trakcie: w konsoli MAVProxy 'param set SIM_SPEEDUP 8'."
Write-Host "Na co patrzeć w logu: ZDJĘCIE / KLATKA (kamera), DECYZJA NADZORU albo FAILSAFE (nadzór), ZRZUT, STAN: ... -> LANDED." -ForegroundColor DarkGray
# kod w WSL zgodny z repo na Windows (gałąź bieżąca), potem lot
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path -replace '\\', '/'
$src = (wsl.exe -d $Distro -- wslpath -a "$repo").Trim()
$branch = (git -C "$repo" branch --show-current).Trim()
$cmd = "cd ~/projekt-akl && git fetch -q win && git checkout -q -B $branch win/$branch && " +
       "etap3/run_integrated.sh $($flags[$Lot]) --speedup $Speedup $map --name pokaz_$Lot"
wsl.exe -d $Distro --exec bash -lc $cmd                      # log programu na żywo w tym oknie
# raport i mapa przebiegu do repo na Windows (bez logów autopilota .BIN/.tlog)
$run = (wsl.exe -d $Distro --exec bash -lc "ls -dt ~/projekt-akl/etap2/runs/*_pokaz_$Lot | head -1").Trim()
wsl.exe -d $Distro --exec rsync -a --exclude "*.BIN" --exclude "*.tlog" "$run" "$src/etap2/runs/"
$name = Split-Path $run -Leaf
Write-Host "=== Koniec lotu $Lot. Raport i mapa: etap2\runs\$name\ (integration.md, map.html)" -ForegroundColor Cyan
if (Test-Path "$repo/etap2/runs/$name/map.html") { Start-Process "$repo/etap2/runs/$name/map.html" }
