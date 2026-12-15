# Pokaz Etapu 3 (ok. 15 min)

## Przed pokazem (5 min)
1. Windows: otwórz PowerShell w katalogu repo. Sprawdzenie środowiska:
   `wsl -d Ubuntu-24.04 -- bash -lc "cd ~/projekt-akl && etap2/.venv/bin/python -m etap3.check_system"` (0 błędów).
2. Otwórz w przeglądarce `etap3/results/pokaz.html` (potrzebny internet do podkładu mapy) i PDF `docs/dokumentacja_etap3.pdf`.

## 1. Lot na żywo: I1 (ok. 4 min)
```powershell
powershell -ExecutionPolicy Bypass -File etap3\demo\lot_na_zywo.ps1 -Lot I1
```
- Po ok. 20 s otwierają się okna MAVProxy: **mapa** (samolot, misja) i **konsola** (tryb, wysokość, prędkość).
- **Tempo:** w konsoli MAVProxy `param set SIM_SPEEDUP 8` (szybciej), `param set SIM_SPEEDUP 2` (wolniej). Domyślnie ×4.
- W logu programu (okno PowerShell): `ZDJĘCIE` / `KLATKA` — kamera podaje zdjęcia według pozycji samolotu;
  `DECYZJA NADZORU: oba cele z wizji` (ok. 1,5 min); `misja v2` — nowy ogon misji wgrany do autopilota; `ZRZUT 1/2`;
  `LANDED`, `KONIEC: SUKCES`.
- Po locie otwiera się `map.html` przebiegu; raport z kryteriami: `etap2/runs/<data>_pokaz_I1/integration.md`.

## 2. Awaria na żywo: F5 (ok. 4 min)
```powershell
powershell -ExecutionPolicy Bypass -File etap3\demo\lot_na_zywo.ps1 -Lot F5
```
- `AWARIA WSTRZYKNIĘTA [detector_hang]` — proces wizji zawiesza się przy pierwszym zdjęciu.
- Po 5 s: `FAILSAFE VISION_HANG ... proces zabity` — nadzór wykrył brak heartbeatu i zabił proces wizji.
- `FAILSAFE DECYZJA: oba punkty zapasowe` — misja nie czeka, oba ładunki idą na punkty zapasowe, lądowanie na pasie.
- Inne awarie: `-Lot F1` (brak klatek), `F7` (brak namiotu), `F8` (brak obu celów), `F10` (niska bateria).

## 3. Odtwarzacz i wyniki (5 min): `etap3/results/pokaz.html`
- Tabela 7 lotów (I1, I2, F1, F5, F7, F8, F10), wszystkie kryteria spełnione.
- **Odtwarzacz:** wybór lotu, ▶ / pauza (spacja), prędkość ×1–×64, suwak czasu (przewijanie w obie strony), przyciski
  „przeszukiwanie / awaria / decyzja / zrzut / lądowanie”, klik w dzienniku = skok do chwili. Na mapie: ślad, zdjęcia
  (kolorowe = z detekcją), cele z wizji z kołem R95, cel Etapu 1, cel z `mission_input.yaml` (manekin 66 m dalej),
  punkty zapasowe, przewidywane uderzenia ładunków. Z prawej: ostatnia detekcja (kadr z ramką), cele, dziennik.
- **Oś czasu awarii:** awaria → wykrycie → decyzja → zrzut → lądowanie dla F1–F10.

## Gdy coś nie działa
- Okna MAVProxy się nie pokazały: lot i tak trwa (log w PowerShell); podgląd w odtwarzaczu `pokaz.html`.
- Lot na żywo zawiódł: pokaż ten sam lot w odtwarzaczu (zapis z 14.12) — dane są identyczne.
- Strona bez internetu: mapa bez podkładu (szare tło), ślad, cele i odtwarzanie działają.
- Odświeżenie strony po nowych lotach: `etap2/.venv/Scripts/python -m etap3.demo.make_pokaz`.
