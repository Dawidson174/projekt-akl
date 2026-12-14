# Weryfikacja wysokości AGL

Wysokość terenu z NMT GUGiK (siatka 25 m, interpolacja dwuliniowa) vs. niezależne oszacowania z rozmiaru obiektów w pikselach. Do analizy biorę tylko detekcje o conf >= 0.5, których ramka nie dotyka krawędzi kadru (pełny obiekt).


## zdjecia2

- mediana alt_msl (wszystkie zdjęcia): 139.74 m, teren NMT pod samolotem: 90.05 m, AGL (NMT) mediana 49.53 m (min 43.8, max 97.0); nominalnie 50 m.

- `alt_rel_m` (względem home): mediana 0.33 m - nie nadaje się jako AGL (home ustawiony w powietrzu).

- `height_above_terrain_m` z autopilota: mediana 139.6 m (= alt_msl, bo terrain_height_m=0 - brak danych terenu w autopilocie).

- namiot: 7 detekcji, rozmiar w px (mediana) 85.3, rozmiar fizyczny przy AGL z NMT: mediana 2.96 m (IQR 2.79-3.03); oczekiwane 2-3 m.

- manekin: 13 detekcji, rozmiar w px (mediana) 69.9, rozmiar fizyczny przy AGL z NMT: mediana 1.75 m (IQR 1.70-1.83); oczekiwane 1.8 m.


## zdjecia3

- mediana alt_msl (wszystkie zdjęcia): 139.51 m, teren NMT pod samolotem: 90.24 m, AGL (NMT) mediana 49.16 m (min 46.0, max 53.2); nominalnie 50 m.

- `alt_rel_m` (względem home): mediana 0.24 m - nie nadaje się jako AGL (home ustawiony w powietrzu).

- `height_above_terrain_m` z autopilota: mediana 139.5 m (= alt_msl, bo terrain_height_m=0 - brak danych terenu w autopilocie).

- namiot: 1 detekcji, rozmiar w px (mediana) 143.3, rozmiar fizyczny przy AGL z NMT: mediana 2.66 m (IQR 2.66-2.66); oczekiwane 2-3 m.

- manekin: 3 detekcji, rozmiar w px (mediana) 97.5, rozmiar fizyczny przy AGL z NMT: mediana 1.87 m (IQR 1.82-1.88); oczekiwane 1.8 m.


## AGL z przesunięcia obiektów między kolejnymi zdjęciami (niezależnie od NMT)

(a) wzór uproszczony AGL = Δs·f/Δp (kamera w nadirze): 13 par, mediana 55.2 m (IQR 53.9–59.0) vs NMT 49.7 m. Obciążony w górę: przesunięcie w px maleje w poprzek kadru (np. 632→559→471 px dla trzech kolejnych par), bo kamera jest pochylona.

(b) pełny model geometrii (skalibrowany montaż): skala AGL, przy której położenia obiektu z dwóch kolejnych zdjęć się pokrywają: **s = 1.040** (95% bootstrap 1.005–1.070) → AGL ≈ 51.7 m vs NMT 49.7 m.


## Wysokość terenu z rozmiaru namiotu (niezależnie od NMT)

Regresja 1/s = alt_msl/K - T/K na 8 detekcjach namiotu (alt_msl 137.7-186.6 m): **T = 76.1 m n.p.m.** (95% bootstrap 68.2-81.8 m), rozmiar namiotu K/f = 3.47 m. NMT pod namiotem: 90.0 m n.p.m.

Różnica NMT - oszacowanie z obrazu: +13.9 m. Na wysokości przelotu (~137.9 m n.p.m.) daje to AGL 61.8 m (obraz) vs 47.8 m (NMT).


Uwaga: rozmiar w px zależy też od pochylenia kamery (odległość skośna rośnie o 1/cos(kąta) - przy 15-20° to 3-6%) i od orientacji namiotu względem kadru - dlatego to weryfikacja, a nie źródło wysokości.
