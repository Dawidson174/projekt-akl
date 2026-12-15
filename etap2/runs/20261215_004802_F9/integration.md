# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: F9: niewiarygodne dane (max_r95_m = 2 m)

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 135 | 140 | 0 | 0 | 135 | 123 | 12 | 9 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.7 m, max 29.8 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 71 próbek co 1 s): CPU średnio 137% jednego rdzenia (p95 379%, maks. 642%), RSS średnio 578 MB (maks. 601 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | fallback | 52.2388013, 16.2350238 (R95 5.5 m, 3 obs.) | 0.7 m | 65.3 m | 66.0 m |
| namiot | fallback | 52.2386834, 16.2342983 (R95 5.0 m, 6 obs.) | 0.1 m | 0.1 m | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 4.0 s (termin 4.0 s), do końca przeszukiwania ~10.6 s
- kody failsafe: FALLBACK_MANNEQUIN, FALLBACK_TENT
- manekin: niewiarygodny (R95 5.5 m > 2.0 m)
- namiot: niewiarygodny (R95 5.0 m > 2.0 m)

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.3 m, 0.4 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 71 (koniec przeszukiwania 73), do końca ~10.6 s |
