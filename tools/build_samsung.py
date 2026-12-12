"""Samsung-Teil der OneMobile-Specs-Datenbank.

TechAPI hat bei Samsung sehr viele, teils doppelte Datensätze pro Modell (Speichervarianten,
Regionen, verschiedene Importquellen). Deshalb wird pro Modell der häufigste TechAPI-Wert
(Modus über alle passenden Datensätze) mit Wikipedia verglichen.
"""
import collections, datetime, glob, json, os, re

from wiki_samsung import SAMSUNG
import build as B
from build import plausible, fmt_gb, fmt_storage, fmt_dims, res_key, TECHAPI_REPO
from official_samsung import OFFICIAL

CODE_RE = re.compile(r"\b((?:SM|GT|SGH|SCH|SHV|SPH|SCV|SC)-[A-Z]{0,2}\d{3,5}[A-Z0-9]{0,3})\b")


# ---------- Namen normalisieren ----------
def norm_name(n):
    n = n.lower()
    n = re.sub(r"\(.*?\)", " ", n)                     # Klammern (Codenamen, Speicher)
    n = CODE_RE.sub(" ", n.upper()).lower()             # SM-S921B usw.
    n = re.sub(r"\b[a-z]{1,2}\d{3,5}[a-z]?\b", " ", n)  # i9500, g3812b, n7100
    n = n.replace("+", " plus ").replace("/ds", " ")
    n = re.sub(r"\b(samsung|galaxy|duos|dual sim|td-lte|lte-a|lte|4g|global|international|usa|us|cn|kr|jp|ca|hk|"
               r"emea|apac|latam|mx|uw|enterprise edition|\d+\s?gb|\d+\s?tb|ram|octa-core|scrapegsma|aitoolbuzz|"
               r"allphones|beridzeg45|standard edition|special edition)\b", " ", n)
    n = re.sub(r"\b(\d+)\b(?=\s*$)", r"\1", n)
    n = re.sub(r"[-_,]", " ", n)
    n = re.sub(r"\bs i{3}\b", "s3", n); n = re.sub(r"\bs ii\b", "s2", n); n = re.sub(r"\bs iv\b", "s4", n)
    n = re.sub(r"\bnote ii\b", "note2", n); n = re.sub(r"\bs1\b", "s", n)
    n = re.sub(r"\b(note|fold|flip)\s+(\d+)\b", r"\1\2", n)
    n = re.sub(r"\s+\d{3,6}\s*$", "", n)               # angehängte Zahlen-IDs
    n = re.sub(r"\s+", " ", n).strip()
    return n


def load(root):
    recs = []
    for f in glob.glob(os.path.join(root, "data/smartphone/samsung/**/*.json"), recursive=True):
        d = json.load(open(f))
        d["_file"] = os.path.relpath(f, root)
        d["_norm"] = norm_name(d["name"])
        recs.append(d)
    return recs


def candidates(recs, model, all_keys):
    target = model["match"]
    want_5g = "5g" in target.split()
    t = target.replace(" 5g", "")
    sibling_5g = (t + " 5g") in all_keys and not want_5g
    out = []
    for d in recs:
        n = d["_norm"]
        has5 = "5g" in n.split()
        base = re.sub(r"\s*\b5g\b", "", n).strip()
        if base != t:
            continue
        if want_5g and not has5:
            continue
        if sibling_5g and has5:
            continue
        out.append(d)
    return out


