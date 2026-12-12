"""Alle übrigen in Europa verkauften Samsung-Handys (ausser den kuratierten Modellen in wiki_samsung.py).

Ein Modell = eine Samsung-Modellnummern-Familie (z. B. SM-A256 aus SM-A256B, SM-A256E ...),
gleich benannte Familien werden zusammengelegt. "Europa" = mindestens eine Variante mit
EU-/internationaler Endung (SM-…F, FN, B, BN) bzw. GT-Nummer bzw. SGH-Nummer ohne US-/Japan-Netz.

Quellen pro Feld:
  1. Samsung (offiziell): Spec-Tabellen von Samsung Mobile Press (official_samsung_auto.json)
  2. TechAPI: häufigster Wert aller passenden Datensätze (nur eine Quelle -> nicht in confirmed[])
  Stimmen Samsung und TechAPI überein, steht das Feld in confirmed[].
"""
import collections, datetime, glob, json, os, re

import build as B
from build import plausible, fmt_gb, fmt_storage, fmt_dims, res_key, TECHAPI_REPO

FAM = re.compile(r"\b(SM-[A-Z]\d{3,4}|GT-[A-Z]\d{4}|SGH-[A-Z]\d{3,4})([A-Z0-9]{0,3})\b")
PHONE = re.compile(r"^(SM-[ACFGJMNSW]|GT-[BCEIMNS]|SGH-[A-Z])")
NOT_PHONE = re.compile(r"^(GT-N[58]\d{3}|GT-P|SM-[TPXRVE])")
HERE = os.path.dirname(__file__)


# Samsung vergibt bei A3/A5/A7/J… dieselben Namen mehrmals; das Jahr steht in der Modellnummer
YEAR_BY_FAMILY = {
    "SM-A300": 2015, "SM-A310": 2016, "SM-A320": 2017, "SM-A500": 2015, "SM-A510": 2016, "SM-A520": 2017,
    "SM-A700": 2015, "SM-A710": 2016, "SM-A720": 2017, "SM-A800": 2015, "SM-A530": 2018,
    "SM-J100": 2015, "SM-J120": 2016, "SM-J200": 2015, "SM-J250": 2018, "SM-J320": 2016, "SM-J330": 2017,
    "SM-J500": 2015, "SM-J510": 2016, "SM-J530": 2017, "SM-J700": 2015, "SM-J710": 2016, "SM-J730": 2017,
}


def is_eu(fam, suf):
    if fam.startswith("SM-"):
        return suf in ("F", "FN", "B", "BN", "F0", "FD")
    if fam.startswith("GT-"):
        return True
    if fam.startswith("SGH-"):
        return fam[4] not in "AITRJNVS"  # SGH-A/I (AT&T), T (T-Mobile US), R, J, N (Japan) ausschliessen
    return False


def clean_name(n):
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"^\s*samsung\s+", "", n, flags=re.I)
    n = re.sub(r"\b(SM|GT|SGH|SCH|SHV|SPH|SC)-[A-Z0-9]+(/[A-Z]+)?\b", " ", n, flags=re.I)
    n = re.sub(r"\b(Duos|Dual SIM|TD-LTE|LTE-A|LTE|4G\+|Global|EMEA|APAC|LATAM|EU|IN|CN|KR|US|JP|CA|"
               r"Standard Edition|Premium Edition|Special Edition|\d+\s?GB|\d+\s?TB|RAM|\+)\b", " ", n, flags=re.I)
    y = re.search(r"\b(20[01]\d|202\d)\b", n)
    n = re.sub(r"\b(19|20)\d{2}\b", " ", n)
    n = re.sub(r"\b(MEA|Standard|Value)\b\s*$", " ", n, flags=re.I)
    n = re.sub(r"\s*/\s*$", "", n)
    n = re.sub(r"^\s*samsung\s+", "", n, flags=re.I)
    n = re.sub(r"\b(SCG\d+|SC-\w+)\b", " ", n)
    n = re.sub(r"\s+", " ", n).strip(" -/")
    # Jahr nur behalten, wo Samsung denselben Namen mehrmals vergeben hat (A3/A5/A7/A8/J… 2015–2018)
    if y and re.fullmatch(r"Galaxy [AJ]\d(\+| Prime| Pro)?", n):
        n = f"{n} ({y.group(1)})"
    return n


