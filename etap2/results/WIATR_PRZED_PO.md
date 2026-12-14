# Wiatr: wyniki przed i po poprawkach (pkt 4)

Wygenerowane: `python -m etap2.wind_table` z plików przebiegów. Przed: łuki R = 42,9 m niezależnie od wiatru. Po: `platform.plan_wind_turns` (R = (V+w)²/(g·tan 25°)). Trzymanie samolotu na osi do uzbrojenia (`sitl.wind.hold_until_arm`) obejmuje wszystkie loty „po” oraz loty „przed” 10-12; lot „przed” 13 był bez niego. ❌ = kryterium niespełnione.

| scenariusz | wiatr | | start: odchyłka śr. (maks.) [°], kryt. śr. ±10 | przewidywany błąd zrzutu 1 / 2 [m], kryt. ≤ 5 | pokrycie [%], kryt. ≥ 99 | czas przeszukiwania [s], kryt. ≤ 340.2 | trasa przeszukiwania [m] (R łuków) | czas misji [s] | przebieg |
|---|---|---|---|---|---|---|---|---|---|
| mission_input |  | przed | -0.0 (0.1) | 0.59 / 0.76 | 100.00 | 296.5 | 3676 (42.9 m) | 510 | `20261204_072111_cov_konfiguracja_koncowa` |
|  | 0 | po | +0.0 (0.2) | 0.98 / 0.89 | 100.00 | 296.5 (-0%) | 3676 (42.9 m) | 509 | `20261207_081533_01_dane_wejsciowe` |
| 10_wiatr_boczny_4ms |  | przed | +1.6 (2.7) | 0.90 / 1.00 | 96.89 ❌ | 318.0 | 3676 (42.9 m) | 577 | `20261207_071502_10_wiatr_boczny_4ms` |
|  | 4 m/s z 191.5° | po | +1.6 (3.3) | 0.36 / 0.31 | 100.00 | 408.1 (+28%) ❌ | 5143 (70.9 m) | 692 | `20261207_080732_10_wiatr_boczny_4ms` |
| 11_wiatr_czolowy_4ms |  | przed | -0.1 (0.3) | 0.56 / 1.01 | 93.26 ❌ | 322.5 | 3676 (42.9 m) | 578 | `20261207_071715_11_wiatr_czolowy_4ms` |
|  | 4 m/s z 101.5° | po | -0.1 (0.3) | 0.34 / 0.32 | 99.98 | 418.6 (+30%) ❌ | 5143 (70.9 m) | 703 | `20261207_081008_11_wiatr_czolowy_4ms` |
| 12_wiatr_w_plecy_4ms |  | przed | +0.0 (0.4) | 0.56 / 1.04 | 93.32 ❌ | 334.4 | 3676 (42.9 m) | 647 | `20261207_071928_12_wiatr_w_plecy_4ms` |
|  | 4 m/s z 281.5° | po | +0.0 (0.4) | 1.23 / 0.13 | 99.97 | 419.8 (+26%) ❌ | 5143 (70.9 m) | 744 | `20261207_081247_12_wiatr_w_plecy_4ms` |
| 13_wiatr_7ms_45st |  | przed | +10.1 (11.1) ❌ | 9.03 / 0.85 ❌ | 81.83 ❌ | 412.6 ❌ | 3676 (42.9 m) | 774 | `20261204_115746_13_wiatr_7ms_45st` |
|  | 7 m/s z 326.5° | po | +1.3 (6.8) | 1.00 / 0.29 | 100.00 | 599.6 (+45%) ❌ | 6437 (96.4 m) | 1003 | `20261207_080344_13_wiatr_7ms_45st` |
