"""Alle übrigen Marken (ausser Apple, Samsung, Google Pixel): ein Modell pro bereinigtem Modellnamen.

Europa-Regel:
  - Hat ein Modell Datensätze mit Marktangabe, muss mindestens einer "Europe" enthalten.
  - Hat ein Modell gar keine Marktangabe, wird es nur bei Marken aufgenommen, die in Europa verkauft werden (EU_BRANDS).
Werte: nur strukturierte TechAPI-Felder (keine GSMArena-Rohdaten). Weichen die Datensätze eines Modells
bei einem Einzelwert (Gewicht, Akku, Display, Masse, Chip) voneinander ab, bleibt das Feld leer
("lieber leer als falsch") und landet in review/conflicts.json. Nur eine Quelle -> nichts in confirmed[].
Offizielle Herstellerwerte (official_<marke>.py, falls vorhanden) überschreiben TechAPI.
"""
import collections, datetime, glob, importlib, json, os, re

from build import plausible, fmt_gb, fmt_storage, fmt_dims, res_key, TECHAPI_REPO

SKIP_BRANDS = {"apple", "samsung"}

EU_BRANDS = set("""acer alcatel allview archos asus benefon benq benq-siemens bittium blackberry blackview bq bush
caterpillar crosscall cubot doogee doro emporia energizer ericsson fairphone fly fujitsu-siemens general-mobile gigaset
google hagenuk hisense hmd honor hp htc huawei i-mate inq jolla kruger-matz lenovo lg maxcom medion meizu microsoft
mitsubishi mobira motorola myphone neffos ngm nokia nothing nubia o2 oneplus oppo orange oukitel palm panasonic philips
planet-computers poco prestigio qtek realme redmi sagem sendo siemens sonim sony sony-ericsson t-mobile tcl trekstor
ulefone umidigi unihertz vertu vivo vodafone volla wiko wileyfox xiaomi yota zte""".split())

BRAND_NAME = {"lg": "LG", "htc": "HTC", "zte": "ZTE", "tcl": "TCL", "hmd": "HMD", "bq": "BQ", "ngm": "NGM",
              "sony-ericsson": "Sony Ericsson", "benq-siemens": "BenQ-Siemens", "benq": "BenQ", "oneplus": "OnePlus",
              "t-mobile": "T-Mobile", "o2": "O2", "hp": "HP", "i-mate": "i-mate", "inq": "INQ", "poco": "POCO",
              "fujitsu-siemens": "Fujitsu Siemens", "general-mobile": "General Mobile", "myphone": "myPhone",
              "planet-computers": "Planet Computers", "kruger-matz": "Kruger&Matz", "realme": "realme",
              "blackberry": "BlackBerry", "caterpillar": "Cat"}
# Marken, die nur mit Europa-Marktangabe aufgenommen werden (sonst oft nur China/Indien/USA)
REGION_REQUIRED = set("""vivo oppo huawei honor xiaomi redmi poco realme meizu zte nubia oneplus lenovo coolpad tcl hisense
haier doogee ulefone blackview umidigi oukitel cubot unihertz infinix tecno asus acer dell""".split())
# Netzbetreiber/Länder ausserhalb Europas im Namen
NON_EU = re.compile(r"\b(verizon|sprint|at&t|at&amp;t|boost|cricket|metropcs|metro\s?pcs|virgin mobile|us cellular|uscellular|tracfone|"
                    r"straight talk|nextel|alltel|docomo|softbank|kddi|au|willcom|y!?mobile|rakuten|telstra|optus|bell|rogers|"
                    r"telus|claro|china|unicom|telecom|cmcc|jio|xfinity|spectrum|visible|consumer cellular|"
                    r"cn|us|jp|kr|in|latam|br|mx|na|tw|hk)\b", re.I)
