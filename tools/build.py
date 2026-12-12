#!/usr/bin/env python3
"""Baut die OneMobile-Specs-Datenbank aus TechAPI + Wikipedia.

Aufruf:  python3 build.py <TechAPI-Ordner> <Ausgabe-Repo-Ordner>

Regeln:
- Stimmen TechAPI und Wikipedia überein  -> Wert + Feld in confirmed[]
- Nur eine Quelle hat einen Wert          -> Wert, aber NICHT in confirmed[]
- Widerspruch                             -> Feld bleibt leer (null), Eintrag in review/conflicts.json
- Plausibilitätsfilter verwirft unmögliche Werte vor dem Abgleich.
"""
import datetime, glob, json, os, re, sys
sys.modules.setdefault("build", sys.modules[__name__])  # gleiches Modul für build_samsung

sys.path.insert(0, os.path.dirname(__file__))
from wiki_apple import APPLE
from official_apple import load as load_official_apple
OFFICIAL = load_official_apple()

TECHAPI_REPO = "https://github.com/GetTechAPI/TechAPI"
SCHEMA_VERSION = 1

# Abweichende Dateinamen in TechAPI
TECH_SLUG = {"iphone-se-2nd-gen": "iphone-se-2020"}
# Wikipedia nennt zwei Akkuwerte (physische SIM / nur eSIM) – beide gelten als Treffer
BATTERY_ALT = {"iphone-17-pro": 4252, "iphone-17-pro-max": 5088, "iphone-18-pro": 4288, "iphone-18-pro-max": 5567}


# ---------- Plausibilität ----------
def plausible(field, v, device_type="PHONE"):
    if v is None:
        return None
    ok = {
        "ram": lambda x: 0 < x <= 32 and device_type != "FEATURE",
        "battery": lambda x: 300 <= x <= 12000,
        "weight": lambda x: 50 <= x <= 500,
        "display": lambda x: 1.0 <= x <= 10.0,
        "dims": lambda t: all(3 <= a <= 260 for a in t) and len(t) == 3,
        "storage": lambda s: all(0 < a <= 4096 for a in s) and len(s) > 0,
        "year": lambda y: 1990 <= y <= datetime.date.today().year + 1,
    }.get(field)
    return v if ok is None or ok(v) else None


# ---------- Formatierung ----------
def fmt_gb(x):
    if x is None:
        return None
    if x < 1:
        return f"{int(round(x * 1024))} MB"
    if x >= 1024:
        return f"{x / 1024:g} TB"
    return f"{x:g} GB"

def fmt_storage(lst):
    return " / ".join(fmt_gb(x) for x in sorted(lst)) if lst else None

def fmt_dims(t):
    return " × ".join(f"{a:g}" for a in t) + " mm" if t else None

