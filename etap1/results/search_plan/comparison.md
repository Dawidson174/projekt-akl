# Trasa przeszukiwania dla stałopłata - porównanie wzorców

Strefa 242.4 × 118.7 m (oś wzdłuż kursu 107.0°). V = 14.0 m/s, H = 50.0 m AGL, R = 34.6 m (2R = 69.2 m), kadr 36.0 m wzdłuż × 22.5 m w poprzek trasy, odstęp pasów 18.0 m, zdjęcia 0.97 Hz (co 14.4 m). Do pokrycia liczą się tylko kadry z przechyleniem ≤ 10°. Wszystkie wzorce używają tego samego zestawu pasów, różnią się kolejnością i zakrętami.

| miara | spirala od środka (racetrack) | pasy z przeskokiem (co drugi) | pasy kolejno (kosiarka) | pasy, optymalna kolejność (odniesienie) |
|---|---|---|---|---|
| pokrycie strefy [%] | 100.00 | 100.00 | 100.00 | 100.00 |
| maks. luka w pokryciu [m] | 0.0 | 0.0 | 0.0 | 0.0 |
| długość trasy [m] | 2819 | 3126 | 3242 | 2703 |
|   w tym proste (pasy) [m] | 1835 | 1835 | 1835 | 1835 |
|   w tym zakręty [m] | 984 | 1290 | 1406 | 867 |
| czas lotu [s] | 201 | 223 | 232 | 193 |
| liczba pasów | 7 | 7 | 7 | 7 |
| zakręty / w tym pętle łza-omega | 6 / 3 | 6 / 6 | 6 / 6 | 6 / 3 |
| zdjęcia razem / użyteczne | 196 / 122 | 218 / 122 | 226 / 122 | 188 / 124 |
| czas do pokrycia środka strefy [s] | 8 | 180 | 115 | 183 |
| czas do 50% pokrycia [s] | 101 | 78 | 112 | 69 |
| czas do 95% pokrycia [s] | 191 | 207 | 221 | 184 |
| zakręty nad strefą [m] | 0 | 0 | 0 | 0 |
| min. promień krzywizny [m] | 34.6 | 34.6 | 34.6 | 34.6 |


**spirala od środka (racetrack)** - kolejność offsetów pasów [m]: +0.0, +18.0, -18.0, +36.0, -36.0, +48.1, -48.1

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 18.0 | RLR | 384 | 232 | pętla (łza/omega) |
| 2 | 36.0 | RLR | 342 | 207 | pętla (łza/omega) |
| 3 | 54.0 | RLR | 289 | 174 | pętla (łza/omega) |
| 4 | 72.0 | LSL | 180 | 112 | zawrót |
| 5 | 84.1 | LSL | 180 | 124 | zawrót |
| 6 | 96.2 | LSL | 180 | 136 | zawrót |

**pasy z przeskokiem (co drugi)** - kolejność offsetów pasów [m]: -48.1, -18.0, +18.0, +48.1, +36.0, +0.0, -36.0

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 30.1 | RLR | 357 | 215 | pętla (łza/omega) |
| 2 | 36.0 | LRL | 342 | 207 | pętla (łza/omega) |
| 3 | 30.1 | RLR | 357 | 215 | pętla (łza/omega) |
| 4 | 12.1 | RLR | 396 | 239 | pętla (łza/omega) |
| 5 | 36.0 | LRL | 342 | 207 | pętla (łza/omega) |
| 6 | 36.0 | RLR | 342 | 207 | pętla (łza/omega) |

**pasy kolejno (kosiarka)** - kolejność offsetów pasów [m]: -48.1, -36.0, -18.0, +0.0, +18.0, +36.0, +48.1

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 12.1 | RLR | 396 | 239 | pętla (łza/omega) |
| 2 | 18.0 | LRL | 384 | 232 | pętla (łza/omega) |
| 3 | 18.0 | RLR | 384 | 232 | pętla (łza/omega) |
| 4 | 18.0 | LRL | 384 | 232 | pętla (łza/omega) |
| 5 | 18.0 | RLR | 384 | 232 | pętla (łza/omega) |
| 6 | 12.1 | LRL | 396 | 239 | pętla (łza/omega) |

**pasy, optymalna kolejność (odniesienie)** - kolejność offsetów pasów [m]: -18.0, +48.1, -36.0, +36.0, -48.1, +18.0, +0.0

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 66.1 | LRL | 229 | 138 | pętla (łza/omega) |
| 2 | 84.1 | RSR | 180 | 124 | zawrót |
| 3 | 72.0 | RSR | 180 | 112 | zawrót |
| 4 | 84.1 | RSR | 180 | 124 | zawrót |
| 5 | 66.1 | LRL | 229 | 138 | pętla (łza/omega) |
| 6 | 18.0 | LRL | 384 | 232 | pętla (łza/omega) |