def family_records(recs):
    fam_recs, fam_codes, fam_named = collections.defaultdict(list), collections.defaultdict(set), collections.defaultdict(list)
    for d in recs:
        seen = set()
        for src in (d.get("model_numbers") or []) + [d["name"]]:
            for mm in FAM.finditer(src.upper().replace("SAMSUNG-", "")):
                f, s = mm.group(1), mm.group(2)
                if not PHONE.match(f) or NOT_PHONE.match(f):
                    continue
                if f not in seen:
                    fam_recs[f].append(d)
                    seen.add(f)
                fam_codes[f].add(f + s)
        # Datensätze, deren Name die Familie selbst nennt, bestimmen den Namen
        for mm in FAM.finditer(d["name"].upper().replace("SAMSUNG-", "")):
            fam_named[mm.group(1)].append(d)
    return fam_recs, fam_codes, fam_named


def rec_year(d):
    m = re.search(r"\((20\d\d)\)|\b(20[01]\d|202\d)\b", d["name"])
    if m:
        return int(m.group(1) or m.group(2))
    return int(d["release_date"][:4]) if d.get("release_date") else None


def keep_matching_year(fam, rs):
    """TechAPI ordnet Modellnummern teils falschen Jahrgängen zu -> nur passende Datensätze behalten."""
    target = YEAR_BY_FAMILY.get(fam)
    if target is None:
        named_years = [int(m.group(1)) for d in rs for m in [re.search(r"\((20\d\d)\)", d["name"])] if m]
        if not named_years:
            return rs
        target = collections.Counter(named_years).most_common(1)[0][0]
    kept = [d for d in rs if rec_year(d) is None or abs(rec_year(d) - target) <= 1]
    return kept or rs


def mode(vals):
    vals = [v for v in vals if v not in (None, "", [])]
    return collections.Counter(vals).most_common(1)[0][0] if vals else None


def norm_model(n):
    n = n.lower().replace("+", " plus")
    n = re.sub(r"\(.*?\)|/.*$", " ", n)
    n = re.sub(r"\b(galaxy|5g|4g|standard|samsung)\b", " ", n)
    n = re.sub(r"\b([a-z]+)\s+(\d)", r"\1\2", n)
    n = re.sub(r"[^a-z0-9]+", "", n)
    return n


def build_samsung_eu(recs, out_root, covered_codes, covered_names=()):
    fam_recs, fam_codes, fam_named = family_records(recs)
    covered_fams = {FAM.match(c).group(1) for c in covered_codes if FAM.match(c)}
    models = collections.defaultdict(lambda: {"fams": set(), "codes": set(), "recs": {}})
    for f, rs in fam_recs.items():
        eu_codes = {c for c in fam_codes[f] if is_eu(f, c[len(f):])}
        if not eu_codes or f in covered_fams:
            continue
        named = fam_named.get(f) or rs
        cands = [clean_name(d["name"]) for d in named]
        with_year = [c for c in cands if c.endswith(")")]
        name = mode(with_year) or mode(cands) or f
        name = re.sub(r" \((19|20)\d\d\)$", "", name)
        if re.fullmatch(r"Galaxy [AJ]\d(\+| Prime| Pro)?", name):
            y = YEAR_BY_FAMILY.get(f) or mode([int(d["release_date"][:4]) for d in rs if d.get("release_date")])
            if y:
                name = f"{name} ({y})"  # gleicher Name, mehrere Jahrgänge
        if not name or name.lower() in ("galaxy", ""):
            name = f
        if not name.lower().startswith(("galaxy", "sgh", "gt", "sm", "z ", "w")) and not re.search(r"\d", name):
            name = f
        if norm_model(name) in covered_names:
            continue  # schon als kuratiertes Modell vorhanden
        key = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("+", " plus")).strip("-")
        mdl = models[key]
        mdl["name"] = name
        mdl["fams"].add(f)
        if f in YEAR_BY_FAMILY:
            mdl["year"] = YEAR_BY_FAMILY[f]
        mdl["codes"] |= {c for c in fam_codes[f] if c.startswith(f)}
        for d in keep_matching_year(f, fam_named.get(f) or rs):
            mdl["recs"][d["slug"]] = d
    return models


def official_auto():
    p = os.path.join(HERE, "official_samsung_auto.json")
    if not os.path.exists(p):
        return {}
    data = json.load(open(p))
    for k, v in data.items():
        v["url"] = f"https://www.samsungmobilepress.com/media-assets/{v['slug']}?tab=specs"
        # Farben nur, wenn sauber getrennt gelesen (keine zusammengeklebten Namen)
        v["colors"] = [c for c in v.get("colors", []) if len(c) <= 25 and not re.search(r"[a-z][A-Z]", c)
                       and len(c.split()) <= 3]
    return data


CONFLICTS = []


