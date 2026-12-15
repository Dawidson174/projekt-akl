# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: awaria procesu detekcji (exit) od 0 s

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 124 | 135 | 0 | 0 | 0 | 0 | 0 | 0 | 91 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.6 m, max 29.2 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 1 próbek co 1 s): CPU średnio 0% jednego rdzenia (p95 0%, maks. 0%), RSS średnio 564 MB (maks. 564 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | - | - | - | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 0.0 s (termin 4.0 s), do końca przeszukiwania ~26.2 s
- kody failsafe: VISION_CRASH, NO_RESULT_BY_DEADLINE, FALLBACK_MANNEQUIN, FALLBACK_TENT
- wizja niesprawna od t=1797295560.7: proces wizji nie działa (exitcode=1, błąd: None)
- brak wyniku wizji przed terminem decyzji
- manekin: brak wykrycia
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.2 m, 0.1 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 70 (koniec przeszukiwania 73), do końca ~26.2 s |
