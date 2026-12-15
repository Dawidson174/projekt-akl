# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak wykrycia klas: tent

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 135 | 140 | 0 | 0 | 135 | 122 | 13 | 5 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.7 m, max 29.8 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 71 próbek co 1 s): CPU średnio 157% jednego rdzenia (p95 430%, maks. 542%), RSS średnio 584 MB (maks. 609 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | vision | 52.2388072, 16.2350327 (R95 5.1 m, 5 obs.) | 1.0 m | 65.1 m | 66.0 m |
| namiot | fallback | - | - | - | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 4.0 s (termin 4.0 s), do końca przeszukiwania ~10.5 s
- kody failsafe: FALLBACK_TENT
- manekin: wiarygodny (pewność 0.82, R95 5.1 m, obserwacje 5)
- namiot: brak wykrycia

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | — | nie dotyczy: przebieg z wstrzykniętą awarią |
| manekin: cel z wizji <= R95 + 2 m od Etapu 1 | ✅ | 1.0 m (limit 7.1 m) |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.9 m, 0.3 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 71 (koniec przeszukiwania 73), do końca ~10.5 s |
