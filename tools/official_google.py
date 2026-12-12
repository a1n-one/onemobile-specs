# Offizielle Google-Datenblätter: support.google.com/pixelphone/answer/7158570 (aktuelle Modelle)
# und /answer/16043605 (ältere Modelle), abgerufen 2026-12-12.
# Felder: display (Hauptdisplay "), cover (Aussendisplay bei Faltbaren), res, weight g, dims (H,B,T) bzw. bei
# Faltbaren zugeklappt + open (aufgeklappt), battery (typisch, mAh), ram, storage, chip, ip, os (Android beim Start),
# updates (Jahre OS-/Sicherheitsupdates laut Google), wifi, bt, panel, hz, year.
# Nicht übernommen: Akku bei Pixel 6/6 Pro/6a/7/7 Pro/7a/Fold (Seite nennt Minimum und typisch, nicht eindeutig gelesen),
# WLAN bei Pixel 6/6 Pro/6a/9 und älteren Modellen (nicht eindeutig gelesen), Ladeleistung (Angaben beziehen sich auf separat verkaufte Netzteile).
URL_NEW = "https://support.google.com/pixelphone/answer/7158570"
URL_OLD = "https://support.google.com/pixelphone/answer/16043605"

def p(name, key, tech, year, url=URL_NEW, **kw):
    return dict(name=name, key=key, tech=tech, year=year, url=url, **kw)

