# Pokrycie strefy: warianty (pkt 3 poprawek Etapu 2)

Wygenerowane: `python -m etap2.coverage_table runs/...` (liczby z plików przebiegów: `report_summary.json`,
`coverage_diag.json`, `run_meta.json`, `mission_v1.json`). Scenariusz 01 (`mission_input.yaml`), ArduPlane SITL,
`--speedup 4`, bez wiatru. Kryteria pkt 3 (`config.yaml: criteria`, ustalone przed lotami): pokrycie ze śladu ≥ 99%,
czas przeszukiwania ≤ 283,5 s × 1,2 = 340,2 s. Kolumna „misja”: kryteria misji z raportu (start, zwolnienia,
przewidywany błąd trafienia, lądowanie, rozbrojenie). Opis i wybór wariantu: `docs/opis_etap2.md`, rozdz. 9.4.

| przebieg | nakładki | pasy (nakładanie poprz.) | trasa planu [m] | R pętli [m] | zapas krawędzi / prosta wejścia [m] | NAVL1_DAMPING w autopilocie | pokrycie [%] | dziury [m²]: brzeg długi / krótki / środek | czas przeszukiwania [s] (Δ) | odchyłka w pętlach śr./maks. [m] | odchyłka nad strefą 95% / maks. [m] | ślad nad strefą z przechyleniem > 10° [%] | misja | kryteria pkt 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `20261203_191718_01_dane_wejsciowe` | (config.yaml) | 7 (20%) | 3494 | 42.9 | 0.0 / 35 | 0.75 | **96.70** | 951: 554 / 228 / 169 | 283.5 (+0.0%) | 18.4 / 43.2 | 7.2 / 13.5 | 6.0 | OK (SUKCES) | ❌ |
| `20261203_191413_lot10_misja_nakladanie30` | (config.yaml) | 9 (30%) | 4472 | 42.9 | 0.0 / 35 | 0.75 | **97.40** | 748: 380 / 300 / 68 | 361.0 (+27.3%) | 18.0 / 42.6 | 6.9 / 14.1 | 5.1 | OK (SUKCES) | ❌ |
| `20261204_070414_cov_A_krawedz5` | cov_a_krawedz5.yaml | 7 (20%) | 3484 | 42.9 | 5.0 / 35 | 0.75 | **98.58** | 408: 9 / 225 / 174 | 282.5 (-0.4%) | 18.3 / 42.3 | 6.9 / 13.3 | 6.1 | OK (SUKCES) | ❌ |
| `20261204_070636_cov_AB_petle20` | cov_a_krawedz5.yaml, cov_b_petle20.yaml | 7 (20%) | 3854 | 54.9 | 5.0 / 35 | 0.75 | **97.37** | 758: 18 / 446 / 294 | 302.5 (+6.7%) | 13.7 / 28.1 | 7.8 / 14.3 | 5.0 | OK (SUKCES) | ❌ |
| `20261204_070900_cov_AC_l1tlum` | cov_a_krawedz5.yaml, cov_c_l1tlumienie.yaml | 7 (20%) | 3484 | 42.9 | 5.0 / 35 | 0.85 | **99.41** | 170: 0 / 163 / 7 | 281.5 (-0.7%) | 18.2 / 41.4 | 6.4 / 13.4 | 3.8 | OK (SUKCES) | ✅ |
| `20261204_071118_cov_AD_wejscie60` | cov_a_krawedz5.yaml, cov_d_wejscie60.yaml | 7 (20%) | 3676 | 42.9 | 5.0 / 60 | 0.75 | **99.66** | 98: 58 / 25 / 15 | 296.5 (+4.6%) | 18.7 / 44.5 | 2.5 / 5.3 | 1.2 | OK (SUKCES) | ✅ |
| `20261204_071450_cov_ACD_1` | cov_a_krawedz5.yaml, cov_c_l1tlumienie.yaml, cov_d_wejscie60.yaml | 7 (20%) | 3676 | 42.9 | 5.0 / 60 | 0.85 | **100.00** | 0: 0 / 0 / 0 | 296.5 (+4.6%) | 18.6 / 43.4 | 1.9 / 4.4 | 0.3 | OK (SUKCES) | ✅ |
| `20261204_071712_cov_ACD_2` | cov_a_krawedz5.yaml, cov_c_l1tlumienie.yaml, cov_d_wejscie60.yaml | 7 (20%) | 3676 | 42.9 | 5.0 / 60 | 0.85 | **100.00** | 0: 0 / 0 / 0 | 296.5 (+4.6%) | 18.6 / 43.4 | 1.9 / 4.4 | 0.3 | OK (SUKCES) | ✅ |
| `20261204_072111_cov_konfiguracja_koncowa` | (config.yaml) | 7 (20%) | 3676 | 42.9 | 5.0 / 60 | 0.85 | **100.00** | 0: 0 / 0 / 0 | 296.5 (+4.6%) | 18.6 / 43.4 | 1.9 / 4.4 | 0.3 | OK (SUKCES) | ✅ |
