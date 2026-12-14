# Trasa przeszukiwania dla stałopłata - porównanie wzorców

Strefa 242.4 × 118.7 m (oś wzdłuż kursu 107.0°). V = 14.0 m/s, H = 50.0 m AGL, R = 42.9 m (2R = 85.7 m), kadr 36.0 m wzdłuż × 22.5 m w poprzek trasy, odstęp pasów 18.0 m, zdjęcia 0.97 Hz (co 14.4 m). Do pokrycia liczą się tylko kadry z przechyleniem ≤ 10°. Prosta poza strefą: 60 m przed wejściem, 35 m za wyjściem; kadr skrajnych pasów 5.0 m poza krawędzią. Wszystkie wzorce używają tego samego zestawu pasów, różnią się kolejnością i zakrętami. Nakładki: etap2_sitl.yaml.

| miara | spirala od środka (racetrack) | pasy z przeskokiem (co drugi) | pasy kolejno (kosiarka) | pasy, optymalna kolejność (odniesienie) |
|---|---|---|---|---|
| pokrycie strefy [%] | 100.00 | 100.00 | 100.00 | 100.00 |
| maks. luka w pokryciu [m] | 0.0 | 0.0 | 0.0 | 0.0 |
| długość trasy [m] | 3676 | 3978 | 4095 | 3569 |
|   w tym proste (pasy) [m] | 2360 | 2360 | 2360 | 2360 |
|   w tym zakręty [m] | 1316 | 1617 | 1735 | 1209 |
| czas lotu [s] | 263 | 284 | 293 | 255 |
| liczba pasów | 7 | 7 | 7 | 7 |
| zakręty / w tym pętle łza-omega | 6 / 4 | 6 / 6 | 6 / 6 | 6 / 4 |
| zdjęcia razem / użyteczne | 256 / 164 | 277 / 160 | 285 / 162 | 248 / 164 |
| czas do pokrycia środka strefy [s] | 12 | 229 | 146 | 12 |
| czas do 50% pokrycia [s] | 133 | 104 | 144 | 122 |
| czas do 95% pokrycia [s] | 251 | 273 | 281 | 244 |
| zakręty nad strefą [m] | 0 | 0 | 0 | 0 |
| min. promień krzywizny [m] | 42.9 | 42.9 | 42.9 | 42.9 |


**spirala od środka (racetrack)** - kolejność offsetów pasów [m]: +0.0, +18.0, -18.0, +36.0, -36.0, +53.1, -53.1

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 18.0 | RLR | 386 | 289 | pętla (łza/omega) |
| 2 | 36.0 | RLR | 354 | 265 | pętla (łza/omega) |
| 3 | 54.0 | RLR | 317 | 237 | pętla (łza/omega) |
| 4 | 72.0 | RLR | 265 | 199 | pętla (łza/omega) |
| 5 | 89.1 | LSL | 180 | 160 | zawrót |
| 6 | 106.2 | LSL | 180 | 167 | zawrót |

**pasy z przeskokiem (co drugi)** - kolejność offsetów pasów [m]: -53.1, -18.0, +18.0, +53.1, +36.0, +0.0, -36.0

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 35.1 | RLR | 356 | 266 | pętla (łza/omega) |
| 2 | 36.0 | LRL | 354 | 265 | pętla (łza/omega) |
| 3 | 35.1 | RLR | 356 | 266 | pętla (łza/omega) |
| 4 | 17.1 | RLR | 388 | 290 | pętla (łza/omega) |
| 5 | 36.0 | LRL | 354 | 265 | pętla (łza/omega) |
| 6 | 36.0 | RLR | 354 | 265 | pętla (łza/omega) |

**pasy kolejno (kosiarka)** - kolejność offsetów pasów [m]: -53.1, -36.0, -18.0, +0.0, +18.0, +36.0, +53.1

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 17.1 | RLR | 388 | 290 | pętla (łza/omega) |
| 2 | 18.0 | LRL | 386 | 289 | pętla (łza/omega) |
| 3 | 18.0 | RLR | 386 | 289 | pętla (łza/omega) |
| 4 | 18.0 | LRL | 386 | 289 | pętla (łza/omega) |
| 5 | 18.0 | RLR | 386 | 289 | pętla (łza/omega) |
| 6 | 17.1 | LRL | 388 | 290 | pętla (łza/omega) |

**pasy, optymalna kolejność (odniesienie)** - kolejność offsetów pasów [m]: +0.0, +18.0, -53.1, +36.0, -36.0, +53.1, -18.0

| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 18.0 | RLR | 386 | 289 | pętla (łza/omega) |
| 2 | 71.1 | RLR | 269 | 201 | pętla (łza/omega) |
| 3 | 89.1 | LSL | 180 | 160 | zawrót |
| 4 | 72.0 | RLR | 265 | 199 | pętla (łza/omega) |
| 5 | 89.1 | LSL | 180 | 160 | zawrót |
| 6 | 71.1 | RLR | 269 | 201 | pętla (łza/omega) |
