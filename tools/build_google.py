"""Google Pixel: offizielle Google-Datenblätter zuerst, TechAPI ergänzt (Kamera, Laden, Verbindungen, Modellcodes)."""
import collections, datetime, glob, json, os, re

from build import plausible, fmt_gb, fmt_storage, fmt_dims, res_key, TECHAPI_REPO
from official_google import PIXELS

MAKER = "Google (offiziell)"
STOP = {"5G", "UW", "GLOBAL", "TD-LTE", "JP", "NA", "US", "AU", "PHONE", "WITH"}


def variant_model(name):
    """'Google Pixel 6 Pro 5G Global TD-LTE 128GB GLUOG (Google Raven)' -> ('pixel 6 pro', 'GLUOG')."""
    n = re.sub(r"\(.*?\)", "", name).replace("Google ", "").strip()
    toks = n.split()
    base = []
    for t in toks:
        if t.upper() in STOP or re.fullmatch(r"\d+(GB|TB)", t.upper()):
            break
        base.append(t)
    b = " ".join(base).lower().replace("pixel xl 3", "pixel 3 xl")
    if " 5G " in f" {n} " and b in ("pixel 4a", "pixel 5a"):
        b += " (5g)" if b == "pixel 4a" else ""
    if b == "pixel 5a":
        b = "pixel 5a (5g)"
    codes = [t for t in toks if re.fullmatch(r"G[A-Z0-9]{4}", t) and any(ch.isdigit() for ch in t)]
    return b, (codes[-1] if codes else None)


def load(tech_root):
    recs = {}
    for f in glob.glob(os.path.join(tech_root, "data/smartphone/google/*/*.json")):
        d = json.load(open(f, encoding="utf-8"))
        d["_path"] = os.path.relpath(f, tech_root)
        recs[d["slug"]] = d
    return recs


