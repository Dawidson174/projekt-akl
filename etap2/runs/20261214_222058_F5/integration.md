# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: zawieszenie detekcji od 0 s

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 124 | 136 | 0 | 0 | 0 | 0 | 0 | 0 | 91 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.6 m, max 29.9 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 6 próbek co 1 s): CPU średnio 0% jednego rdzenia (p95 1%, maks. 1%), RSS średnio 565 MB (maks. 566 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | - | - | - | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 0.0 s (termin 4.0 s), do końca przeszukiwania ~25.9 s
- kody failsafe: VISION_HANG, NO_RESULT_BY_DEADLINE, FALLBACK_MANNEQUIN, FALLBACK_TENT
- wizja niesprawna od t=1797286890.8: heartbeat procesu wizji nieświeży 5.0 s (> 5.0 s) - zawieszenie detekcji; proces zabity (terminate, exitcode=-15)
- brak wyniku wizji przed terminem decyzji
- manekin: brak wykrycia
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.3 m, 0.0 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 70 (koniec przeszukiwania 73), do końca ~25.9 s |
