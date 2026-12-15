# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 20 | 22 | 0 | 0 | 20 | 19 | 1 | 2 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.0 m, max 27.3 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 10 próbek co 1 s): CPU średnio 208% jednego rdzenia (p95 525%, maks. 589%), RSS średnio 579 MB (maks. 593 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | - | 52.2387992, 16.2350067 (R95 6.0 m, 2 obs.) | 1.1 m | 66.2 m | 66.0 m |
| namiot | - | - | - | - | 0.0 m |

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| przerwanie misji przez failsafe i lądowanie na pasie (kod 2) | ✅ | kod 2, stan LANDED, failsafe: battery_low |
| oba cele z wizji | — | nie dotyczy: misja przerwana przed zrzutem |
| przewidywany błąd trafienia | — | nie dotyczy: misja przerwana przed zrzutem |
| decyzja przed końcem przeszukiwania | — | nie dotyczy: misja przerwana przed zrzutem |