def make_device(key, mdl, off, today):
    rs = list(mdl["recs"].values())
    conf, src, out = [], {}, {}
    no_android = all("android" not in (d.get("os") or "").lower() for d in rs)
    big_screen = (mode([(d.get("display") or {}).get("size_inch") for d in rs]) or 0) >= 3.2
    feature = no_android and not big_screen and not mdl["name"].lower().startswith("galaxy")
    dtype = "FEATURE" if feature else "PHONE"

    def tech(field):
        return mode([d.get(field) for d in rs])

    def setf(field, techval, offval, same, show):
        if offval is not None:
            out[field] = show(offval); src[field] = "Samsung (offiziell)"; conf.append(field)
            if techval is not None and not same(offval, techval):
                B.OFFICIAL_CHANGES.append({"id": "samsung/" + key, "field": field, "techapi": techval, "hersteller": offval})
        elif techval is not None:
            out[field] = show(techval); src[field] = "TechAPI"
        else:
            out[field] = None

    years = sorted(int(d["release_date"][:4]) for d in rs if d.get("release_date"))
    ty = plausible("year", mode([y for y in years])) if years else None
    if mdl.get("year"):
        ty = mdl["year"]
        src["releaseYear"] = "Samsung-Modellnummer"
    elif ty:
        src["releaseYear"] = "TechAPI"
    out["releaseYear"] = ty

    STD = {4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048}
    # RAM/Speicher: automatisch gelesene Herstellerwerte nur, wenn TechAPI denselben Wert kennt
    ram = None if feature else plausible("ram", tech("ram_gb"), dtype)
    cnt = collections.Counter(d.get("ram_gb") for d in rs if d.get("ram_gb"))
    ram_set = {x for x, n in cnt.items() if n >= 2 or len(rs) < 3} if not feature else set()
    oram = (off or {}).get("ram")
    if oram and ram_set and set(oram) & ram_set:
        both = sorted(set(oram) | (ram_set & set(oram)))
        out["ram"] = " / ".join(fmt_gb(x) for x in both); src["ram"] = "Samsung (offiziell) + TechAPI"; conf.append("ram")
    elif oram and ram is not None:
        out["ram"] = None; CONFLICTS.append({"id": "samsung/" + key, "field": "ram", "samsung": oram, "techapi": ram})
    else:
        out["ram"] = fmt_gb(ram) if ram is not None else None
        if ram is not None: src["ram"] = "TechAPI"
    sto = sorted({x for d in rs for x in (d.get("storage_options_gb") or []) if 0 < x <= 2048})
    if not feature:
        sto = [x for x in sto if x in STD and (x >= 8 or (ty or 2020) < 2013)]
    if feature:
        sto = [x for x in sto if x < 1]  # Tastenhandys hatten MB, keine GB
    osto = [x for x in (off or {}).get("storage") or [] if x in STD and x >= 8]
    if osto and sto and set(osto) & set(sto):
        out["storage"] = fmt_storage(sorted(set(osto) | set(sto))); src["storage"] = "Samsung (offiziell) + TechAPI"; conf.append("storage")
    elif osto and sto:
        out["storage"] = None; CONFLICTS.append({"id": "samsung/" + key, "field": "storage", "samsung": osto, "techapi": sto})
    else:
        out["storage"] = fmt_storage(sto) if sto else None
        if sto: src["storage"] = "TechAPI"
    setf("battery", plausible("battery", tech("battery_mah")), off.get("battery") if off else None,
         lambda a, b: abs(a - b) <= max(10, a * 0.005), lambda v: f"{v} mAh")
    setf("weight", plausible("weight", tech("weight_g")), off.get("weight") if off else None,
         lambda a, b: abs(a - b) <= 1.5, lambda v: f"{v:g} g")
    tdim = mode([(d["dimensions"]["height_mm"], d["dimensions"]["width_mm"], d["dimensions"]["depth_mm"]) for d in rs if d.get("dimensions")])
    odim = tuple(off["dims"]) if off and off.get("dims") else None
    setf("dimensions", plausible("dims", tdim), plausible("dims", odim),
         lambda a, b: all(abs(x - y) <= 0.15 for x, y in zip(a, b)), fmt_dims)
    # Vor 2013: RAM/Speicher aus TechAPI allein sind oft Platzhalter (z. B. "1 GB") -> leer lassen
    if (ty or 2020) < 2013:
        for f_ in ("ram", "storage"):
            if src.get(f_) == "TechAPI":
                out[f_] = None
                src.pop(f_)
    tsize = plausible("display", mode([(d.get("display") or {}).get("size_inch") for d in rs]))
    tres = mode([res_key((d.get("display") or {}).get("resolution")) for d in rs])
    def dshow(v):
        return f"{v:g}\"" + (f", {tres[1]} × {tres[0]}" if tres else "")
    setf("display", tsize, plausible("display", off.get("display")) if off else None, lambda a, b: abs(a - b) <= 0.06, dshow)
    if src.get("display") == "Samsung (offiziell)" and tres:
        src["display"] = "Samsung (offiziell) + TechAPI"
    soc = mode([d.get("soc") for d in rs])
    out["processor"] = soc.replace("-", " ").title().replace("Mediatek ", "MediaTek ") if soc else None
    if soc: src["processor"] = "TechAPI"
    tos = mode([(d.get("os_version") or "").split(".")[0] or None for d in rs]) if not feature else None
    oos = off.get("os") if off else None
    if oos:
        out["androidVersion"] = f"Android {oos}"; src["androidVersion"] = "Samsung (offiziell)"; conf.append("androidVersion")
    elif tos:
        out["androidVersion"] = f"Android {tos}"; src["androidVersion"] = "TechAPI"
    else:
        out["androidVersion"] = None
    ip = off.get("ip") if off else None
    out["ipRating"] = ip or mode([d.get("ip_rating") for d in rs])
    if out["ipRating"]: src["ipRating"] = "Samsung (offiziell)" if ip else "TechAPI"
    if ip: conf.append("ipRating")
    camlists = [tuple(sorted([x["mp"] for x in d.get("cameras", []) if x.get("type") != "selfie" and x.get("mp")], reverse=True)) for d in rs]
    camlists = [t for t in camlists if t]
    longest = max((len(t) for t in camlists), default=0)
    cams = mode([t for t in camlists if len(t) == longest])
    out["camera"] = " + ".join(f"{x:g}" for x in cams) + " MP" if cams else None
    if cams: src["camera"] = "TechAPI"
    w = mode([d.get("charging_wired_w") for d in rs])
    out["charging"] = f"{w:g} W Kabel" if w else None
    if w: src["charging"] = "TechAPI"
    con = next((d["connectivity"] for d in rs if d.get("connectivity") and d["connectivity"].get("wifi")), None)
    parts = []
    if con:
        parts.append(str(con["wifi"]).split("|")[0].split(",")[0].strip())
        if con.get("bluetooth"):
            bt = str(con["bluetooth"]).split("|")[0].split(",")[0].strip()
            parts.append(bt if bt.lower().startswith("bluetooth") else f"Bluetooth {bt}")
        if con.get("nfc") is True: parts.append("NFC")
    out["connectivity"] = " · ".join(parts) or None
    if parts: src["connectivity"] = "TechAPI"
    colors = (off or {}).get("colors") or []
    if colors:
        src["availableColors"] = "Samsung (offiziell)"; conf.append("availableColors")

    best = max(rs, key=lambda d: sum(1 for v in d.values() if v not in (None, [], "")))
    eu_codes = sorted(c for c in mdl["codes"] if is_eu(FAM.match(c).group(1), c[len(FAM.match(c).group(1)):]))
    return {
        "id": f"samsung/{key}", "manufacturer": "Samsung", "model": mdl["name"],
        "modelCodes": sorted(mdl["codes"]), "releaseYear": out["releaseYear"], "deviceType": dtype,
        "os": "ANDROID" if not feature else "OTHER", "variant": None,
        "display": out["display"], "processor": out["processor"], "ram": out["ram"], "storage": out["storage"],
        "camera": out["camera"], "battery": out["battery"], "charging": out["charging"],
        "androidVersion": out["androidVersion"], "dimensions": out["dimensions"], "weight": out["weight"],
        "ipRating": out["ipRating"], "connectivity": out["connectivity"], "availableColors": colors,
        "updatesUntil": None, "confirmed": conf, "fieldSources": src,
        "sources": [s for s in [
            {"name": "Samsung", "url": off["url"], "license": "Herstellerangaben (Fakten)"} if off else None,
            {"name": "TechAPI", "url": f"{TECHAPI_REPO}/blob/main/{best['_file']}", "license": "CC BY-SA 4.0",
             "attribution": "Data from TechAPI"}] if s],
        "note": "Europäische Modellnummern: " + ", ".join(eu_codes[:8]),
        "updated": today,
    }


def write_all(recs, out_root, covered_codes, covered_names=()):
    models = build_samsung_eu(recs, out_root, covered_codes, covered_names)
    offs = official_auto()
    today = datetime.date.today().isoformat()
    index = []
    for key, mdl in sorted(models.items()):
        dev = make_device(key, mdl, offs.get(key), today)
        path = f"devices/samsung/{key}.json"
        with open(os.path.join(out_root, path), "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2); f.write("\n")
        index.append({"id": dev["id"], "manufacturer": "Samsung", "model": dev["model"], "modelCodes": dev["modelCodes"],
                      "releaseYear": dev["releaseYear"], "deviceType": dev["deviceType"], "os": dev["os"], "path": path,
                      "confirmedCount": len(dev["confirmed"])})
    return index, CONFLICTS