def norm_soc(s):
    if not s:
        return None
    s = s.lower().replace("apple ", "").replace("apple-", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def res_key(r):
    if not r:
        return None
    n = sorted(int(x) for x in re.findall(r"\d+", r)[:2])
    return tuple(n) if len(n) == 2 else None

def soc_name(slug):  # apple-a17-pro -> Apple A17 Pro
    parts = slug.split("-")
    out = []
    for p in parts:
        out.append(p.upper() if re.fullmatch(r"[a-z]\d+", p) else p.capitalize())
    return " ".join(out)


# ---------- TechAPI laden ----------
def load_techapi(root):
    base, variants = {}, []
    for f in glob.glob(os.path.join(root, "data/smartphone/apple/**/*.json"), recursive=True):
        d = json.load(open(f))
        if "iphone" not in d["name"].lower():
            continue
        if re.search(r"\bA\d{4}\b", d["name"]):
            variants.append(d)
        else:
            base[d["slug"]] = d
    return base, variants

VARIANTS = {}

def variant_mode(key, field):
    """Häufigster Wert eines Felds in den TechAPI-Einzeldatensätzen (pro Modellnummer)."""
    vals = [v.get(field) for v in VARIANTS.get(key, []) if v.get(field) is not None]
    if not vals:
        return None
    return max(set(vals), key=vals.count)


def model_codes(variants, models):
    """A-Nummern aus den TechAPI-Variantendatensätzen den Modellen zuordnen."""
    names = sorted(((m["name"].lower().split(" (")[0], m["key"]) for m in models), key=lambda x: -len(x[0]))
    codes = {m["key"]: set() for m in models}
    for d in variants:
        n = re.sub(r"^apple ", "", d["name"].lower())
        n = re.sub(r"\b(5g|uw|cdma|gsm)\b", " ", n)
        n = re.sub(r"\s+", " ", n).strip()
        year = int((d.get("release_date") or "0")[:4])
        key = None
        if n.startswith("iphone se"):
            key = "iphone-se-1st-gen" if year < 2019 else "iphone-se-2nd-gen" if year < 2022 else "iphone-se-3rd-gen"
        else:
            for nm, k in names:
                if n.startswith(nm) and (len(n) == len(nm) or not n[len(nm)].isalnum()):
                    key = k
                    break
        if key:
            codes[key].update(re.findall(r"\bA\d{4}\b", d["name"]))
            VARIANTS.setdefault(key, []).append(d)
    # Eine Modellnummer, die bei mehreren Modellen auftaucht, ist unsicher -> weglassen
    seen = {}
    for k, v in codes.items():
        for c in v:
            seen[c] = seen.get(c, 0) + 1
    return {k: sorted(c for c in v if seen[c] == 1) for k, v in codes.items()}


# ---------- Abgleich ----------
def compare(m, t, codes):
    conf, conflicts = [], []
    out = {}
    src = {}

    def decide(field, w, tv, same, show, tv_alt=None):
        w, tv = (w if w not in ([], "") else None), (tv if tv not in ([], "") else None)
        if tv is None and tv_alt is not None:
            tv = tv_alt
        if w is not None and tv is not None:
            if same(w, tv) or (tv_alt is not None and same(w, tv_alt)):
                conf.append(field)
                src[field] = "TechAPI + Wikipedia"
                out[field] = show(w)
            else:
                out[field] = None
                conflicts.append({"field": field, "wikipedia": w, "techapi": tv,
                                  "techapiVariants": tv_alt})
        else:
            out[field] = show(w if w is not None else tv) if (w is not None or tv is not None) else None
            if out[field] is not None:
                src[field] = "Wikipedia" if w is not None else "TechAPI"
        return out[field]

    dtype = "PHONE"
    key = m["key"]
    su = set(t.get("storage_options_gb") or [])
    for v in VARIANTS.get(key, []):
        su.update(v.get("storage_options_gb") or [])
    storage_union = plausible("storage", sorted(su)) if su else None
    # Jahr
    wy = plausible("year", int(m["released"][:4]))
    ty = plausible("year", int(t["release_date"][:4])) if t.get("release_date") else None
    decide("releaseYear", wy, ty, lambda a, b: a == b, lambda v: v)

    # RAM
    decide("ram", plausible("ram", m["ram_gb"], dtype), plausible("ram", t.get("ram_gb"), dtype),
           lambda a, b: abs(a - b) < 0.01, fmt_gb, plausible("ram", variant_mode(key, "ram_gb"), dtype))

    # Speicher
    decide("storage", plausible("storage", m["storage_gb"]), plausible("storage", t.get("storage_options_gb")),
           lambda a, b: sorted(a) == sorted(b), fmt_storage, storage_union or None)

    # Akku
    alt = BATTERY_ALT.get(m["key"])
    def bat_same(a, b):
        return abs(a - b) <= max(10, a * 0.005) or (alt is not None and abs(alt - b) <= 10)
    def bat_show(v):
        return f"{v} mAh" + (f" (nur eSIM: {alt} mAh)" if alt else "")
    decide("battery", plausible("battery", m["battery_mah"]), plausible("battery", t.get("battery_mah")), bat_same, bat_show,
           plausible("battery", variant_mode(key, "battery_mah")))

    # Gewicht
    decide("weight", plausible("weight", m["weight_g"]), plausible("weight", t.get("weight_g")),
           lambda a, b: abs(a - b) <= 1.5, lambda v: f"{v:g} g", plausible("weight", variant_mode(key, "weight_g")))

    # Abmessungen
    td = t.get("dimensions")
    tdt = (td["height_mm"], td["width_mm"], td["depth_mm"]) if td else None
    decide("dimensions", plausible("dims", m["dims_mm"]), plausible("dims", tdt),
           lambda a, b: all(abs(x - y) <= 0.15 for x, y in zip(a, b)), fmt_dims)

    # Display
    tdis = t.get("display") or {}
    wsize, tsize = plausible("display", m["display_in"]), plausible("display", tdis.get("size_inch"))
    wres, tres = res_key(m["resolution"]), res_key(tdis.get("resolution"))
    def disp_same(a, b):
        return abs(a - b) <= 0.06 and (wres is None or tres is None or wres == tres)
    def disp_show(v):
        r = wres or tres
        s = f"{v:g}\" {m['panel']}"
        return s + (f", {r[1]} × {r[0]}" if r else "")
    decide("display", wsize, tsize, disp_same, disp_show)

    # Prozessor
    wsoc, tsoc = norm_soc(m["soc"]), norm_soc(t.get("soc"))
    decide("processor", wsoc, tsoc, lambda a, b: a == b,
           lambda v: m["soc"] if m["soc"] and norm_soc(m["soc"]) == v else soc_name("apple-" + v))

    # Betriebssystem: Start aus beiden Quellen, letzte Version nur Wikipedia
    wos = m["os_start"].split(".")[0]
    tos = (t.get("os_version") or "").split(".")[0] or None
    last = f"iOS {m['os_last']}" if m["os_last"] else "aktuell"
    decide("androidVersion", wos, tos, lambda a, b: a == b, lambda v: f"iOS {v} → {last}")

    # IP-Schutz
    decide("ipRating", m["ip"], t.get("ip_rating"), lambda a, b: a == b, lambda v: v)

    # Kamera (Rückseite)
    tcam = sorted([c["mp"] for c in t.get("cameras", []) if c.get("type") != "selfie" and c.get("mp")], reverse=True) or None
    wcam = sorted(m["cam_mp"], reverse=True) if m["cam_mp"] else None
    decide("camera", wcam, tcam, lambda a, b: [round(x) for x in a] == [round(x) for x in b],
           lambda v: " + ".join(f"{x:g}" for x in v) + " MP")

    # Nur eine Quelle
    w, wl = t.get("charging_wired_w"), t.get("charging_wireless_w")
    ch = " · ".join(x for x in [f"{w:g} W Kabel" if w else None, f"{wl:g} W kabellos" if wl else None] if x)
    out["charging"] = ch or None
    con = t.get("connectivity") or {}
    parts = []
    wifi = con.get("wifi") or con.get("wlan")
    if wifi:
        parts.append(wifi.split("|")[0].split(",")[0].strip())
    if con.get("bluetooth"):
        bt = str(con["bluetooth"]).split("|")[0].split(",")[0].strip()
        parts.append(bt if bt.lower().startswith("bluetooth") else f"Bluetooth {bt}")
    if con.get("nfc") is True:
        parts.append("NFC")
    if con.get("usb"):
        parts.append(str(con["usb"]).split("|")[0].strip())
    out["connectivity"] = " · ".join(parts) or None
    if out.get("charging"): src["charging"] = "TechAPI"
    if out.get("connectivity"): src["connectivity"] = "TechAPI"
    if m["colors"]: src["availableColors"] = "Wikipedia"
    out["availableColors"] = m["colors"]
    out["modelCodes"] = codes
    out["_src"] = src
    return out, conf, conflicts


OFFICIAL_CHANGES = []

def overlay_official(key, vals, conf, off, maker, m=None):
    """Herstellerangaben sind massgeblich: sie ersetzen den abgeglichenen Wert."""
    src = vals["_src"]
    def put(field, value, old_cmp=None):
        if value in (None, [], ""):
            return
        old = vals.get(field)
        same = (sorted(old) == sorted(value)) if isinstance(old, list) and isinstance(value, list) else old == value
        if old is not None and old != [] and not same:
            OFFICIAL_CHANGES.append({"id": key, "field": field, "vorher": old, "hersteller": value})
        vals[field] = value
        src[field] = maker
        if field not in conf:
            conf.append(field)
    if off.get("storage"):
        # Ein Apple-Datenblatt beschreibt teils nur eine Ausführung (z. B. ohne 8-GB-Version)
        # -> Herstellerwerte plus die übrigen, von Wikipedia genannten Grössen
        extra = (m or {}).get("storage_gb") or []
        put("storage", fmt_storage(sorted(set(off["storage"]) | set(extra))))
    if off.get("dims"):
        put("dimensions", fmt_dims(off["dims"]))
    if off.get("weight"):
        put("weight", f"{off['weight']:g} g")
    if off.get("display"):
        r = res_key(off.get("res"))
        panel = off.get("panel") or (m or {}).get("panel") or ""
        put("display", f"{off['display']:g}\" {panel}".rstrip() + (f", {r[1]} × {r[0]}" if r else ""))
    if off.get("chip"):
        put("processor", off["chip"])
    if off.get("ip"):
        put("ipRating", off["ip"])
    if off.get("colors"):
        put("availableColors", off["colors"])
    parts = [x for x in [off.get("wifi"), off.get("bt")] if x]
    if parts:
        rest = [p for p in (vals.get("connectivity") or "").split(" · ") if p and not p.lower().startswith(("wi-fi", "wifi", "wlan", "bluetooth", "802.11"))]
        vals["connectivity"] = " · ".join(parts + rest)
        src["connectivity"] = maker + (" + TechAPI" if rest else "")


def build(tech_root, out_root):
    base, variants = load_techapi(tech_root)
    codes = model_codes(variants, APPLE)
    today = datetime.date.today().isoformat()
    index, all_conflicts = [], []
    os.makedirs(os.path.join(out_root, "devices/apple"), exist_ok=True)
    for m in APPLE:
        tslug = TECH_SLUG.get(m["key"], m["key"])
        t = base.get(tslug, {})
        vals, conf, conflicts = compare(m, t, codes[m["key"]])
        off = OFFICIAL.get(m["key"])
        if off:
            overlay_official(f"apple/{m['key']}", vals, conf, off, "Apple (offiziell)", m)
            conflicts = [x for x in conflicts if vals["_src"].get({"dimensions": "dimensions"}.get(x["field"], x["field"])) != "Apple (offiziell)"]
        dev = {
            "id": f"apple/{m['key']}",
            "manufacturer": "Apple",
            "model": m["name"],
            "modelCodes": vals["modelCodes"],
            "releaseYear": vals["releaseYear"],
            "deviceType": "PHONE",
            "os": "IOS",
            "variant": None,
            "display": vals["display"],
            "processor": vals["processor"],
            "ram": vals["ram"],
            "storage": vals["storage"],
            "camera": vals["camera"],
            "battery": vals["battery"],
            "charging": vals["charging"],
            "androidVersion": vals["androidVersion"],
            "dimensions": vals["dimensions"],
            "weight": vals["weight"],
            "ipRating": vals["ipRating"],
            "connectivity": vals["connectivity"],
            "availableColors": vals["availableColors"],
            "updatesUntil": None,
            "confirmed": conf,
            "fieldSources": vals["_src"],
            "sources": [s for s in [
                {"name": "Apple", "url": off["url"], "license": "Herstellerangaben (Fakten)"} if off else None,
                {"name": "TechAPI", "url": f"{TECHAPI_REPO}/blob/main/data/smartphone/apple/{t['release_date'][:4]}/{tslug}.json",
                 "license": "CC BY-SA 4.0", "attribution": "Data from TechAPI"} if t else None,
                {"name": "Wikipedia", "url": m["url"], "license": "CC BY-SA 4.0"},
            ] if s],
            "note": m.get("note"),
            "updated": today,
        }
        path = f"devices/apple/{m['key']}.json"
        with open(os.path.join(out_root, path), "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2)
            f.write("\n")
        filled = sum(1 for k in ["display","processor","ram","storage","camera","battery","charging","androidVersion",
                                 "dimensions","weight","ipRating","connectivity"] if dev[k])
        index.append({"id": dev["id"], "manufacturer": "Apple", "model": dev["model"], "modelCodes": dev["modelCodes"],
                      "releaseYear": dev["releaseYear"], "deviceType": "PHONE", "os": "IOS", "path": path,
                      "confirmedCount": len(conf)})
        for c in conflicts:
            all_conflicts.append({"id": dev["id"], **c})
    from build_samsung import build_samsung
    s_index, s_conf = build_samsung(tech_root, out_root)
    global LAST_SAMSUNG
    LAST_SAMSUNG = s_index
    index += [{k: v for k, v in x.items() if not k.startswith("_")} for x in s_index]
    # alle übrigen in Europa verkauften Samsung-Handys
    from build_samsung import load as load_samsung
    from build_samsung_eu import write_all as write_samsung_eu, norm_model
    from wiki_samsung import SAMSUNG
    covered = set()
    for x in s_index:
        covered |= set(x["modelCodes"])
    eu_index, eu_conf = write_samsung_eu(load_samsung(tech_root), out_root, covered, {norm_model(m["name"]) for m in SAMSUNG})
    index += eu_index
    all_conflicts += eu_conf
    all_conflicts += s_conf
    from build_google import build_google
    g_index, g_conf, g_changes = build_google(tech_root, out_root)
    index += g_index
    all_conflicts += g_conf
    OFFICIAL_CHANGES.extend(g_changes)
    from build_generic import build_generic
    x_index, x_conf = build_generic(tech_root, out_root, set())
    import build_generic as BG
    os.makedirs(os.path.join(out_root, "review"), exist_ok=True)
    with open(os.path.join(out_root, "review/official_mismatch.json"), "w", encoding="utf-8") as f:
        json.dump(BG.MISMATCH, f, ensure_ascii=False, indent=2); f.write("\n")
    index += x_index
    all_conflicts += x_conf
    from details import add_details
    add_details(tech_root, out_root)  # ausführliches Datenblatt pro Gerät
    index.sort(key=lambda x: (x["manufacturer"], x["releaseYear"] or 0, x["model"]))
    idx = {"schemaVersion": SCHEMA_VERSION, "version": today.replace("-", "."), "updated": today,
           "license": "CC BY-SA 4.0", "attribution": "Data from TechAPI (github.com/GetTechAPI/TechAPI) and Wikipedia",
           "count": len(index), "devices": index}
    with open(os.path.join(out_root, "index.json"), "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.makedirs(os.path.join(out_root, "review"), exist_ok=True)
    with open(os.path.join(out_root, "review/official_changes.json"), "w", encoding="utf-8") as f:
        json.dump(OFFICIAL_CHANGES, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.join(out_root, "review/conflicts.json"), "w", encoding="utf-8") as f:
        json.dump(all_conflicts, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return index, all_conflicts


if __name__ == "__main__":
    idx, conf = build(sys.argv[1], sys.argv[2])
    print(len(idx), "Geräte,", len(conf), "Konflikte")