G = "Google Tensor"
PIXELS = [
 p("Pixel 11 Pro Fold", "pixel-11-pro-fold", None, 2026, display=8.0, cover=6.5, res="2152x2076", weight=239, dims=(155.2,76.0,10.1), open=(155.2,150.4,5.0), battery=4806, ram=[16], storage=[256,512,1024], chip=G+" G6", ip="IP68", os="17", updates=7, wifi="Wi-Fi 7", panel="OLED", hz=120),
 p("Pixel 11 Pro XL", "pixel-11-pro-xl", None, 2026, display=6.8, res="2992x1344", weight=226, dims=(162.7,76.5,8.5), battery=5115, ram=[12,16], storage=[256,512,1024], chip=G+" G6", ip="IP68", os="17", updates=7, wifi="Wi-Fi 7", panel="LTPO OLED", hz=120),
 p("Pixel 11 Pro", "pixel-11-pro", None, 2026, display=6.3, res="2856x1280", weight=204, dims=(152.7,71.9,8.4), battery=4850, ram=[12,16], storage=[256,512,1024], chip=G+" G6", ip="IP68", os="17", updates=7, wifi="Wi-Fi 7", panel="LTPO OLED", hz=120),
 p("Pixel 11", "pixel-11", None, 2026, display=6.3, res="2424x1080", weight=197, dims=(152.8,72.0,8.6), battery=4985, ram=[12], storage=[256,512], chip=G+" G6", ip="IP68", os="17", updates=7, wifi="Wi-Fi 6E", panel="OLED", hz=120),
 p("Pixel 10a", "pixel-10a", "pixel-10a", 2026, display=6.3, res="2424x1080", weight=183, dims=(153.9,73.0,9.0), battery=5100, ram=[8], storage=[128,256], chip=G+" G4", ip="IP68", os="16", updates=7, wifi="Wi-Fi 6E", panel="P-OLED", hz=120),
 p("Pixel 10 Pro Fold", "pixel-10-pro-fold", "pixel-10-pro-fold", 2025, display=8.0, cover=6.4, res="2152x2076", weight=258, dims=(155.2,76.3,10.8), open=(155.2,150.4,5.2), battery=5015, ram=[16], storage=[256,512,1024], chip=G+" G5", ip="IP68", os="16", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 6.0", panel="OLED", hz=120),
 p("Pixel 10 Pro XL", "pixel-10-pro-xl", "pixel-10-pro-xl", 2025, display=6.8, res="2992x1344", weight=232, dims=(162.8,76.6,8.5), battery=5200, ram=[16], storage=[256,512,1024], chip=G+" G5", ip="IP68", os="16", updates=7, wifi="Wi-Fi 7", panel="LTPO OLED", hz=120),
 p("Pixel 10 Pro", "pixel-10-pro", "pixel-10-pro", 2025, display=6.3, res="2856x1280", weight=207, dims=(152.8,72.0,8.6), battery=4870, ram=[16], storage=[128,256,512,1024], chip=G+" G5", ip="IP68", os="16", updates=7, wifi="Wi-Fi 7", panel="LTPO OLED", hz=120),
 p("Pixel 10", "pixel-10", "pixel-10", 2025, display=6.3, res="2424x1080", weight=204, dims=(152.8,72.0,8.6), battery=4970, ram=[12], storage=[128,256], chip=G+" G5", ip="IP68", os="16", updates=7, wifi="Wi-Fi 6E", panel="OLED", hz=120),
 p("Pixel 9a", "pixel-9a", "pixel-9a", 2025, display=6.3, res="2424x1080", weight=185.9, dims=(154.7,73.3,8.9), battery=5100, ram=[8], storage=[128,256], chip=G+" G4", ip="IP68", os="15", updates=7, wifi="Wi-Fi 6E", bt="Bluetooth 5.3", panel="P-OLED", hz=120),
 p("Pixel 9 Pro Fold", "pixel-9-pro-fold", "pixel-9-pro-fold", 2024, display=8.0, cover=6.3, res="2152x2076", weight=257, dims=(155.2,77.1,10.5), open=(155.2,150.2,5.1), battery=4650, ram=[16], storage=[256,512], chip=G+" G4", ip="IPX8", os="14", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 5.3", panel="OLED", hz=120),
 p("Pixel 9 Pro XL", "pixel-9-pro-xl", "pixel-9-pro-xl", 2024, display=6.8, res="2992x1344", weight=221, dims=(162.8,76.6,8.5), battery=5060, ram=[16], storage=[128,256,512,1024], chip=G+" G4", ip="IP68", os="14", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 5.3", panel="LTPO OLED", hz=120),
 p("Pixel 9 Pro", "pixel-9-pro", "pixel-9-pro", 2024, display=6.3, res="2856x1280", dims=(152.8,72.0,8.5), battery=4700, ram=[16], storage=[128,256,512,1024], chip=G+" G4", ip="IP68", os="14", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 5.3", panel="LTPO OLED", hz=120),
 p("Pixel 9", "pixel-9", "pixel-9", 2024, display=6.3, res="2424x1080", dims=(152.8,72.0,8.5), battery=4700, ram=[12], storage=[128,256], chip=G+" G4", ip="IP68", os="14", updates=7, bt="Bluetooth 5.3", panel="OLED", hz=120),
 p("Pixel 8a", "pixel-8a", "pixel-8a", 2024, display=6.1, res="2400x1080", dims=(152.1,72.7,8.9), battery=4492, ram=[8], storage=[128,256], chip=G+" G3", ip="IP67", os="14", updates=7, wifi="Wi-Fi 6E", bt="Bluetooth 5.3", panel="OLED", hz=120),
 p("Pixel 8 Pro", "pixel-8-pro", "pixel-8-pro", 2023, display=6.7, res="2992x1344", weight=213, dims=(162.6,76.5,8.8), battery=5050, ram=[12], storage=[128,256,512,1024], chip=G+" G3", ip="IP68", os="14", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 5.3", panel="LTPO OLED", hz=120),
 p("Pixel 8", "pixel-8", "pixel-8", 2023, display=6.2, res="2400x1080", weight=187, dims=(150.5,70.8,8.9), battery=4575, ram=[8], storage=[128,256], chip=G+" G3", ip="IP68", os="14", updates=7, wifi="Wi-Fi 7", bt="Bluetooth 5.3", panel="OLED", hz=120),
 p("Pixel Fold", "pixel-fold", "pixel-fold", 2023, display=7.6, cover=5.8, res="2208x1840", weight=283, dims=(139.7,79.5,12.1), open=(139.7,158.7,5.8), ram=[12], storage=[256,512], chip=G+" G2", ip="IPX8", os="13", wifi="Wi-Fi 6E", bt="Bluetooth 5.2", panel="OLED", hz=120),
 p("Pixel 7a", "pixel-7a", "pixel-7a", 2023, display=6.1, res="2400x1080", weight=193.5, dims=(152.0,72.9,9.0), ram=[8], storage=[128], chip=G+" G2", ip="IP67", os="13", wifi="Wi-Fi 6E", bt="Bluetooth 5.3", panel="OLED", hz=90),
 p("Pixel 7 Pro", "pixel-7-pro", "pixel-7-pro", 2022, display=6.7, res="3120x1440", weight=212, dims=(162.9,76.6,8.9), ram=[12], storage=[128,256,512], chip=G+" G2", ip="IP68", os="13", wifi="Wi-Fi 6E", bt="Bluetooth 5.2", panel="LTPO OLED"),
 p("Pixel 7", "pixel-7", "pixel-7", 2022, display=6.3, res="2400x1080", weight=197, dims=(155.6,73.2,8.7), ram=[8], storage=[128,256], chip=G+" G2", ip="IP68", os="13", wifi="Wi-Fi 6E", bt="Bluetooth 5.2", panel="OLED"),
 p("Pixel 6a", "pixel-6a", "pixel-6a", 2022, display=6.1, res="2400x1080", weight=178, dims=(152.2,71.8,8.9), ram=[6], storage=[128], chip=G, ip="IP67", os="12", bt="Bluetooth 5.2", panel="OLED", hz=60),
 p("Pixel 6 Pro", "pixel-6-pro", "pixel-6-pro", 2021, display=6.7, res="3120x1440", weight=210, dims=(163.9,75.9,8.9), ram=[12], storage=[128,256,512], chip=G, ip="IP68", os="12", bt="Bluetooth 5.2", panel="LTPO OLED", hz=120),
 p("Pixel 6", "pixel-6", "pixel-6", 2021, display=6.4, res="2400x1080", weight=207, dims=(158.6,74.8,8.9), ram=[8], storage=[128,256], chip=G, ip="IP68", os="12", bt="Bluetooth 5.2", panel="OLED", hz=90),
 p("Pixel 5a (5G)", "pixel-5a", "pixel-5a", 2021, URL_OLD, display=6.34, res="2400x1080", weight=183, dims=(156.2,73.2,8.8), battery=4680, ram=[6], storage=[128], ip="IP67", os="11", panel="OLED"),
 p("Pixel 5", "pixel-5", "pixel-5", 2020, URL_OLD, display=6.0, res="2340x1080", weight=151, dims=(144.7,70.4,8.0), battery=4080, ram=[8], storage=[128], ip="IP68", os="11", panel="OLED"),
 p("Pixel 4a (5G)", "pixel-4a-5g", "pixel-4a-5g", 2020, URL_OLD, display=6.2, res="2340x1080", weight=168, dims=(153.9,74.0,8.2), battery=3885, ram=[6], storage=[128], os="11", panel="OLED"),
 p("Pixel 4a", "pixel-4a", "pixel-4a", 2020, URL_OLD, display=5.81, res="2340x1080", dims=(144.0,69.4,8.2), battery=3140, ram=[6], storage=[128], panel="OLED"),
 p("Pixel 4", "pixel-4", "pixel-4", 2019, URL_OLD, dims=(147.1,68.8,8.2), battery=2800, storage=[64,128], chip="Snapdragon 855", ip="IP68", os="10", panel="OLED"),
 p("Pixel 4 XL", "pixel-4-xl", "pixel-4-xl", 2019, URL_OLD, dims=(160.4,75.1,8.2), battery=3700, storage=[64,128], chip="Snapdragon 855", ip="IP68", os="10", panel="OLED"),
 p("Pixel 3a", "pixel-3a", "pixel-3a", 2019, URL_OLD, res="2220x1080", weight=147, battery=3000, ram=[4], storage=[64], chip="Snapdragon 670", os="9", panel="OLED"),
 p("Pixel 3a XL", "pixel-3a-xl", "pixel-3a-xl", 2019, URL_OLD, res="2160x1080", weight=167, battery=3700, ram=[4], storage=[64], chip="Snapdragon 670", os="9", panel="OLED"),
 p("Pixel 3", "pixel-3", "pixel-3", 2018, URL_OLD, res="2160x1080", weight=148, battery=2915, ram=[4], storage=[64,128], chip="Snapdragon 845", ip="IP68", os="9", panel="OLED"),
 p("Pixel 3 XL", "pixel-3-xl", "pixel-3-xl", 2018, URL_OLD, res="2960x1440", weight=184, battery=3430, ram=[4], storage=[64,128], chip="Snapdragon 845", ip="IP68", os="9", panel="OLED"),
 p("Pixel 2", "pixel-2", "pixel-2", 2017, URL_OLD, res="1920x1080", weight=143, battery=2700, ram=[4], storage=[64,128], chip="Snapdragon 835", ip="IP67", os="8.0", panel="AMOLED"),
 p("Pixel 2 XL", "pixel-2-xl", "pixel-2-xl", 2017, URL_OLD, res="2880x1440", weight=175, battery=3520, ram=[4], storage=[64,128], chip="Snapdragon 835", ip="IP67", os="8.0", panel="P-OLED"),
 p("Pixel", "pixel", "pixel-1", 2016, URL_OLD, weight=143, battery=2770, chip="Snapdragon 821", os="7.1", panel="AMOLED"),
 p("Pixel XL", "pixel-xl", "pixel-xl", 2016, URL_OLD, res="2560x1440", weight=168, battery=3450, chip="Snapdragon 821", os="7.1", panel="AMOLED"),
]
