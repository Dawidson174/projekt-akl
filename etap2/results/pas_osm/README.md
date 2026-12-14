# Pas startowy do `mission_input.yaml`: OpenStreetMap + ortofotomapa GUGiK (tymczasowo)

Narożników pasa od prowadzącego brak, więc wyznaczono je z danych publicznych dla lotniska
Kąkolewo (EPPG). **Do zastąpienia danymi od prowadzącego** (wystarczy podmienić `runway` w `mission_input.yaml`).
Wybrany wariant B, decyzja z 2026-12-03.

## Źródła

| źródło | co dało |
|---|---|
| OpenStreetMap, Overpass API (`overpass-api.de`, stan bazy 2026-12-03T11:23Z), zapytanie `aeroway=runway` i warianty `disused:/abandoned:/was:/area:aeroway` w promieniu 4 km od 52.235 N 16.241 E. Plik: `osm_overpass_EPPG.json`; dane © OpenStreetMap contributors, ODbL | jeden pas, zapisany trzema obiektami (tabela niżej) |
| Ortofotomapa GUGiK, WMS `PZGIK/ORTO/WMS/HighResolution` (EPSG:2180) i `StandardResolution` (EPSG:3857, podkład mapy HTML) | weryfikacja krawędzi i końców nawierzchni, progi (poprzeczne pasy, oznaczenia 10L i 28R), znaki brzegowe pasa trawiastego |
| Rejestr lotnisk cywilnych ULC (stan na 7.09.2026), poz. 63: Kąkolewo EPPG, nawierzchnia sztuczna, ARP 52°14'06,33"N 16°14'27,51"E, kod referencyjny 2A | ARP leży 1,3 m od środka wariantu B; cyfra kodu 2 oznacza referencyjną długość pola 800–1200 m |
| airportroutes.com (agregator, nieoficjalny) | 2 pasy, najdłuższy 1190 m |

Obiekty OSM:

| way | tagi | geometria |
|---|---|---|
| 191827720 | `aeroway=runway, ref=10/28, surface=asphalt, width=30, length=2250` | oś 2289,2 m, kurs 286,1°, węzły do 1,7 m od prostej |
| 1214398086 | `area:aeroway=runway, ref=10/28` | obrys 1929 × ~30 m (bez zachodniego progu przesuniętego) |
| 839820213 | `area:aeroway=runway, runway=displaced_threshold` | 372 × 30 m na zachodnim końcu |

## Pomiary na ortofoto (`pomiary_ortofoto.json`, skrypty w `skrypty/`)

- **Szerokość asfaltu:** 45 przekrojów co 50 m (0,3 m/px, krawędź = przejście asfalt/trawa według „zieloności” G − (R+B)/2). Mediana 30,60 m (5–95%: 29,3–34,2 m; szerzej przy połączeniach z drogami kołowania). Środek nawierzchni +0,15 m od osi OSM (mediana).
- **Końce nawierzchni:** ok. 6 m dalej niż końce linii OSM, po obu stronach (zachód −5,8/−6,1 m, wschód +5,2/+6,1 m).
- **Progi** (pasy poprzeczne na > 75% szerokości): 365,5 m i 1553,5 m od zachodniego końca osi OSM, czyli 1188 m między progami. Oznaczenia „10L” i „28R” na pasie świadczą o równoległym pasie 10R/28L. Próg 10L jest zgodny z granicą `displaced_threshold` w OSM. Progu 28R (ok. 736 m od wschodniego końca nawierzchni) OSM nie opisuje.
- **Pas trawiasty 10R/28L** (nie ma go w OSM): 54 białe znaki (24 na krawędzi N, 24 na S, końce), odstęp 48,8 m, reszty dopasowania prostych 0,6 i 0,4 m. Wymiary 1189,4 × ~101 m, oś ok. 105 m na południe od osi asfaltu, końce na wysokości progów asfaltu.

## Warianty (`runway_candidates.json`, mapy `runway_candidates.png` i `.html`)

| wariant | wymiary | środek do ARP | źródło narożników |
|---|---|---|---|
| A: cała nawierzchnia asfaltu (dawny pas wojskowy) | 2289 × 30 m | 185 m | oś OSM ± 15 m |
| **B: asfalt 10L/28R między progami (obecna droga startowa) - WYBRANY** | **1188 × 30 m** | **1,3 m** | oś i szerokość OSM, progi z ortofoto |
| C: trawiasty 10R/28L | 1189 × 101 m | 105 m | znaki brzegowe na ortofoto |

Narożniki B: `[52.2366889, 16.2326756], [52.2337306, 16.2493889], [52.2334715, 16.2492672], [52.2364298, 16.2325539]`.
Planer misji (teren płaski, porównanie wariantów) dla każdego wariantu wybiera start kursem 286,1° (w stronę strefy)
i lądowanie kursem 106,1°. Odległość pas–strefa to 201–270 m, bez ostrzeżeń walidacji.

## Ograniczenia

Dokładność: georeferencja ortofoto ~0,5 m, krawędzie wyznaczane z progowania barwy (±0,3 m na piksel), progi według oznakowania
poziomego. Rejestr ULC nie podaje wymiarów pasów, więc długość 1188 m wynika z pomiaru, a nie z dokumentu. Skrypty w
`skrypty/` są jednorazowe (analiza z 2026-12-03, wejście: odpowiedź Overpass, wyjście: katalog roboczy).
