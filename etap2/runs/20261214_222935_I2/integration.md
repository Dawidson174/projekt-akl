# Lot zintegrowany: zdjecia3

Wstrzyknięte awarie: brak

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 117 | 142 | 0 | 0 | 117 | 116 | 1 | 5 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.2 m, max 29.9 m (z 226 zdjęć przelotu).

Proces wizji w locie (SEARCH, 67 próbek co 1 s): CPU średnio 150% jednego rdzenia (p95 397%, maks. 675%), RSS średnio 578 MB (maks. 603 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | vision | 52.2385140, 16.2343883 (R95 5.2 m, 3 obs.) | 0.1 m | 98.8 m | 98.9 m |
| namiot | vision | 52.2387233, 16.2346400 (R95 5.7 m, 2 obs.) | 0.3 m | 23.6 m | 23.8 m |

## Decyzja nadzoru

- czekanie na wynik 0.0 s (termin 4.1 s), do końca przeszukiwania ~26.2 s
- kody failsafe: -
- manekin: wiarygodny (pewność 0.83, R95 5.2 m, obserwacje 3)
- namiot: wiarygodny (pewność 0.86, R95 5.7 m, obserwacje 2)

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | ✅ | {'mannequin': 'vision', 'tent': 'vision'} |
| manekin: cel z wizji <= R95 + 2 m od Etapu 1 | ✅ | 0.1 m (limit 7.2 m) |
| namiot: cel z wizji <= R95 + 2 m od Etapu 1 | ✅ | 0.3 m (limit 7.7 m) |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.4 m, 0.8 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 70 (koniec przeszukiwania 73), do końca ~26.2 s |
