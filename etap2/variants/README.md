# Warianty konfiguracji (nakładki na `config.yaml`)

Nakładka zawiera tylko zmienione klucze; `run_mission.sh ... --overlay etap2/variants/<plik>.yaml` (można powtórzyć,
scalane w podanej kolejności) przekazuje ją do `sitl_launch` i `mission_runner`. Pełna użyta konfiguracja i lista
nakładek są zapisywane w `runs/<przebieg>/run_meta.json`, więc raport odtwarza przebieg bez nakładki.

Pokrycie strefy (pkt 3 poprawek, porównanie w `docs/opis_etap2.md`, rozdz. 9.4, i `results/COVERAGE_VARIANTS.md`).
Nakładki `cov_*` zmieniały konfigurację sprzed pkt 3 (commit `d62b88f`). Wybrany wariant A+C+D jest teraz w
`config.yaml` (`search.edge_margin_m 5.0`, `search.turn_margin_entry_m 60.0`) i w `sitl/plane_params.parm`
(`NAVL1_DAMPING 0.85`). Nakładki zostają jako zapis przebiegów; `run_meta.json` każdego przebiegu zawiera pełną
konfigurację, której użyto.

| plik | zmiana |
|---|---|
| `cov_a_krawedz5.yaml` | kadr skrajnych pasów 5 m poza długą krawędzią (w luzie ostatniego odstępu, bez dodatkowego pasa) |
| `cov_b_petle20.yaml` | pętle (odstęp pasów < 2R) planowane przy 20° zamiast 25° (R 54,9 zamiast 42,9 m) |
| `cov_c_l1tlumienie.yaml` | `NAVL1_DAMPING` 0,75 → 0,85 (mniejsze przeregulowanie przy wyjściu z pętli) |
| `cov_d_wejscie60.yaml` | prosta przed wejściem nad strefę 60 m zamiast 35 m (tylko po stronie wejścia) |
