# Kalibracja montażu kamery

Detekcje o conf >= 0.4 ze zdjęć zaakceptowanych przez filtr. Rozrzut = położenia detekcji jednej klasy wokół najgęstszego punktu (promień 15 m); `inl/all` - ile detekcji mieści się w 15 m; RMS - średni kwadratowy promień wokół średniej. GCP = punkt kontrolny (krzyż na drodze kołowania, `results/gcp_check.md`): RMS błędu bezwzględnego i długość średniego wektora błędu [m].

| Montaż | zdjecia2 manekin | zdjecia2 namiot | zdjecia3 manekin | zdjecia3 namiot | GCP RMS (bias) [m] |
|---|---|---|---|---|---|
| naiwny: rot0, bez offsetów | 1/7, 0.00 | 1/6, 0.00 | 1/4, 0.00 | 1/3, 0.00 | 18.51 (śr. 14.95) |
| nadir bez orientacji (gimbal_rot270, tylko yaw) | 4/7, 3.73 | 3/6, 1.12 | 4/4, 1.67 | 3/3, 1.10 | 11.38 (śr. 5.38) |
| rot270 bez offsetów, latency x1 | 4/7, 1.36 | 3/6, 0.51 | 4/4, 0.92 | 3/3, 1.19 | 10.10 (śr. 9.72) |
| kalibracja tylko z detekcji: rot270, roll_off=+13.5°, pitch_off=-2.0°, latency x0.5 | 7/7, 1.91 | 6/6, 0.99 | 4/4, 0.27 | 3/3, 0.55 | 4.11 (śr. 3.29) |
| **SKALIBROWANY** (detekcje + GCP): rot270, roll_off=+11.5°, pitch_off=-4.0°, latency x0.0 | 7/7, 2.31 | 6/6, 2.78 | 4/4, 0.42 | 3/3, 0.52 | 2.62 (śr. 1.05) |

## Najlepszy wynik dla każdego wariantu montażu

| wariant | score | roll_off | pitch_off | latency_scale |
|---|---|---|---|---|
| rot270 | 35.14 | +11.5 | -4.0 | 0.0 |
| gimbal_rot270 | 24.02 | +0.0 | +0.0 | 0.5 |
| rot180_mirror | 19.69 | +14.0 | -2.0 | 0.0 |
| rot0 | 18.03 | +14.0 | -12.0 | 0.5 |
| rot270_mirror | 17.35 | +10.0 | -8.0 | 0.0 |
| rot180 | 16.64 | +14.0 | +0.0 | 0.0 |
| rot90_mirror | 16.43 | +14.0 | -6.0 | 0.0 |
| rot0_mirror | 15.02 | +14.0 | -12.0 | 0.0 |
| rot90 | 7.29 | +14.0 | -8.0 | 0.0 |
| gimbal_rot180 | 5.34 | +0.0 | +0.0 | 1.0 |
| gimbal_rot0 | 4.88 | +0.0 | +0.0 | 1.0 |
| gimbal_rot90 | 3.54 | +0.0 | +0.0 | 0.0 |

## Walidacja krzyżowa (kalibracja na jednym przelocie, ocena na drugim)

| kalibracja na | wynik | rozrzut detekcji na drugim przelocie (manekin / namiot) | GCP drugiego przelotu RMS [m] |
|---|---|---|---|
| zdjecia2 | rot270, roll_off=+12.5°, pitch_off=-3.0°, latency x0.0 | zdjecia3: 4/4, 0.31 m / 3/3, 0.51 m | 4.29 |
| zdjecia3 | rot270, roll_off=+9.0°, pitch_off=-6.0°, latency x0.0 | zdjecia2: 7/7, 4.88 m / 6/6, 5.64 m | 3.62 |