def build_google(tech_root, out_root):
    recs = load(tech_root)
    today = datetime.date.today().isoformat()
    os.makedirs(os.path.join(out_root, "devices/google"), exist_ok=True)
    names = {p["name"].lower(): p["key"] for p in PIXELS}
    codes = collections.defaultdict(set)
    for d in recs.values():
        b, code = variant_model(d["name"])
        if code and b in names:
            codes[names[b]].add(code)
    owner = collections.Counter(c for s in codes.values() for c in s)

    index, conflicts_all, changes = [], [], []
    for p in PIXELS:
        t = recs.get(p["tech"]) if p["tech"] else None
        t = t or {}
        out, src, conf = {}, {}, []

        def put(field, official, tech, same, show):
            if official is not None:
                out[field] = show(official); src[field] = MAKER
                if tech is not None:
                    if same(official, tech):
                        conf.append(field); src[field] = MAKER + " + TechAPI"
                    else:
                        changes.append({"id": f"google/{p['key']}", "field": field, "official": official, "techapi": tech})
            elif tech is not None:
                out[field] = show(tech); src[field] = "TechAPI"
            else:
                out[field] = None

        ty = int(t["release_date"][:4]) if t.get("release_date") else None
        put("releaseYear", p["year"], plausible("year", ty), lambda a, b: a == b, lambda v: v)

        put("ram", p.get("ram"), plausible("ram", t.get("ram_gb")), lambda a, b: any(abs(b - x) < .01 for x in a),
            lambda v: " / ".join(fmt_gb(x) for x in v) if isinstance(v, list) else fmt_gb(v))
        tsto = t.get("storage_options_gb") or None
        put("storage", p.get("storage"), plausible("storage", tsto), lambda a, b: set(b) <= set(a) or set(a) <= set(b),
            lambda v: fmt_storage(v))
        put("battery", p.get("battery"), plausible("battery", t.get("battery_mah")), lambda a, b: abs(a - b) <= max(10, a * .01),
            lambda v: f"{v} mAh")
        put("weight", p.get("weight"), plausible("weight", t.get("weight_g")), lambda a, b: abs(a - b) <= 1.5,
            lambda v: f"{v:g} g")

        td = t.get("dimensions")
        tdim = plausible("dims", (td["height_mm"], td["width_mm"], td["depth_mm"])) if td else None
        od, oo = p.get("dims"), p.get("open")
        close = lambda x, y: x and y and all(abs(a - b) <= .2 for a, b in zip(sorted(x), sorted(y)))
        def dshow(v):
            if oo:
                return "zugeklappt " + fmt_dims(od) + " · aufgeklappt " + fmt_dims(oo) if v is od else None
            return fmt_dims(v)
        if oo and od is None:
            tdim = None
        put("dimensions", od, tdim, lambda a, b: close(a, b) or close(oo, b), dshow)
        if oo and not od:
            out["dimensions"] = None

        tdisp = t.get("display") or {}
        size = p.get("display")
        tsize = plausible("display", tdisp.get("size_inch"))
        res = res_key(p.get("res")) or res_key(tdisp.get("resolution"))
        panel = p.get("panel") or tdisp.get("type") or ""
        def disp_show(v):
            s = f"{v:g}\" {panel}".strip()
            if res: s += f", {res[1]} × {res[0]}"
            if p.get("hz"): s += f", {p['hz']} Hz"
            if p.get("cover"): s += f" · Aussendisplay {p['cover']:g}\""
            return s
        if p.get("cover"):
            tsize = None  # TechAPI unklar ob Innen- oder Aussendisplay
        put("display", size, tsize, lambda a, b: abs(a - b) <= .06, disp_show)
        if size is None and not tsize and res:
            out["display"] = f"{panel}, {res[1]} × {res[0]}".strip(", "); src["display"] = MAKER

        tsoc = t.get("soc")
        tsoc_n = (tsoc or "").replace("google-", "").replace("qualcomm-", "").replace("-", " ").lower() or None
        def soc_same(a, b):
            a = a.lower().replace("google ", "")
            return b.replace("snapdragon", "snapdragon").replace("msm", "") in a or a.split()[-1] in b
        def soc_show(v):
            if v is p.get("chip"): return v
            return " ".join(w.upper() if re.fullmatch(r"g\d|\d+g", w) else w.capitalize() for w in v.split())
        put("processor", p.get("chip"), tsoc_n, soc_same, soc_show)

        tos = (t.get("os_version") or "").split(".")[0] or None
        oos = (p.get("os") or "").split(".")[0] or None
        put("androidVersion", oos, tos, lambda a, b: a == b, lambda v: f"Android {v if v != oos else p['os']}")
        put("ipRating", p.get("ip"), t.get("ip_rating"), lambda a, b: a == b, lambda v: v)

        rear = sorted([c["mp"] for c in t.get("cameras", []) if c.get("type") != "selfie" and c.get("mp")], reverse=True)
        out["camera"] = " + ".join(f"{x:g}" for x in rear) + " MP" if rear else None
        w, wl = t.get("charging_wired_w"), t.get("charging_wireless_w")
        out["charging"] = " · ".join(x for x in [f"{w:g} W Kabel" if w else None, f"{wl:g} W kabellos" if wl else None] if x) or None
        con = t.get("connectivity") or {}
        wifi = p.get("wifi") or ((con.get("wifi") or con.get("wlan") or "").split("|")[0].split(",")[0].strip() or None)
        bt = p.get("bt")
        if not bt and con.get("bluetooth"):
            b = str(con["bluetooth"]).split("|")[0].split(",")[0].strip()
            bt = b if b.lower().startswith("bluetooth") else f"Bluetooth {b}"
        parts = [x for x in [wifi, bt, "NFC" if con.get("nfc") is True else None,
                             str(con["usb"]).split("|")[0].strip() if con.get("usb") else None] if x]
        out["connectivity"] = " · ".join(parts) or None
        for f in ("camera", "charging"):
            if out[f]: src[f] = "TechAPI"
        if out["connectivity"]:
            src["connectivity"] = MAKER + " + TechAPI" if (p.get("wifi") or p.get("bt")) else "TechAPI"

        mc = sorted(c for c in codes.get(p["key"], ()) if owner[c] == 1)
        dev = {
            "id": f"google/{p['key']}", "manufacturer": "Google", "model": p["name"], "modelCodes": mc,
            "releaseYear": out["releaseYear"], "deviceType": "PHONE", "os": "ANDROID",
            "variant": "Faltbar" if p.get("open") else None,
            "display": out["display"], "processor": out["processor"], "ram": out["ram"], "storage": out["storage"],
            "camera": out["camera"], "battery": out["battery"], "charging": out["charging"],
            "androidVersion": out["androidVersion"], "dimensions": out["dimensions"], "weight": out["weight"],
            "ipRating": out["ipRating"], "connectivity": out["connectivity"], "availableColors": [],
            "updatesUntil": f"{p['updates']} Jahre OS- und Sicherheitsupdates ab Verfügbarkeit (laut Google)" if p.get("updates") else None,
            "confirmed": conf, "fieldSources": src,
            "sources": [{"name": "Google", "url": p["url"], "license": "Herstellerangaben (Fakten)"}],
            "updated": today,
        }
        if p.get("updates"):
            src["updatesUntil"] = MAKER
        if t:
            dev["sources"].append({"name": "TechAPI", "url": f"{TECHAPI_REPO}/blob/main/{t['_path']}",
                                   "license": "CC BY-SA 4.0", "attribution": "Data from TechAPI"})
        path = f"devices/google/{p['key']}.json"
        with open(os.path.join(out_root, path), "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2); f.write("\n")
        index.append({"id": dev["id"], "manufacturer": "Google", "model": dev["model"], "modelCodes": mc,
                      "releaseYear": dev["releaseYear"], "deviceType": "PHONE", "os": "ANDROID", "path": path,
                      "confirmedCount": len(conf)})
    return index, conflicts_all, changes
