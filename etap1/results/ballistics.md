# Model ruchu ładunku - raport

Parametry (config.yaml): m = 0.5 kg, Cd = 0.47, A = 0.0079 m² (k = ρCdA/2m = 0.00446 1/m, prędkość graniczna 46.9 m/s), ρ = 1.2 kg/m³, opóźnienie zwolnienia 0.2 s, wiatr (0.0, 0.0) m/s, RK4 dt = 0.001 s, wysokość zrzutu 50.0 m AGL.

## Zasięg i czas spadania

Zasięg liczony od punktu KOMENDY zwolnienia (z opóźnieniem mechanizmu) do uderzenia.

| V [m/s] | t spadania [s] | zasięg z oporem [m] | t próżnia [s] | zasięg próżnia [m] | próżnia + opóźnienie [m] | różnica opór vs próżnia+opóźn. [m] | V uderzenia [m/s] |
|---|---|---|---|---|---|---|---|
| 12 | 3.345 | 38.11 | 3.193 | 38.32 | 40.72 | -2.61 | 29.3 |
| 14 | 3.353 | 44.15 | 3.193 | 44.71 | 47.51 | -3.36 | 29.6 |
| 16 | 3.362 | 50.09 | 3.193 | 51.09 | 54.29 | -4.20 | 30.0 |
| 18 | 3.371 | 55.94 | 3.193 | 57.48 | 61.08 | -5.13 | 30.4 |
| 20 | 3.381 | 61.71 | 3.193 | 63.87 | 67.87 | -6.16 | 30.8 |

## Wrażliwość (V = 14.0 m/s, H = 50.0 m; przesunięcie punktu uderzenia przy niezmienionym punkcie zwolnienia)

| zaburzenie | Δ wzdłuż kursu [m] | Δ w bok [m] | chybienie [m] | t spadania [s] |
|---|---|---|---|---|
| prędkość -1 m/s | -3.01 | +0.00 | 3.01 | 3.349 |
| prędkość +1 m/s | +2.98 | +0.00 | 2.98 | 3.358 |
| wysokość -5 m | -1.92 | +0.00 | 1.92 | 3.169 |
| wysokość +5 m | +1.80 | +0.00 | 1.80 | 3.530 |
| Cd x0.5 | +1.63 | +0.00 | 1.63 | 3.274 |
| Cd x2 | -2.99 | +0.00 | 2.99 | 3.506 |
| masa x0.5 | -2.99 | +0.00 | 2.99 | 3.506 |
| opóźnienie +0.1 s | +1.40 | +0.00 | 1.40 | 3.353 |
| wiatr czołowy 5 m/s | -3.19 | +0.00 | 3.19 | 3.376 |
| wiatr w plecy 5 m/s | +2.39 | +0.00 | 2.39 | 3.333 |
| wiatr boczny 5 m/s (z lewej) | -0.14 | +2.07 | 2.07 | 3.357 |

## Wrażliwość na parametry ładunku (zasięg przy V = 14 m/s)

| wariant ładunku | k [1/m] | zasięg [m] | t [s] |
|---|---|---|---|
| kula 0.5 kg fi 10 cm (domyślny) | 0.00446 | 44.15 | 3.353 |
| butelka 0.5 l (0.55 kg, Cd 0.8, A 0.0050) | 0.00436 | 44.21 | 3.350 |
| woreczek 0.2 kg (Cd 1.0, A 0.02) | 0.06000 | 22.70 | 4.976 |
| próżnia (Cd = 0) | 0.00000 | 47.51 | 3.193 |

![tory](ballistics.png)
