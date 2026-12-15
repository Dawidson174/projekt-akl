# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: klatki uszkodzone (truncated) od 0 s

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 134 | 141 | 0 | 134 | 133 | 0 | 133 | 0 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.7 m, max 27.6 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 71 próbek co 1 s): CPU średnio 0% jednego rdzenia (p95 1%, maks. 1%), RSS średnio 565 MB (maks. 565 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | - | - | - | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 4.0 s (termin 3.9 s), do końca przeszukiwania ~10.6 s
- kody failsafe: NO_RESULT_BY_DEADLINE, FALLBACK_MANNEQUIN, FALLBACK_TENT
- brak wyniku wizji przed terminem decyzji
- manekin: brak wykrycia
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 1.3 m, 0.2 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 71 (koniec przeszukiwania 73), do końca ~10.6 s |