JP_KR_US_CODE = re.compile(r"^([A-Z]{1,2}\d{3}i[A-Z]*|[A-Z]{1,2}-\d{2}[A-Z]|\d{3}[A-Z]{1,2}|F\d{3}[LKS]|"
                           r"(VS|LS|MS|AS|US|VM|VN|LN|UN|AX|UX|CX|LX|MN|SCH|SPH|KX|SC|SH|SO|SHV|VX)\d{2,4}[A-Z]?)$")
NOT_PHONE = re.compile(r"\b(tab|tablet|pad|mediapad|matepad|book|transformer|watch|smartwatch|band|glass|tv|router|hotspot|modem|dongle|"
                       r"mifi|pc|laptop|notebook|kids watch)\b", re.I)
# Untermarken -> Hersteller
PARENT = {"redmi": "xiaomi", "poco": "xiaomi"}

CUT = re.compile(r"\b(standard|premium|pemium|deluxe|top|basic|edition|dual|sim|global|td-lte|lte-a|lte|wcdma|umts|gsm|cdma|"
                 r"hspa\+?|eu|emea|in|cn|jp|us|na|latam|apac|ru|kr|tw|hk|uk|de|fr|it|es|au|my|id|th|vn|ph|"
                 r"\d+\s?(gb|tb)|xlte|wimax|cdma2000|ev-do|evdo)\b", re.I)
COLORS = {"black", "white", "green", "blue", "red", "gold", "silver", "purple", "pink", "grey", "gray", "base", "special"}
CODE = re.compile(r"^[A-Z0-9][A-Z0-9-]{4,}$")


def brand_label(b):
    return BRAND_NAME.get(b, b.replace("-", " ").title())


KEEP_PAREN = re.compile(r"\((\d+[a-z]?( plus| pro| lite)?|\d{4}|[1-9](st|nd|rd|th) gen)\)", re.I)


def clean_name(name, brand):
    n = KEEP_PAREN.sub(lambda m: "§" + m.group(1) + "§", name)
    n = re.sub(r"\(.*?\)", " ", n).replace("§(", "(")
    n = re.sub(r"§(.*?)§", r"(\1)", n)
    n = re.sub(r"\s+", " ", n).strip()
    m = CUT.search(n)
    if m and m.start() > 0:
        n = n[:m.start()]
    toks = n.split()
    # Modellcode am Ende (z. B. M2007J3SY, 22101316UP) entfernen
    while len(toks) > 1 and CODE.match(toks[-1]) and re.search(r"\d", toks[-1]) and re.search(r"[A-Z]", toks[-1]) \
            and len(toks[-1]) >= 7:
        toks.pop()
    while len(toks) > 1 and toks[-1].lower() in COLORS:
        toks.pop()
    n = " ".join(toks).strip(" -/,")
    label = brand_label(brand)
    for pre in dict.fromkeys([label, brand.replace("-", " "), "Xiaomi", "Google"]):
        if n.lower().startswith(pre.lower() + " "):
            n = n[len(pre) + 1:]
    if brand in ("redmi", "poco") and not n.lower().startswith(brand):
        n = f"{brand_label(brand) if brand == 'poco' else 'Redmi'} {n}"
    if brand in ("lg", "motorola", "zte", "alcatel", "sony"):
        t = n.split()
        cp = re.compile(r"[A-Z]{1,3}\d{3,4}[A-Z]{0,2}")
        if len(t) > 1 and cp.fullmatch(t[0]) and not cp.fullmatch(t[1]):
            t = t[1:]
        if len(t) > 1 and cp.fullmatch(t[-1]) and not cp.fullmatch(t[0]):
            t = t[:-1]
        n = " ".join(t)
    if brand == "xiaomi":
        n = re.sub(r"^Mi (1[2-9])", r"Xiaomi \1", n)
    if re.match(r"^\d", n) or len(n) <= 2:
        n = f"{label if brand not in PARENT else 'Xiaomi'} {n}"
    return n.strip()


def norm(n):
    return re.sub(r"[^a-z0-9+]", "", n.lower())


