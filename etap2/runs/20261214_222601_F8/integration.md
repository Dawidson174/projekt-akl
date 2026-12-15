# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak wykrycia klas: mannequin, tent

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 135 | 140 | 0 | 0 | 135 | 122 | 13 | 0 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.7 m, max 29.8 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 71 próbek co 1 s): CPU średnio 145% jednego rdzenia (p95 361%, maks. 415%), RSS średnio 577 MB (maks. 599 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | - | - | - | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 4.0 s (termin 4.0 s), do końca przeszukiwania ~10.5 s
- kody failsafe: NO_RESULT_BY_DEADLINE, FALLBACK_MANNEQUIN, FALLBACK_TENT
- brak wyniku wizji przed terminem decyzji
- manekin: brak wykrycia
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 1.4 m, 0.1 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 71 (koniec przeszukiwania 73), do końca ~10.5 s |
