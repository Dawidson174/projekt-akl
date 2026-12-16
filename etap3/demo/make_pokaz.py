"""Strona pokazu Etapu 3: podsumowanie lotów i odtwarzacz lotu z przewijaniem (z zapisanych logów, bez SITL).

    python -m etap3.demo.make_pokaz [--runs-dir etap2/runs] [--out etap3/results/pokaz.html]

Dla każdego lotu (najnowszy przebieg o nazwie I1, I2, F1, F5, F7, F8, F10) czyta `track.csv`, `events.jsonl`,
`vision.log`, `etap2.log`, `integration.json`, `run_meta.json`, `report_summary.json`, misje v1/v2 i `mission_input.yaml`.
Kadry z detekcjami wycina ze zdjęć przelotu (`zdjecia2/`, `zdjecia3/`; bez danych - strona bez kadrów).
Wynik: jeden plik HTML (dane, kadry i biblioteka mapy w środku; podkład mapy z internetu).
"""
from __future__ import annotations

import argparse
import base64
import html
import bisect
import csv
import io
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEMO = Path(__file__).resolve().parent

FLIGHTS = {  # nazwa przebiegu -> opis
    "I1": ("Lot zintegrowany I1", "zdjecia2, bez awarii: cele z wizji, zrzut, lądowanie"),
    "I2": ("Lot zintegrowany I2", "zdjecia3, bez awarii: cele z wizji, zrzut, lądowanie"),
    "F1": ("F1: brak klatek z kamery", "kamera nie podaje klatek od początku przeszukiwania"),
    "F2": ("F2: klatki uszkodzone (ucięty JPEG)", "kamera podaje ucięte pliki JPEG"),
    "F3": ("F3: zawieszenie strumienia", "odczyt strumienia kamery zawiesza się"),
    "F4": ("F4: klatki uszkodzone (czarne)", "kamera podaje czarne klatki"),
    "F5": ("F5: zawieszenie detekcji", "proces wizji zawiesza się przy pierwszej klatce"),
    "F6": ("F6: awaria procesu detekcji", "proces wizji kończy się z kodem 1 przy pierwszej klatce"),
    "F7": ("F7: brak wykrycia namiotu", "wizja nie widzi namiotu"),
    "F8": ("F8: brak wykrycia obu celów", "wizja nie widzi żadnego celu"),
    "F9": ("F9: niewiarygodne dane", "cele z wizji mają R95 większe niż dopuszczalne (próg 2 m)"),
    "F10": ("F10: niska bateria", "napięcie spada w czasie przeszukiwania (karta 4.2)"),
}
ORDER = ["I1", "I2", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10"]
TS = re.compile(r"^(\d{4}-\d\d-\d\dT[\d:.]+)Z \|")
STATE_PL = {"PREFLIGHT": "przygotowanie", "UPLOAD": "wgrywanie misji", "ARM": "uzbrojenie", "TAKEOFF": "start",
            "TRANSIT": "przelot do strefy", "SEARCH": "przeszukiwanie", "DROP_UPDATE": "decyzja o zrzucie",
            "DROP_PASS": "przelot zrzutowy", "LANDING": "lądowanie", "LANDED": "na ziemi",
            "ABORT_RTL_LAND": "przerwanie: powrót i lądowanie", "CONNECT": "łączenie"}


def ts_unix(s: str) -> float:
    s = s.replace("Z", "").replace("+00:00", "")
    fmt = "%Y-%m-%dT%H:%M:%S.%f" if "." in s else "%Y-%m-%dT%H:%M:%S"
    return datetime.strptime(s, fmt).timestamp()


class Clock:
    """Czas UTC (log, zdarzenia) -> czas autopilota t_boot_s, z próbek track.csv (interpolacja)."""

    def __init__(self, rows):
        pts = sorted((ts_unix(r["utc"]), float(r["t_boot_s"])) for r in rows if r.get("utc"))
        self.u = [p[0] for p in pts]
        self.t = [p[1] for p in pts]

    def __call__(self, utc: float) -> float:
        u, t = self.u, self.t
        i = bisect.bisect_left(u, utc)
        if i <= 0:
            return t[0] - (u[0] - utc) * self._rate(0)
        if i >= len(u):
            return t[-1] + (utc - u[-1]) * self._rate(len(u) - 2)
        f = (utc - u[i - 1]) / max(u[i] - u[i - 1], 1e-6)
        return t[i - 1] + f * (t[i] - t[i - 1])

    def _rate(self, i):
        i = max(0, min(i, len(self.u) - 2))
        return (self.t[i + 1] - self.t[i]) / max(self.u[i + 1] - self.u[i], 1e-6)


def _inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def md_to_html(md: str) -> str:
    """Prosty Markdown -> HTML dla raportu integration.md: nagłówki, tabele, listy, akapity."""
    out, para, lines, i = [], [], md.splitlines(), 0

    def flush():
        if para:
            out.append("<p>" + " ".join(_inline(x) for x in para) + "</p>")
            para.clear()
    while i < len(lines):
        ln = lines[i].rstrip()
        if ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                h = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
                b = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                out.append(f"<table><tr>{h}</tr>{b}</table>")
            continue
        m = re.match(r"(#{1,4}) (.*)", ln)
        if m:
            flush()
            n = len(m.group(1)) + 1
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
        elif ln.startswith("- "):
            flush()
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{_inline(lines[i][2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif not ln.strip():
            flush()
        else:
            para.append(ln)
        i += 1
    flush()
    return "\n".join(out)


def latest_runs(runs_dir: Path) -> dict:
    out = {}
    for d in sorted(runs_dir.iterdir()):
        m = re.match(r"\d{8}_\d{6}_(\w+)$", d.name)
        if m and m.group(1) in FLIGHTS and (d / "integration.json").exists() and (d / "track.csv").exists():
            out[m.group(1)] = d          # posortowane: zostaje najnowszy
    return out


def rd(x, n=7):
    return None if x is None else round(float(x), n)


def crop_b64(img_path: Path, bbox, cls: str) -> str | None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    if not img_path.exists():
        return None
    x1, y1, x2, y2 = bbox
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    W, H = 480, 320
    with Image.open(img_path) as im:
        im = im.convert("RGB")
        L = int(max(0, min(im.width - W, cx - W / 2)))
        T = int(max(0, min(im.height - H, cy - H / 2)))
        c = im.crop((L, T, L + W, T + H))
    d = ImageDraw.Draw(c)
    col = (40, 220, 90) if cls == "mannequin" else (255, 170, 0)
    d.rectangle([x1 - L - 3, y1 - T - 3, x2 - L + 3, y2 - T + 3], outline=col, width=3)
    c = c.resize((360, 240))
    b = io.BytesIO()
    c.save(b, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def load_flight(name: str, d: Path, crops_cache: dict) -> dict:
    rows = list(csv.DictReader(open(d / "track.csv", encoding="utf-8")))
    clk = Clock(rows)
    track = []
    for r in rows:
        if not r["lat"]:
            continue
        track.append([rd(r["t_boot_s"], 2), rd(r["lat"]), rd(r["lon"]), rd(r["alt_rel"], 1), rd(r["groundspeed"], 1),
                      rd(r["yaw"], 0), r["state"], int(float(r["servo_p1"] or 0) > 1500) + 2 * int(float(r["servo_p2"] or 0) > 1500)])
    integ = json.loads((d / "integration.json").read_text(encoding="utf-8"))
    meta = json.loads((d / "run_meta.json").read_text(encoding="utf-8"))["result"]
    rs = {}
    if (d / "report_summary.json").exists():
        rs = json.loads((d / "report_summary.json").read_text(encoding="utf-8"))
    inp = yaml.safe_load((d / "mission_input.yaml").read_text(encoding="utf-8"))

    ev = []          # oś czasu: [t, rodzaj, tekst, poziom]
    photos = []      # [t, lat, lon, frame_id, plik]
    for line in open(d / "events.jsonl", encoding="utf-8", errors="replace"):
        e = json.loads(line)
        k = e["kind"]
        t = e.get("tel", {}).get("t_boot_s") if isinstance(e.get("tel"), dict) else None
        if t is None and "t_boot_s" in e:
            t = e["t_boot_s"]
        if t is None and e.get("utc"):
            t = clk(ts_unix(e["utc"]))
        if k == "state":
            ev.append([rd(t, 1), "state", f"{STATE_PL.get(e['new'], e['new'])}: {e['reason']}", "info"])
        elif k == "photo":
            tel = e["tel"]
            photos.append([rd(t, 2), rd(tel["lat"]), rd(tel["lon"]), e["frame_id"], e["file"]])
        elif k == "failsafe":
            ev.append([rd(t, 1), "failsafe", f"FAILSAFE {e.get('type')}: {e.get('reason') or e.get('decision', '')}", "warn"])
        elif k == "vision_decision":
            ev.append([rd(t, 1), "decision", f"DECYZJA NADZORU: {e['summary']} | " + "; ".join(e.get("reasons", [])),
                       "ok" if not e.get("failsafe") else "warn"])
        elif k == "release":
            ev.append([rd(t, 1), "release", f"ZRZUT {e['payload']}: {e.get('target')} ({e.get('target_source', '')})", "ok"])
        elif k == "mission" and e.get("version") == 2:
            ev.append([rd(t, 1), "mission", f"misja v2 wgrana: {e.get('label')}", "info"])
        elif k == "test_injection":
            what = e.get("faults") or f"{e.get('what')} {e.get('value', e.get('seconds', ''))}"
            ev.append([rd(t, 1), "inject", f"TEST: {what}", "warn"])
    # dziennik programu i procesu wizji: wstrzyknięcia, zawieszenie, bateria
    dets, results = [], []
    for fn in ("etap2.log", "vision.log"):
        p = d / fn
        if not p.exists():
            continue
        for line in open(p, encoding="utf-8", errors="replace"):
            m = TS.match(line)
            if not m:
                continue
            t = clk(ts_unix(m.group(1)))
            msg = line.split("| ", 4)[-1].strip()
            if "AWARIA WSTRZYKNIĘTA" in msg:
                ev.append([rd(t, 1), "inject", msg, "warn"])
            elif fn == "etap2.log" and "FAILSAFE BATERIA" in msg:
                ev.append([rd(t, 1), "failsafe", msg, "warn"])
            elif fn == "etap2.log" and "Nadzór wizji: termin decyzji" in msg:
                ev.append([rd(t, 1), "info", msg, "info"])
            elif fn == "vision.log" and msg.startswith("DET "):
                q = re.search(r"klatka=(\d+) file=(\S+) cls=(\w+) conf=([\d.]+) bbox=\((\d+),(\d+),(\d+),(\d+)\)", msg)
                if q:
                    dets.append({"t": rd(t, 2), "frame": int(q.group(1)), "file": q.group(2), "cls": q.group(3),
                                 "conf": float(q.group(4)), "bbox": [int(q.group(i)) for i in range(5, 9)]})
            elif fn == "vision.log" and msg.startswith("WYNIK WIZJI"):
                tg = {}
                for cls in ("mannequin", "tent"):
                    q = re.search(cls + r": lat=([\d.]+) lon=([\d.]+) R95=([\d.]+) m obs=(\d+) conf_max=([\d.]+)", msg)
                    if q:
                        tg[cls] = [float(q.group(1)), float(q.group(2)), float(q.group(3)), int(q.group(4)), float(q.group(5))]
                results.append([rd(t, 2), tg])
    # detekcja w chwili zdjęcia (czas zdjęcia, nie przetworzenia)
    t_photo = {p[3]: p[0] for p in photos}
    ds = integ.get("dataset") or "zdjecia2"
    for x in dets:
        x["t_photo"] = t_photo.get(x["frame"], x["t"])
        key = (x["file"], tuple(x["bbox"]))
        if key not in crops_cache:
            crops_cache[key] = crop_b64(ROOT / ds / x["file"], x["bbox"], x["cls"])
        x["img"] = key
    for x in dets:
        ev.append([rd(x["t"], 1), "det", f"detekcja: {'manekin' if x['cls'] == 'mannequin' else 'namiot'} "
                   f"(pewność {x['conf']:.2f}) na {x['file']}", "ok"])
    ev.sort(key=lambda r: r[0])

    def nav(fn):
        p = d / fn
        if not p.exists():
            return []
        m = json.loads(p.read_text(encoding="utf-8"))
        return [[rd(i["lat"]), rd(i["lon"]), i.get("phase", "")] for i in m["items"]
                if i["command"] in (16, 21, 22, 31) and abs(i["lat"]) > 1 and i.get("phase") != "home"]

    rel = []
    rs_rel = {r["payload"]: r for r in rs.get("releases", [])}
    for r in meta.get("releases", []):
        b = rs_rel.get(r.get("payload"), {})
        rel.append({"payload": r.get("payload"), "target": r.get("target"), "source": r.get("target_source"),
                    "lat": rd(r.get("lat")), "lon": rd(r.get("lon")), "t": rd(r.get("t_boot_s"), 1),
                    "impact": [rd(r.get("impact_lat")), rd(r.get("impact_lon"))],
                    "miss": rd(b.get("impact_miss_m", r.get("impact_miss_m")), 2),
                    "from_bin": b.get("state_source") == ".BIN"})
    crit = integ.get("criteria", [])
    return {
        "name": name, "title": FLIGHTS[name][0], "desc": FLIGHTS[name][1], "run": d.name,
        "dataset": ds, "faults": integ.get("faults"), "exit": integ.get("exit"),
        "status": meta.get("status"), "track": track, "events": ev, "photos": photos, "dets": dets,
        "results": results, "decision": integ.get("decision"), "targets": integ.get("targets"),
        "camera": integ.get("camera"), "vision_status": integ.get("vision_status"),
        "resources": integ.get("vision_resources"), "criteria": crit,
        "crit_ok": all(c["ok"] is not False for c in crit),
        "releases": rel, "mission_v1": nav("mission_v1.json"), "mission_v2": nav("mission_v2.json"),
        "zone": inp["search_zone"], "runway": inp["runway"], "fallback": inp["fallback_targets"],
        "input_targets": inp["targets"],
        # mapa i raport w pliku strony: działa też jako pojedynczy plik wysłany poza repo
        "map_html": (d / "map.html").read_text(encoding="utf-8") if (d / "map.html").exists() else None,
        "report_html": md_to_html((d / "integration.md").read_text(encoding="utf-8"))
        if (d / "integration.md").exists() else None,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs-dir", default=str(ROOT / "etap2/runs"))
    ap.add_argument("--out", default=str(ROOT / "etap3/results/pokaz.html"))
    a = ap.parse_args(argv)
    runs = latest_runs(Path(a.runs_dir))
    cache: dict = {}
    flights = [load_flight(n, runs[n], cache) for n in ORDER if n in runs]
    if not flights:
        sys.exit(f"Brak przebiegów {ORDER} w {a.runs_dir}")
    imgs, idx = [], {}
    for f in flights:
        for x in f["dets"]:
            k = x.pop("img")
            if k not in idx:
                idx[k] = len(imgs)
                imgs.append(cache.get(k))
            x["img"] = idx[k]
    data = {"flights": flights, "imgs": imgs, "generated": datetime.now().strftime("%d.%m.%Y %H:%M")}
    html = (DEMO / "pokaz_template.html").read_text(encoding="utf-8")
    html = html.replace("/*LEAFLET_CSS*/", (DEMO / "vendor/leaflet.css").read_text(encoding="utf-8"))
    html = html.replace("/*LEAFLET_JS*/", (DEMO / "vendor/leaflet.js").read_text(encoding="utf-8"))
    # "</" w danych (wbudowane mapy mają </script>) nie może zamknąć skryptu strony
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/*DATA*/null", js)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    n_img = sum(1 for i in imgs if i)
    print(f"{out}: {len(flights)} lotów ({', '.join(f['name'] for f in flights)}), {n_img} kadrów, "
          f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
