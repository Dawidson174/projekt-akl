# Lot zintegrowany: zdjecia2

Wstrzyknięte awarie: brak

## Klatki

| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |
|---|---|---|---|---|---|---|---|---|
| 125 | 135 | 0 | 0 | 125 | 113 | 12 | 9 | 0 |

Odległość pozycji zdjęcia od samolotu w SITL: mediana 4.5 m, max 29.7 m (z 276 zdjęć przelotu).

## Cele

| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | Etap 1 vs mission_input |
|---|---|---|---|---|---|
| manekin | vision | 52.2388039, 16.2350235 (R95 5.5 m, 3 obs.) | 0.5 m | 65.5 m | 66.0 m |
| namiot | vision | 52.2386834, 16.2342983 (R95 5.0 m, 6 obs.) | 0.1 m | 0.1 m | 0.0 m |

## Decyzja nadzoru

- czekanie na wynik 0.0 s (termin 4.0 s), do końca przeszukiwania ~26.0 s
- kody failsafe: -
- manekin: wiarygodny (pewność 0.79, R95 5.5 m, obserwacje 3)
- namiot: wiarygodny (pewność 0.90, R95 5.0 m, obserwacje 6)

## Kryteria (etap3/config.yaml, ustalone przed lotami)

| kryterium | wynik | szczegóły |
|---|---|---|
| misja zakończona sukcesem (kod 0) | ✅ | kod 0 |
| oba cele z wizji | ✅ | {'mannequin': 'vision', 'tent': 'vision'} |
| manekin: cel z wizji <= R95 + 2 m od Etapu 1 | ✅ | 0.5 m (limit 7.5 m) |
| namiot: cel z wizji <= R95 + 2 m od Etapu 1 | ✅ | 0.1 m (limit 7.0 m) |
| przewidywany błąd trafienia <= 5 m | ✅ | 0.5 m, 1.5 m |
| decyzja przed końcem przeszukiwania | ✅ | punkt misji 70 (koniec przeszukiwania 73), do końca ~26.0 s |
