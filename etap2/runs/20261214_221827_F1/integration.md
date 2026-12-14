# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak klatek od 0 s

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 275 | 0 | 0 | 0 | 0 | 0 | 0 |

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | - | - | - | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 4.0 s (termin 4.0 s), do końca przeszukiwania ~10.4 s
- kody failsafe: CAMERA_NO_FRAMES, NO_RESULT_BY_DEADLINE, FALLBACK_MANNEQUIN, FALLBACK_TENT
- brak wyniku wizji przed terminem decyzji
- manekin: brak wykrycia
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.8 m, 1.1 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 71 (koniec przeszukiwania 73), do końca ~10.4 s |