def regions(d):
    r = d.get("market_regions")
    if not r:
        return None
    return r if isinstance(r, str) else " , ".join(r)


def os_info(d):
    o = (d.get("os") or "").lower()
    if o.startswith("android"): return "ANDROID"
    if "harmony" in o: return "HARMONYOS"
    if "windows" in o: return "WINDOWS"
    if "symbian" in o: return "SYMBIAN"
    if "blackberry" in o: return "BLACKBERRY"
    if "kaios" in o: return "KAIOS"
    if o in ("bada", "tizen", "sailfish os", "firefox os", "ubuntu touch", "palm os", "linux", "motomagx"):
        return o.split()[0].upper()
    return None


def mode_ok(vals, tol):
    """Einziger Wert innerhalb Toleranz -> häufigster Wert, sonst Konflikt (None, True)."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, False
    c = collections.Counter(vals).most_common()
    best = c[0][0]
    if all(tol(best, v) for v in vals):
        return best, False
    return None, True


def load_official(brand):
    try:
        return getattr(importlib.import_module(f"official_{brand.replace('-', '_')}"), "OFFICIAL", {})
    except ImportError:
        return {}


def build_generic(tech_root, out_root, skip_names):
    today = datetime.date.today().isoformat()
    groups = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(tech_root, "data/smartphone/*/*/*.json"))):
        brand = f.split(os.sep)[-3]
        if brand in SKIP_BRANDS:
            continue
        d = json.load(open(f, encoding="utf-8"))
        if brand == "google" and "pixel" in d["name"].lower() and "pixel c" != d["name"].lower():
            continue
        if brand == "google" and d["name"].lower() == "pixel c":
            continue  # Tablet
        if d["name"] == d["name"].lower():
            continue  # unsauberer Datensatz
        d["_path"] = os.path.relpath(f, tech_root)
        if NON_EU.search(re.sub(r"\(.*?\)", "", d["name"])) and not regions(d):
            continue
        maker = PARENT.get(brand, brand)
        name = clean_name(d["name"], brand)
        for b2 in ("realme", "honor", "redmi", "poco", "oneplus"):
            if brand != b2 and name.lower().startswith(b2 + " "):
                maker = PARENT.get(b2, b2)
                name = clean_name(name, b2) if b2 in ("redmi", "poco") else name[len(b2) + 1:]
                if re.match(r"^\d", name): name = f"{brand_label(b2)} {name}"
                brand = b2
        if not name or norm(name) in skip_names or NOT_PHONE.search(name):
            continue
        if any(JP_KR_US_CODE.match(t) for t in name.split()):
            continue
        groups[(maker, norm(name))].append((name, brand, d))

    # Basisname ohne "5G"/"4G", wenn es einen gleichnamigen Basisdatensatz gibt (Xperia 1 III 5G -> Xperia 1 III)
    base = {k for k, recs in groups.items() if any(not CUT.search(re.sub(r"\(.*?\)", "", d["name"])) for _, _, d in recs)}
    for k in list(groups):
        maker, key = k
        if k in base:
            continue
        for suf in ("4gnfc", "5g", "4g", "nfc"):
            if key.endswith(suf) and (maker, key[:-len(suf)]) in base and key != "pocox3nfc":
                tgt = (maker, key[:-len(suf)])
                groups[tgt] += [(re.sub(r"(\s?[54]G)?(\s?NFC)?$", "", n, flags=re.I), b, d) for n, b, d in groups.pop(k)]
                break
    index, conflicts = [], []
    used_ids = set()
    for (maker, key), recs in sorted(groups.items()):
        regs = [regions(d) for _, _, d in recs]
        known = [r for r in regs if r]
        brands = {b for _, b, _ in recs}
        if known:
            if not any("europe" in r.lower() for r in known):
                continue
        elif not (brands & EU_BRANDS) or (brands & REGION_REQUIRED):
            continue
        else:
            ys = [int(d["release_date"][:4]) for _, _, d in recs if (d.get("release_date") or "")[:4].isdigit()]
            if ys and min(ys) >= 2016:
                continue  # neuere Modelle ohne jede Marktangabe: Europa nicht belegt
        name = collections.Counter(n for n, _, _ in recs).most_common(1)[0][0]
        ds = [d for _, _, d in recs]
        # mehrere Generationen mit gleichem Namen (z. B. "Moto G" 2013/2014) nicht vermischen: nur jüngste Jahresgruppe +/-1
        years = sorted({int(d["release_date"][:4]) for d in ds if d.get("release_date") and d["release_date"][:4].isdigit()})
        if years and years[-1] - years[0] > 2:
            first = years[0]
            ds = [d for d in ds if not d.get("release_date") or int(d["release_date"][:4]) <= first + 1]
            years = [y for y in years if y <= first + 1]
        os_ = collections.Counter(os_info(d) for d in ds).most_common(1)[0][0]
        sizes = [plausible("display", (d.get("display") or {}).get("size_inch")) for d in ds]
        size, c_size = mode_ok(sizes, lambda a, b: abs(a - b) <= 0.06)
        feature = os_ not in ("ANDROID", "HARMONYOS", "WINDOWS", "SYMBIAN", "BLACKBERRY", "BADA", "TIZEN", "SAILFISH",
                              "FIREFOX", "UBUNTU", "PALM", "LINUX", "MOTOMAGX") \
            and (size is None or size < 3.2)
        dtype = "FEATURE" if feature else "PHONE"
        if size and size >= 7.0 and "fold" not in name.lower():
            continue  # Tablet
        out, src, conf_fields = {}, {}, []
        did = f"{maker}/{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}"
        if did in used_ids:
            continue
        used_ids.add(did)

        def note(field, bad):
            if bad:
                conflicts.append({"id": did, "field": field, "techapi": "Datensätze widersprechen sich"})

        y = years[0] if years and plausible("year", years[0]) else None
        rams = sorted({d["ram_gb"] for d in ds if plausible("ram", d.get("ram_gb"), dtype)})
        ram_max = 0.5 if (y or 0) < 2010 else 2 if (y or 0) < 2013 else 32
        rams = [x for x in rams if x <= ram_max]
        if (y or 0) < 2012 and rams == [1]:
            rams = []  # TechAPI-Platzhalter "1 GB" bei alten Handys
        if dtype == "FEATURE":
            rams = []
        stos = sorted({x for d in ds for x in (d.get("storage_options_gb") or []) if 0 < x <= 2048})
        if dtype == "PHONE" and (y or 0) >= 2013:
            stos = [x for x in stos if x >= 8]
        if dtype == "FEATURE":
            stos = [x for x in stos if x < 1]
        if (y or 0) < 2013:
            stos = []  # ältere Modelle: Speicherangaben in TechAPI oft vermischt (Speicherkarte, Varianten)
        stos = [1024 if x == 1000 else 2048 if x == 2000 else x for x in stos]
        if stos and rams:
            stos = [x for x in stos if not (x in rams and max(stos) >= 4 * x)] or stos
        bat, cb = mode_ok([plausible("battery", d.get("battery_mah")) for d in ds], lambda a, b: abs(a - b) <= max(10, a * .01))
        wt, cw = mode_ok([plausible("weight", d.get("weight_g")) for d in ds], lambda a, b: abs(a - b) <= 1.5)
        dims = [plausible("dims", (x.get("height_mm"), x.get("width_mm"), x.get("depth_mm"))) if (x := d.get("dimensions")) and None not in (x.get("height_mm"), x.get("width_mm"), x.get("depth_mm")) else None for d in ds]
        dm, cd = mode_ok(dims, lambda a, b: all(abs(p - q) <= .2 for p, q in zip(a, b)))
        socs = [d.get("soc") for d in ds if d.get("soc") and d["soc"] not in ("unknown", "none")]
        soc, cs = mode_ok(socs, lambda a, b: a == b)
        resl = [res_key((d.get("display") or {}).get("resolution")) for d in ds]
        res, cr = mode_ok(resl, lambda a, b: a == b)
        for f_, b_ in (("display", c_size or cr), ("battery", cb), ("weight", cw), ("dimensions", cd), ("processor", cs)):
            note(f_, b_)
        panel = collections.Counter((d.get("display") or {}).get("type") for d in ds if (d.get("display") or {}).get("type")).most_common(1)
        disp = None
        pn = ""
        if size and not c_size:
            pn = re.sub(r"\s*display$", "", panel[0][0], flags=re.I) if panel else ""
            disp = f"{size:g}\"" + (f" {pn}" if pn else "") + (f", {res[1]} × {res[0]}" if res and not cr else "")
        osv = collections.Counter((d.get("os_version") or "").split(".")[0] for d in ds if d.get("os_version")).most_common(1)
        osname = {"ANDROID": "Android", "HARMONYOS": "HarmonyOS", "WINDOWS": None, "SYMBIAN": "Symbian"}.get(os_)
        startv = f"{osname} {osv[0][0]}" if osname and osv else None
        best = max(ds, key=lambda d: (len(d.get("cameras") or []), bool(d.get("connectivity")), d.get("charging_wired_w") or 0))
        rear = sorted([c["mp"] for c in best.get("cameras") or [] if c.get("type") != "selfie" and c.get("mp")], reverse=True)
        w, wl = best.get("charging_wired_w"), best.get("charging_wireless_w")
        con = best.get("connectivity") or {}
        parts = []
        wifi = con.get("wifi") or con.get("wlan")
        if wifi: parts.append(str(wifi).split("|")[0].split(",")[0].strip())
        if con.get("bluetooth"):
            bt = str(con["bluetooth"]).split("|")[0].split(",")[0].strip()
            parts.append(bt if bt.lower().startswith("bluetooth") else f"Bluetooth {bt}")
        if con.get("nfc") is True: parts.append("NFC")
        if con.get("usb"): parts.append(str(con["usb"]).split("|")[0].strip())
        ips = [d.get("ip_rating") for d in ds if d.get("ip_rating")]
        ip, ci = mode_ok(ips, lambda a, b: a == b)
        codes = sorted({c for d in ds for c in re.findall(r"\b([A-Z0-9]{2,}[A-Z0-9-]*\d[A-Z0-9-]*)\b", re.sub(r"\(.*?\)", "", d["name"]))
                        if len(c) >= 5 and re.search(r"[A-Z]", c) and not re.fullmatch(r"\d+GB|\d+TB|TD-LTE|LTE-A", c)})
        codes = [c for c in codes if norm(c) not in norm(name)]
        dev = {
            "id": did, "manufacturer": brand_label(maker), "model": name, "modelCodes": codes,
            "releaseYear": y, "deviceType": dtype, "os": os_, "variant": None,
            "display": disp,
            "processor": soc.replace("-", " ").title().replace("Snapdragon", "Snapdragon") if soc and not cs else None,
            "ram": " / ".join(fmt_gb(x) for x in rams) or None,
            "storage": fmt_storage(stos),
            "camera": " + ".join(f"{x:g}" for x in rear) + " MP" if rear else None,
            "battery": f"{bat} mAh" if bat else None,
            "charging": " · ".join(x for x in [f"{w:g} W Kabel" if w else None, f"{wl:g} W kabellos" if wl else None] if x) or None,
            "androidVersion": startv,
            "dimensions": fmt_dims(dm) if dm else None,
            "weight": f"{wt:g} g" if wt else None,
            "ipRating": ip if not ci else None,
            "connectivity": " · ".join(parts) or None,
            "availableColors": [], "updatesUntil": None, "confirmed": conf_fields,
        }
        for k in ("display", "processor", "ram", "storage", "camera", "battery", "charging", "androidVersion",
                  "dimensions", "weight", "ipRating", "connectivity"):
            if dev[k]: src[k] = "TechAPI"
        if y: src["releaseYear"] = "TechAPI"
        dev["fieldSources"] = src
        dev["markets"] = sorted({x.strip() for r in known for x in r.split(",") if x.strip()}) or None
        main = max(ds, key=lambda d: (bool(d.get("cameras")), bool(d.get("display")), -len(d["name"])))
        dev["sources"] = [{"name": "TechAPI", "url": f"{TECHAPI_REPO}/blob/main/{main['_path']}",
                           "license": "CC BY-SA 4.0", "attribution": "Data from TechAPI"}]
        dev["updated"] = today
        tvals = dict(dims=dm if not cd else None, weight=wt, size=size if not c_size else None,
                                    res=res if not cr else None, ram=rams, sto=stos, bat=bat, soc=soc if not cs else None,
                                    android=osv[0][0] if osv else None, ip=dev["ipRating"], panel=pn if size else "")
        raw = load_raw(maker).get(canon(did.split("/", 1)[1]))
        if raw:
            apply_raw(dev, raw, tvals, MISMATCH)
        w = WIKI.get(did)
        if w:
            apply_wiki(dev, w, tvals, conflicts)
        path = f"devices/{did}.json"
        os.makedirs(os.path.join(out_root, "devices", maker), exist_ok=True)
        with open(os.path.join(out_root, path), "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2); f.write("\n")
        index.append({"id": did, "manufacturer": dev["manufacturer"], "model": name, "modelCodes": codes,
                      "releaseYear": y, "deviceType": dtype, "os": os_, "path": path,
                      "confirmedCount": len(dev["confirmed"])})
    return index, conflicts


MISMATCH = []
ORIGIN = {"xiaomi": "https://www.mi.com", "oneplus": "https://www.oneplus.com", "sony": "https://www.sony.com",
          "motorola": "https://www.motorola.com", "nokia": "https://www.hmd.com", "hmd": "https://www.hmd.com",
          "fairphone": "https://www.fairphone.com", "nothing": "https://nothing.tech", "honor": "https://www.honor.com",
          "realme": "https://www.realme.com", "oppo": "https://www.oppo.com", "vivo": "https://www.vivo.com",
          "huawei": "https://consumer.huawei.com", "asus": "https://www.asus.com", "zte": "https://www.ztedevices.com"}
_RAW = {}


def canon(slug):
    s = re.sub(r"-(\d+(st|nd|rd|th)-gen)(?=-|$)", "", slug)
    for _ in range(3):
        s = re.sub(r"-(5g|4g|nfc|base|20\d\d)(?=-|$)", "", s)
    s = re.sub(r"^mi-(1[2-9])", r"xiaomi-\1", s)
    s = s.replace("pocophone-poco-", "poco-")
    return s.replace("-", "")


def load_raw(maker):
    if maker not in _RAW:
        _RAW[maker] = {}
        p = os.path.join(os.path.dirname(__file__), "official_raw", f"{maker}.txt")
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                if not line.strip() or line.startswith("#"):
                    continue
                f = line.rstrip("\n").split("|")
                f += [""] * (16 - len(f))
                num = lambda x: float(x) if x else None
                lst = lambda x: sorted({float(v) for v in x.split("/") if v}) if x else None
                k = f[0]
                if k.startswith(maker + "-") and re.match(r"[a-z]", k[len(maker) + 1:]):
                    k = k[len(maker) + 1:]
                _RAW[maker][canon(k)] = dict(url=ORIGIN.get(maker, "") + f[1],
                    dims=plausible("dims", (num(f[2]), num(f[3]), num(f[4]))) if f[2] and f[3] and f[4] else None, weight=num(f[5]),
                    size=num(f[6]), res=res_key(f[7]) if f[7] else None, ram=lst(f[8]), sto=lst(f[9]), bat=num(f[10]),
                    soc=f[11] or None, android=f[12] or None, ip=f[13] or None, wired=num(f[14]), wireless=num(f[15]))
    return _RAW[maker]


def _n(x):
    return re.sub(r"[^a-z0-9+]", "", (x or "").lower().replace("plus", "+"))


def apply_raw(dev, o, t, mismatch):
    """Herstellerwert bestätigt TechAPI (-> confirmed) oder füllt eine Lücke. Bei Widerspruch bleibt TechAPI
    stehen (automatisch gelesene Seiten können Lesefehler enthalten) und der Fall kommt in review/official_mismatch.json."""
    maker = dev["manufacturer"] + " (offiziell)"
    used = False

    def take(field, ov, tv, same, show, prefer=False):
        nonlocal used
        if ov is None:
            return
        if tv is None:
            dev[field] = show(ov); dev["fieldSources"][field] = maker; used = True
        elif same(ov, tv):
            dev[field] = show(ov)
            if field not in dev["confirmed"]:
                dev["confirmed"].append(field)
            dev["fieldSources"][field] = maker + " + TechAPI"; used = True
        else:
            mismatch.append({"id": dev["id"], "field": field, "official": ov, "techapi": tv, "url": o["url"],
                             "used": "official" if prefer else "techapi"})
            if prefer:  # klar beschriftete Werte (Masse, Gewicht, Akku, Zoll): Hersteller gilt
                dev[field] = show(ov); dev["fieldSources"][field] = maker; used = True

    close = lambda tol: (lambda a, b: abs(a - b) <= tol(a))
    take("dimensions", o["dims"], t["dims"], lambda a, b: all(abs(p - q) <= .25 for p, q in zip(a, b)), fmt_dims, True)
    take("weight", o["weight"], t["weight"], close(lambda a: 1.5), lambda v: f"{v:g} g", True)
    take("battery", o["bat"], t["bat"], close(lambda a: max(10, a * .01)), lambda v: f"{int(v)} mAh", True)
    if o["size"] is not None:
        r = o["res"] or t["res"]
        show = lambda v: f"{v:g}\"" + (f" {t['panel']}" if t["panel"] else "") + (f", {r[1]} × {r[0]}" if r else "")
        if t["res"] and o["res"] and o["res"] != t["res"]:
            mismatch.append({"id": dev["id"], "field": "resolution", "official": o["res"], "techapi": t["res"], "url": o["url"]})
        else:
            take("display", o["size"], t["size"], close(lambda a: .06), show, True)
    if dev["deviceType"] != "FEATURE": take("ram", o["ram"], t["ram"] or None, lambda a, b: bool(set(a) & set(b)),
         lambda v: " / ".join(fmt_gb(x) for x in sorted(set(v) | set(t["ram"] or []))))
    take("storage", o["sto"], t["sto"] or None, lambda a, b: bool(set(a) & set(b)),
         lambda v: fmt_storage(sorted(set(v) | set(t["sto"] or []))))
    take("processor", o["soc"], t["soc"], lambda a, b: _n(a).replace("mediatek", "") in _n(b).replace("mediatek", "")
         or _n(b).replace("mediatek", "").replace("qualcomm", "") in _n(a), lambda v: v)
    take("androidVersion", o["android"], t["android"], lambda a, b: a == b, lambda v: f"Android {v}")
    take("ipRating", o["ip"], t["ip"], lambda a, b: a == b, lambda v: v)
    if used:
        dev["sources"].insert(0, {"name": dev["manufacturer"], "url": o["url"], "license": "Herstellerangaben (Fakten)"})


WIKI = json.load(open(os.path.join(os.path.dirname(__file__), "wiki_generic.json"), encoding="utf-8"))


def apply_wiki(dev, w, t, conflicts):
    """Wikipedia-Infobox gegen TechAPI: gleich -> confirmed; Widerspruch -> leer + review/conflicts.json;
    nur Wikipedia -> übernehmen. Felder mit Herstellerwert bleiben unberührt."""
    used = False
    y = dev["releaseYear"] or 0

    def chk(field, wv, tv, same, show):
        nonlocal used
        if wv in (None, [], ()) or "offiziell" in dev["fieldSources"].get(field, ""):
            return
        if tv in (None, [], ()):
            dev[field] = show(wv); dev["fieldSources"][field] = "Wikipedia"; used = True
        elif same(wv, tv):
            if field not in dev["confirmed"]:
                dev["confirmed"].append(field)
            dev["fieldSources"][field] = "TechAPI + Wikipedia"; used = True
        else:
            dev[field] = None; dev["fieldSources"].pop(field, None); used = True
            conflicts.append({"id": dev["id"], "field": field, "wikipedia": wv, "techapi": tv})

    feat = dev["deviceType"] == "FEATURE"
    chk("weight", plausible("weight", w.get("weight")), t["weight"], lambda a, b: abs(a - b) <= 1.5, lambda v: f"{v:g} g")
    wd = w.get("dims")
    chk("dimensions", plausible("dims", tuple(wd)) if wd and len(wd) == 3 else None, t["dims"],
        lambda a, b: all(abs(p - q) <= .3 for p, q in zip(sorted(a), sorted(b))), fmt_dims)
    chk("battery", plausible("battery", w.get("bat")), t["bat"], lambda a, b: abs(a - b) <= max(10, a * .01),
        lambda v: f"{int(v)} mAh")
    ws, wr = plausible("display", w.get("size")), w.get("res")
    if ws and not (wr and t["res"] and tuple(sorted(wr)) != tuple(sorted(t["res"]))):
        r = tuple(sorted(wr)) if wr else t["res"]
        chk("display", ws, t["size"], lambda a, b: abs(a - b) <= .06,
            lambda v: f"{v:g}\"" + (f" {t['panel']}" if t["panel"] else "") + (f", {r[1]} × {r[0]}" if r else ""))
    ram_max = 0.5 if y < 2010 else 2 if y < 2013 else 32
    wram = [x for x in (w.get("ram") or []) if 0 < x <= ram_max] if not feat else []
    chk("ram", wram, t["ram"], lambda a, b: bool(set(a) & set(b)),
        lambda v: " / ".join(fmt_gb(x) for x in sorted(v)))
    if y >= 2013 and not feat:
        wsto = [x for x in (w.get("sto") or []) if 8 <= x <= 2048]
        chk("storage", wsto, t["sto"], lambda a, b: bool(set(a) & set(b)), fmt_storage)
    if w.get("android") and dev["os"] == "ANDROID":
        chk("androidVersion", str(w["android"]), t["android"], lambda a, b: a == b, lambda v: f"Android {v}")
    if w.get("soc") and t["soc"]:
        a, b = _n(w["soc"]), _n(t["soc"]).replace("qualcomm", "").replace("mediatek", "")
        if b and b in a:
            if "processor" not in dev["confirmed"]:
                dev["confirmed"].append("processor")
            if "offiziell" not in dev["fieldSources"].get("processor", ""):
                dev["fieldSources"]["processor"] = "TechAPI + Wikipedia"
            used = True
    if used:
        dev["sources"].append({"name": "Wikipedia", "url": "https://en.wikipedia.org/wiki/" + w["t"].replace(" ", "_"),
                               "license": "CC BY-SA 4.0"})


def apply_official(dev, off):
    """off: dict Feld -> Text (bereits formatiert) + 'url' + 'maker'. Gleicher Wert wie TechAPI -> confirmed."""
    maker = off.get("maker", dev["manufacturer"] + " (offiziell)")
    for k, v in off.items():
        if k in ("url", "maker") or v in (None, "", []):
            continue
        if dev.get(k) and norm(str(dev[k])) == norm(str(v)):
            dev["confirmed"].append(k); dev["fieldSources"][k] = maker + " + TechAPI"
        else:
            dev["fieldSources"][k] = maker
        dev[k] = v
    dev["sources"].insert(0, {"name": dev["manufacturer"], "url": off["url"], "license": "Herstellerangaben (Fakten)"})
