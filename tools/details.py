"""Ausführliches Datenblatt pro Gerät (Abschnitte wie bei üblichen Spec-Seiten).

Läuft nach dem Build über alle devices/*.json. Nutzt nur die strukturierten TechAPI-Felder und die bereits
abgeglichenen bzw. offiziellen Werte des Geräts. Die von TechAPI mitgeführten GSMArena-Rohdaten
(raw_gsmarena, raw_phones_2024, raw_source) werden bewusst NICHT verwendet.

Jeder Abschnitt: {"<feld>": {"value": ..., "source": ...}}. Leere Felder fehlen.
"""
import glob, json, os, re

TECH_KEYS = ("display", "cameras", "connectivity", "charging_wired_w", "charging_wireless_w", "variant")


def cam_line(c):
    parts = []
    if c.get("mp"):
        parts.append(f"{c['mp']:g} MP")
    if c.get("aperture"):
        parts.append(f"f/{c['aperture']:g}")
    if c.get("sensor"):
        parts.append(str(c["sensor"]))
    if c.get("ois"):
        parts.append("OIS")
    role = {"main": "Haupt", "wide": "Haupt", "ultrawide": "Ultraweitwinkel", "telephoto": "Tele",
            "periscope": "Periskop-Tele", "macro": "Makro", "depth": "Tiefe", "selfie": "Front"}.get(c.get("type"), c.get("type"))
    return ", ".join(parts) + (f" ({role})" if role and role != "Front" else "") if parts else None


def put(sec, key, value, source):
    if value in (None, "", [], {}):
        return
    sec[key] = {"value": value, "source": source}


def build_specs(dev, t):
    fs = dev.get("fieldSources", {})
    S = {k: {} for k in ("launch", "body", "display", "platform", "memory", "mainCamera", "selfieCamera",
                         "comms", "battery", "misc")}
    src = lambda f: fs.get(f, "")
    put(S["launch"], "year", dev.get("releaseYear"), src("releaseYear"))
    if t.get("release_date") and len(t["release_date"]) == 10 and not t["release_date"].endswith("-01-01"):
        put(S["launch"], "date", t["release_date"], "TechAPI")
    put(S["body"], "dimensions", dev.get("dimensions"), src("dimensions"))
    put(S["body"], "weight", dev.get("weight"), src("weight"))
    put(S["body"], "ipRating", dev.get("ipRating"), src("ipRating"))
    con = t.get("connectivity") or {}
    put(S["body"], "sim", con.get("sim"), "TechAPI")

    d = t.get("display") or {}
    put(S["display"], "summary", dev.get("display"), src("display"))
    put(S["display"], "type", d.get("type"), "TechAPI")
    if d.get("ppi"):
        put(S["display"], "density", f"{d['ppi']:g} ppi", "TechAPI")
    if d.get("refresh_hz"):
        put(S["display"], "refreshRate", f"{d['refresh_hz']:g} Hz", "TechAPI")
    if d.get("brightness_nits"):
        put(S["display"], "brightness", f"{d['brightness_nits']:g} nits", "TechAPI")

    put(S["platform"], "os", {"IOS": "iOS", "ANDROID": "Android", "HARMONYOS": "HarmonyOS", "WINDOWS": "Windows Mobile/Phone",
        "SYMBIAN": "Symbian", "BLACKBERRY": "BlackBerry OS", "KAIOS": "KaiOS", "BADA": "bada", "TIZEN": "Tizen",
        "SAILFISH": "Sailfish OS", "FIREFOX": "Firefox OS", "UBUNTU": "Ubuntu Touch", "PALM": "Palm OS",
        "LINUX": "Linux", "MOTOMAGX": "MOTOMAGX"}.get(dev.get("os"), None), "")
    put(S["platform"], "osVersions", dev.get("androidVersion"), src("androidVersion"))
    put(S["platform"], "chipset", dev.get("processor"), src("processor"))

    put(S["memory"], "ram", dev.get("ram"), src("ram"))
    put(S["memory"], "storage", dev.get("storage"), src("storage"))

    cams = t.get("cameras") or []
    rear = [cam_line(c) for c in cams if c.get("type") != "selfie" and cam_line(c)]
    front = [cam_line(c) for c in cams if c.get("type") == "selfie" and cam_line(c)]
    if rear:
        put(S["mainCamera"], "modules", rear, "TechAPI")
    elif dev.get("camera"):
        put(S["mainCamera"], "modules", [dev["camera"]], src("camera"))
    put(S["selfieCamera"], "modules", front, "TechAPI")

    wifi = con.get("wifi") or con.get("wlan")
    put(S["comms"], "wlan", str(wifi).split("|")[0].strip() if wifi else None, "TechAPI")
    bt = con.get("bluetooth")
    put(S["comms"], "bluetooth", (str(bt) if str(bt).lower().startswith("bluetooth") else f"Bluetooth {bt}") if bt else None, "TechAPI")
    if con.get("nfc") is not None:
        put(S["comms"], "nfc", "Ja" if con.get("nfc") is True else ("Nein" if con.get("nfc") is False else str(con["nfc"])), "TechAPI")
    put(S["comms"], "usb", con.get("usb"), "TechAPI")
    put(S["comms"], "positioning", con.get("gps"), "TechAPI")
    put(S["comms"], "network", con.get("network"), "TechAPI")
    if dev.get("connectivity") and "offiziell" in src("connectivity"):
        put(S["comms"], "summary", dev["connectivity"], src("connectivity"))

    put(S["battery"], "capacity", dev.get("battery"), src("battery"))
    if t.get("charging_wired_w"):
        put(S["battery"], "wiredCharging", f"{t['charging_wired_w']:g} W", "TechAPI")
    if t.get("charging_wireless_w"):
        put(S["battery"], "wirelessCharging", f"{t['charging_wireless_w']:g} W", "TechAPI")

    put(S["misc"], "colors", dev.get("availableColors"), src("availableColors"))
    put(S["misc"], "modelCodes", dev.get("modelCodes"), "TechAPI")
    return {k: v for k, v in S.items() if v}


def techapi_record(dev, tech_root):
    for s in dev.get("sources", []):
        if s.get("name") == "TechAPI" and "/blob/main/" in s.get("url", ""):
            p = os.path.join(tech_root, s["url"].split("/blob/main/", 1)[1])
            if os.path.exists(p):
                return json.load(open(p))
    return {}


def add_details(tech_root, out_root):
    n = 0
    for p in glob.glob(os.path.join(out_root, "devices/*/*.json")):
        dev = json.load(open(p))
        dev["specs"] = build_specs(dev, techapi_record(dev, tech_root))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dev, f, ensure_ascii=False, indent=2); f.write("\n")
        n += 1
    return n
