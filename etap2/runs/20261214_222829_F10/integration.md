# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 20 | 21 | 0 | 0 | 20 | 18 | 2 | 2 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 3.6 m, max 27.8 m (z 276 zdjęć przelotu).

Proces wizji w locie (SEARCH, 29 próbek co 1 s): CPU średnio 54% jednego rdzenia (p95 308%, maks. 381%), RSS średnio 573 MB (maks. 608 MB).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | - | 52.2387959, 16.2350081 (R95 5.9 m, 2 obs.) | 1.3 m | 65.9 m | 66.0 m |
| namiot | - | - | - | - | 0.0 m |

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ❌ NIESPEŁNIONE | kod 2 |
| oba cele z wizji | ❌ NIESPEŁNIONE | brak decyzji |
| manekin: cel z wizji <= R95 + 2 m od Etapu 1 | ❌ NIESPEŁNIONE | cel nie pochodzi z wizji |
| namiot: cel z wizji <= R95 + 2 m od Etapu 1 | ❌ NIESPEŁNIONE | cel nie pochodzi z wizji |
| przewidywany błąd trafienia <= 5 m | ❌ NIESPEŁNIONE | zwolnień 0 < 2 |
| decyzja przed końcem przeszukiwania | ❌ NIESPEŁNIONE | brak decyzji |
