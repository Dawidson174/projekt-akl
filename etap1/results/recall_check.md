# Kompletność detekcji na zdjęciach testowych

Cel rzutowany wstecz na każde zaakceptowane zdjęcie; liczone zdjęcia, na których cel leży co najmniej -0 px wewnątrz kadru. Detekcja = jakakolwiek ramka tej klasy na zdjęciu (conf >= 0.25).

| przelot | cel | zdjęć z celem w kadrze | wykryty | pominięty na (zdjęcie: u, v) |
|---|---|---|---|---|
| zdjecia2 | mannequin | 4 | 4 | - |
| zdjecia2 | tent | 3 | 3 | - |
| zdjecia3 | mannequin | 4 | 4 | - |
| zdjecia3 | tent | 3 | 3 | - |

Cele są widoczne tylko na kilku zdjęciach, bo przy 12 m/s i zdjęciu co 1 s punkt terenu jest w kadrze przez ~3 s (36 m wzdłuż toru), a sąsiednie przejścia (co ~20-25 m) obejmują go 1-2 razy.