def mode(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    c = collections.Counter(vals).most_common()
    return c[0][0]


# ---------- Prozessor ----------
def soc_key(s):
    if not s:
        return None
    s = s.lower().replace("-", " ")
    s = re.sub(r"\(.*?\)", " ", s)
    # gleiche Chips unter anderem Namen (Wikipedia-Artikel "Exynos")
    s = s.replace("hummingbird", "exynos 3110").replace("exynos 4 dual", "exynos 4210").replace("exynos 4 quad", "exynos 4412")
    s = re.sub(r"\b(samsung|qualcomm|mediatek|for galaxy|octa|quad|dual|9 series|\d+ ?nm|64 bit)\b", " ", s)
    s = re.sub(r"\b(apq|msm|sm)\d{4}\w*(\s*ac)?\b", " ", s)
    m = re.search(r"exynos\D*(\d{3,4}[a-z]?)\b", s)
    if m:
        return "exynos " + m.group(1)
    m = re.search(r"snapdragon\s*(.*)", s)
    if m:
        rest = m.group(1).replace("plus", "+")
        rest = re.sub(r"\s+\+", "+", rest)
        rest = re.sub(r"\s+", " ", rest).strip()
        return "snapdragon " + rest
    for fam in ("helio", "dimensity"):
        m = re.search(fam + r"\s*([a-z]?\d+)", s)
        if m:
            return fam + " " + m.group(1)
    return re.sub(r"\s+", " ", s).strip()


# ---------- Vergleich ----------
def build_samsung(tech_root, out_root):
    recs = load(tech_root)
    keys = {m["match"] for m in SAMSUNG}
    today = datetime.date.today().isoformat()
    os.makedirs(os.path.join(out_root, "devices/samsung"), exist_ok=True)
    index, conflicts_all = [], []
    code_owner = collections.defaultdict(set)
    cand_map = {}
    for m in SAMSUNG:
        c = candidates(recs, m, keys)
        cand_map[m["key"]] = c
        for d in c:
            for code in CODE_RE.findall(d["name"].upper()):
                code_owner[code.split("/")[0]].add(m["key"])

    for m in SAMSUNG:
        c = cand_map[m["key"]]
        conf, conflicts, out, src = [], [], {}, {}

        def decide(field, w, tv, same, show):
            if w is not None and tv is not None:
                if same(w, tv):
                    conf.append(field); out[field] = show(w); src[field] = "TechAPI + Wikipedia"
                else:
                    out[field] = None
                    conflicts.append({"field": field, "wikipedia": w, "techapi": tv})
            elif w is not None or tv is not None:
                out[field] = show(w if w is not None else tv)
                src[field] = "Wikipedia" if w is not None else "TechAPI"
            else:
                out[field] = None

        ty = mode([int(d["release_date"][:4]) for d in c if d.get("release_date")])
        wy = int(m["released"][:4]) if m["released"] else None
        decide("releaseYear", plausible("year", wy), plausible("year", ty), lambda a, b: a == b, lambda v: v)

        # RAM (Wikipedia: Liste der Ausführungen)
        tram = plausible("ram", mode([d.get("ram_gb") for d in c]))
        wram = m["ram_gb"]
        if wram and m["ram_series"]:
            # nur Serienangabe: anzeigen, was TechAPI hat, wenn es in der Serie vorkommt
            if tram is not None and any(abs(tram - x) < 0.01 for x in wram):
                conf.append("ram"); out["ram"] = fmt_gb(tram); src["ram"] = "TechAPI + Wikipedia"
            else:
                out["ram"] = None
                if tram is not None:
                    conflicts.append({"field": "ram", "wikipedia": wram, "techapi": tram})
        else:
            decide("ram", wram, tram, lambda a, b: any(abs(b - x) < 0.01 for x in a),
                   lambda v: " / ".join(fmt_gb(x) for x in v) if isinstance(v, list) else fmt_gb(v))

        # Speicher
        tsto = mode([x for d in c for x in (d.get("storage_options_gb") or [])])
        wsto = m["storage_gb"]
        if wsto and m["sto_series"]:
            out["storage"] = None  # nur Serienangabe -> keine sichere Liste pro Modell
        else:
            decide("storage", wsto, tsto, lambda a, b: b in a,
                   lambda v: fmt_storage(v) if isinstance(v, list) else fmt_gb(v))

        # Akku
        tbat = plausible("battery", mode([d.get("battery_mah") for d in c]))
        alt = m.get("bat_alt")
        decide("battery", plausible("battery", m["battery_mah"]), tbat,
               lambda a, b: abs(a - b) <= max(10, a * 0.005) or (alt and abs(alt - b) <= 10),
               lambda v: f"{v} mAh" + (f" (Variante: {alt} mAh)" if alt else ""))

        # Gewicht
        decide("weight", plausible("weight", m["weight_g"]), plausible("weight", mode([d.get("weight_g") for d in c])),
               lambda a, b: abs(a - b) <= 1.5, lambda v: f"{v:g} g")

        # Masse (bei Faltbaren zugeklappt oder aufgeklappt)
        tdim = mode([(d["dimensions"]["height_mm"], d["dimensions"]["width_mm"], d["dimensions"]["depth_mm"])
                     for d in c if d.get("dimensions")])
        wd, wo = m["dims_mm"], m.get("dims_open")
        def dsame(a, b):
            close = lambda x, y: all(abs(p - q) <= 0.15 for p, q in zip(x, y))
            return (a and close(a, b)) or (wo and close(wo, b))
        def dshow(v):
            if wo:
                parts = []
                if wd: parts.append("zugeklappt " + fmt_dims(wd))
                parts.append("aufgeklappt " + fmt_dims(wo))
                return " · ".join(parts)
            return fmt_dims(v)
        decide("dimensions", plausible("dims", wd) or plausible("dims", wo), plausible("dims", tdim), dsame, dshow)
        if not wd and not wo and ("fold" in m["key"] or "flip" in m["key"]):
            out["dimensions"] = None  # nur TechAPI, unklar ob auf- oder zugeklappt

        # Display
        tsize = plausible("display", mode([(d.get("display") or {}).get("size_inch") for d in c]))
        tres = mode([res_key((d.get("display") or {}).get("resolution")) for d in c])
        wres = res_key(m["resolution"])
        def disp_same(a, b):
            return abs(a - b) <= 0.06 and (wres is None or tres is None or wres == tres)
        def disp_show(v):
            r = wres or tres
            s = f"{v:g}\" {m['panel']}"
            return s + (f", {r[1]} × {r[0]}" if r else "")
        wsize = plausible("display", m["display_in"])
        foldable = bool(m.get("dims_open")) or "fold" in m["key"]
        if foldable and wsize and tsize and tsize < wsize - 1:
            # TechAPI nennt hier das Aussendisplay, Wikipedia das Hauptdisplay -> kein Widerspruch
            out["display"] = disp_show(wsize) + f" · aussen {tsize:g}\""
            src["display"] = "Wikipedia + TechAPI"
        else:
            decide("display", wsize, tsize, disp_same, disp_show)

        # Prozessor
        tsoc = mode([soc_key(d.get("soc")) for d in c])
        wsoc = [soc_key(x) for x in m["soc"]] if m["soc"] else None
        decide("processor", wsoc, tsoc, lambda a, b: b in a,
               lambda v: " / ".join(m["soc"]) if isinstance(v, list) else v.title())

        # Android
        tos = mode([(d.get("os_version") or "").split(".")[0] or None for d in c])
        wos = m["os_start"].split(".")[0] if m["os_start"] else None
        last = f"Android {m['os_last']}" if m["os_last"] else "aktuell"
        decide("androidVersion", wos, tos, lambda a, b: a == b,
               lambda v: f"Android {m['os_start'] or v} → {last}")

        decide("ipRating", m["ip"], mode([d.get("ip_rating") for d in c]), lambda a, b: a == b, lambda v: v)

        # Nur TechAPI
        camlists = [tuple(sorted([x["mp"] for x in d.get("cameras", []) if x.get("type") != "selfie" and x.get("mp")], reverse=True)) for d in c]
        camlists = [t for t in camlists if t]
        longest = max((len(t) for t in camlists), default=0)
        cams = mode([t for t in camlists if len(t) == longest])  # vollständigste Angabe
        out["camera"] = " + ".join(f"{x:g}" for x in cams) + " MP" if cams else None
        w = mode([d.get("charging_wired_w") for d in c]); wl = mode([d.get("charging_wireless_w") for d in c])
        out["charging"] = " · ".join(x for x in [f"{w:g} W Kabel" if w else None, f"{wl:g} W kabellos" if wl else None] if x) or None
        con = next((d["connectivity"] for d in c if d.get("connectivity") and d["connectivity"].get("wifi")), None)
        parts = []
        if con:
            parts.append(str(con["wifi"]).split("|")[0].split(",")[0].strip())
            if con.get("bluetooth"):
                bt = str(con["bluetooth"]).split("|")[0].split(",")[0].strip()
                parts.append(bt if bt.lower().startswith("bluetooth") else f"Bluetooth {bt}")
            if con.get("nfc") is True: parts.append("NFC")
            if con.get("usb"): parts.append(str(con["usb"]).split("|")[0].strip())
        out["connectivity"] = " · ".join(parts) or None

        if out.get("camera"): src["camera"] = "TechAPI"
        if out.get("charging"): src["charging"] = "TechAPI"
        if out.get("connectivity"): src["connectivity"] = "TechAPI"
        colors = m["colors"]
        if colors: src["availableColors"] = "Wikipedia"
        off = OFFICIAL.get(m["key"])
        if off:
            colors = overlay(m, off, out, conf, src, colors)
        out["availableColors"] = colors
        conflicts = [x for x in conflicts if src.get(x["field"]) != MAKER]  # vom Hersteller geklärt

        codes = sorted({code.split("/")[0] for d in c for code in CODE_RE.findall(d["name"].upper())
                        if len(code_owner[code.split("/")[0]]) == 1})
        note = m.get("note")
        if m["soc"] and len(m["soc"]) > 1:
            note = ((note + " ") if note else "") + "Prozessor je nach Region bzw. Ausführung."

        best = max(c, key=lambda d: len(d), default=None)
        dev = {
            "id": f"samsung/{m['key']}", "manufacturer": "Samsung", "model": m["name"], "modelCodes": codes,
            "releaseYear": out["releaseYear"], "deviceType": "PHONE", "os": "ANDROID", "variant": None,
            "display": out["display"], "processor": out["processor"], "ram": out["ram"], "storage": out["storage"],
            "camera": out["camera"], "battery": out["battery"], "charging": out["charging"],
            "androidVersion": out["androidVersion"], "dimensions": out["dimensions"], "weight": out["weight"],
            "ipRating": out["ipRating"], "connectivity": out["connectivity"], "availableColors": out["availableColors"],
            "updatesUntil": None, "confirmed": conf, "fieldSources": src,
            "sources": [s for s in [
                {"name": "Samsung", "url": off["url"], "license": "Herstellerangaben (Fakten)"} if off else None,
                {"name": "TechAPI", "url": f"{TECHAPI_REPO}/blob/main/{best['_file']}", "license": "CC BY-SA 4.0",
                 "attribution": "Data from TechAPI"} if best else None,
                {"name": "Wikipedia", "url": m["url"], "license": "CC BY-SA 4.0"}] if s],
            "note": note, "updated": today,
        }
        path = f"devices/samsung/{m['key']}.json"
        with open(os.path.join(out_root, path), "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2); f.write("\n")
        index.append({"id": dev["id"], "manufacturer": "Samsung", "model": dev["model"], "modelCodes": codes,
                      "releaseYear": dev["releaseYear"], "deviceType": "PHONE", "os": "ANDROID", "path": path,
                      "confirmedCount": len(conf), "_techRecords": len(c)})
        for x in conflicts:
            conflicts_all.append({"id": dev["id"], **x})
    return index, conflicts_all


MAKER = "Samsung (offiziell)"

def overlay(m, off, out, conf, src, colors):
    """Samsung-Angaben sind massgeblich und ersetzen den abgeglichenen Wert."""
    key = "samsung/" + m["key"]
    def put(field, value):
        if value in (None, [], ""):
            return
        old = out.get(field)
        same = (sorted(old) == sorted(value)) if isinstance(old, list) and isinstance(value, list) else old == value
        if old not in (None, []) and not same:
            B.OFFICIAL_CHANGES.append({"id": key, "field": field, "vorher": old, "hersteller": value})
        out[field] = value
        src[field] = MAKER
        if field not in conf:
            conf.append(field)
    # Masse
    d, op = off.get("dims"), off.get("open")
    if d and plausible("dims", d):
        if op:
            put("dimensions", "zugeklappt " + fmt_dims(d) + " · aufgeklappt " + fmt_dims(op))
        else:
            put("dimensions", fmt_dims(d))
    if off.get("weight"):
        put("weight", f"{off['weight']:g} g")
    if off.get("display"):
        old_r = re.search(r"(\d{3,4}) × (\d{3,4})", out.get("display") or "")
        r = res_key(off.get("res") or m.get("resolution") or (old_r and f"{old_r.group(1)}x{old_r.group(2)}"))
        txt = f"{off['display']:g}\" {m['panel']}" + (f", {r[1]} × {r[0]}" if r else "")
        if off.get("cover"):
            txt += f" · aussen {off['cover']:g}\""
        put("display", txt)
    if off.get("ram"):
        extra = [] if m["ram_series"] else (m["ram_gb"] or [])
        put("ram", " / ".join(fmt_gb(x) for x in sorted(set(off["ram"]) | set(extra))))
    if off.get("storage"):
        extra = [] if m["sto_series"] else (m["storage_gb"] or [])
        put("storage", fmt_storage(sorted(set(off["storage"]) | set(extra))))
    if off.get("battery"):
        put("battery", f"{off['battery']} mAh")
    if off.get("os"):
        last = f"Android {m['os_last']}" if m["os_last"] else "aktuell"
        start = off["os"]
        if m["os_start"] and (m["os_start"] + ".").startswith(start + "."):
            start = m["os_start"]  # Wikipedia nennt die genauere Version, Samsung bestätigt sie
        put("androidVersion", f"Android {start} → {last}")
    if off.get("ip"):
        put("ipRating", off["ip"])
    if off.get("soc"):
        socs = list(off["soc"])
        # Samsungs Presseseite nennt oft nur eine Region -> weitere Varianten aus Wikipedia ergänzen
        for x in (m["soc"] or []):
            if soc_key(x) not in {soc_key(y) for y in socs}:
                socs.append(x)
        put("processor", " / ".join(socs))
    if off.get("colors"):
        if colors and sorted(colors) != sorted(off["colors"]):
            B.OFFICIAL_CHANGES.append({"id": key, "field": "availableColors", "vorher": colors, "hersteller": off["colors"]})
        src["availableColors"] = MAKER
        if "availableColors" not in conf:
            conf.append("availableColors")
        return off["colors"]
    return colors
