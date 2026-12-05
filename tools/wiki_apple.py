# Werte aus den Wikipedia-Infoboxen (en.wikipedia.org, Rohtext abgerufen 2026-12-05).
# Eine Zeile pro Modell. Fehlt ein Wert in der Infobox, steht None.
# Felder: key, name, article, released, ram_gb, storage_gb, battery_mah, weight_g,
#         dims_mm (H, B, T), display_in, resolution, panel, soc, os_start, os_last, ip, colors, cam_mp
W = "https://en.wikipedia.org/wiki/"

def m(key, name, art, rel, ram, sto, bat, wt, dims, din, res, panel, soc, os0, os1, ip=None, colors=None, cam=None, note=None):
    return dict(key=key, name=name, url=W + art.replace(" ", "_"), released=rel, ram_gb=ram, storage_gb=sto,
                battery_mah=bat, weight_g=wt, dims_mm=dims, display_in=din, resolution=res, panel=panel,
                soc=soc, os_start=os0, os_last=os1, ip=ip, colors=colors or [], cam_mp=cam, note=note)

LCD, OLED = "LCD", "OLED"
CUR = None  # noch aktuell unterstützt
C_6S = ["Space Grey", "Silver", "Rose Gold", "Gold"]
C_13 = ["Blue", "Green", "Midnight", "Pink", "(PRODUCT)RED", "Starlight"]
C_13P = ["Sierra Blue", "Graphite", "Gold", "Silver", "Alpine Green"]
C_14 = ["Blue", "Midnight", "(PRODUCT)RED", "Starlight", "Purple", "Yellow"]
C_14P = ["Deep Purple", "Gold", "Silver", "Space Black"]
C_15 = ["Blue", "Pink", "Yellow", "Green", "Black"]
C_15P = ["White Titanium", "Blue Titanium", "Natural Titanium", "Black Titanium"]
C_16 = ["Ultramarine", "Teal", "Pink", "White", "Black"]
C_16P = ["Desert Titanium", "Natural Titanium", "White Titanium", "Black Titanium"]
C_17 = ["Lavender", "Sage", "Mist Blue", "White", "Black"]
C_17P = ["Cosmic Orange", "Deep Blue", "Silver"]
C_18P = ["Burgundy", "Glacier", "Silver", "Black"]

APPLE = [
 m("iphone","iPhone","IPhone (1st generation)","2007-06-29",0.125,[4,8,16],1400,135,(115,61,11.6),3.5,"480x320",LCD,None,"1.0","3.1.3",cam=[2]),
 m("iphone-3g","iPhone 3G","IPhone 3G","2008-07-11",0.125,[8,16],1150,133,(115.5,62.1,12.3),3.5,"480x320",LCD,None,"2.0","4.2.1",cam=[2]),
 m("iphone-3gs","iPhone 3GS","IPhone 3GS","2009-06-19",0.25,[8,16,32],1220,135,(115.5,62.1,12.3),3.5,"480x320",LCD,"Samsung S5PC100","3.0","6.1.6",cam=[3]),
 m("iphone-4","iPhone 4","IPhone 4","2010-06-24",0.5,[8,16,32],1420,137,(115.2,58.6,9.3),3.5,"960x640",LCD,"Apple A4","4.0","7.1.2",cam=[5]),
 m("iphone-4s","iPhone 4s","IPhone 4s","2011-10-14",0.5,[8,16,32,64],1430,140,(115.2,58.6,9.3),3.5,"960x640",LCD,"Apple A5","5.0","9.3.6",cam=[8]),
 m("iphone-5","iPhone 5","IPhone 5","2012-09-21",1,[16,32,64],1440,112,(123.8,58.6,7.6),4.0,"1136x640",LCD,"Apple A6","6.0","10.3.4",cam=[8]),
 m("iphone-5c","iPhone 5c","IPhone 5c","2013-09-20",1,[8,16,32],1510,132,(124.4,59.2,8.97),4.0,"1136x640",LCD,"Apple A6","7.0","10.3.3",cam=[8]),
 m("iphone-5s","iPhone 5s","IPhone 5s","2013-09-20",1,[16,32,64],1560,112,(123.8,58.6,7.6),4.0,"1136x640",LCD,"Apple A7","7.0","12",cam=[8]),
 m("iphone-6","iPhone 6","IPhone 6","2014-09-19",1,[16,32,64,128],1810,129,(138.1,67.0,6.9),4.7,"1334x750",LCD,"Apple A8","8.0","12.5.8",cam=[8]),
 m("iphone-6-plus","iPhone 6 Plus","IPhone 6","2014-09-19",1,[16,64,128],2915,172,(158.1,77.8,7.1),5.5,"1920x1080",LCD,"Apple A8","8.0","12.5.8",cam=[8]),
 m("iphone-6s","iPhone 6s","IPhone 6s","2015-09-25",2,[16,32,64,128],1715,143,(138.3,67.1,7.1),4.7,"1334x750",LCD,"Apple A9","9.0","15",colors=C_6S,cam=[12]),
 m("iphone-6s-plus","iPhone 6s Plus","IPhone 6s","2015-09-25",2,[16,32,64,128],2750,192,(158.2,77.9,7.3),5.5,"1920x1080",LCD,"Apple A9","9.0","15",colors=C_6S,cam=[12]),
 m("iphone-se-1st-gen","iPhone SE (1. Generation)","IPhone SE (1st generation)","2016-03-31",2,[16,32,64,128],1624,113,(123.8,58.6,7.6),4.0,"1136x640",LCD,"Apple A9","9.3","15",colors=C_6S,cam=[12]),
 m("iphone-7","iPhone 7","IPhone 7","2016-09-16",2,[32,128,256],1960,138,(138.3,67.1,7.1),4.7,"1334x750",LCD,"Apple A10 Fusion","10.0","15",ip="IP67",cam=[12]),
 m("iphone-7-plus","iPhone 7 Plus","IPhone 7","2016-09-16",3,[32,128,256],2900,188,(158.2,77.9,7.3),5.5,"1920x1080",LCD,"Apple A10 Fusion","10.0","15",ip="IP67",cam=[12,12]),
 m("iphone-8","iPhone 8","IPhone 8","2017-09-22",2,[64,128,256],1821,148,(138.4,67.3,7.3),4.7,"1334x750",LCD,"Apple A11 Bionic","11","16",ip="IP67",cam=[12]),
 m("iphone-8-plus","iPhone 8 Plus","IPhone 8","2017-09-22",3,[64,128,256],2691,202,(158.4,78.1,7.5),5.5,"1920x1080",LCD,"Apple A11 Bionic","11","16",ip="IP67",cam=[12,12]),
 m("iphone-x","iPhone X","IPhone X","2017-11-03",3,[64,256],2716,174,(143.6,70.9,7.7),5.85,"2436x1125",OLED,"Apple A11 Bionic","11","16",ip="IP67",cam=[12,12]),
 m("iphone-xr","iPhone XR","IPhone XR","2018-10-26",3,[64,128,256],2942,194,(150.9,75.7,8.3),6.1,"1792x828",LCD,"Apple A12 Bionic","12","18",ip="IP67",cam=[12]),
 m("iphone-xs","iPhone XS","IPhone XS","2018-09-21",4,[64,256,512],2658,177,(143.6,70.9,7.7),5.85,"2436x1125",OLED,"Apple A12 Bionic","12","18",ip="IP68",cam=None),
 m("iphone-xs-max","iPhone XS Max","IPhone XS","2018-09-21",4,[64,256,512],3174,208,(157.5,77.4,7.7),6.46,"2688x1242",OLED,"Apple A12 Bionic","12","18",ip="IP68",cam=None),
 m("iphone-11","iPhone 11","IPhone 11","2019-09-20",4,[64,128,256],3110,194,(150.9,75.7,8.3),6.1,"1792x828",LCD,"Apple A13 Bionic","13",CUR,ip="IP68",cam=[12,12]),
 m("iphone-11-pro","iPhone 11 Pro","IPhone 11 Pro","2019-09-20",4,[64,256,512],3046,188,(144,71.4,8.1),5.85,"2436x1125",OLED,"Apple A13 Bionic","13",CUR,ip="IP68",cam=[12,12,12]),
 m("iphone-11-pro-max","iPhone 11 Pro Max","IPhone 11 Pro","2019-09-20",4,[64,256,512],3969,226,(158,77.8,8.1),6.46,"2688x1242",OLED,"Apple A13 Bionic","13",CUR,ip="IP68",cam=[12,12,12]),
 m("iphone-se-2nd-gen","iPhone SE (2. Generation)","IPhone SE (2nd generation)","2020-04-24",3,[64,128,256],1821,148,(138.4,67.3,7.3),4.7,"1334x750",LCD,"Apple A13 Bionic","13.4",CUR,ip="IP67",colors=["White","Black","(PRODUCT)RED"],cam=[12]),
 m("iphone-12","iPhone 12","IPhone 12","2020-10-23",4,[64,128,256],2815,162,(146.7,71.5,7.4),6.1,"2532x1170",OLED,"Apple A14 Bionic","14.1",CUR,ip="IP68",cam=[12,12]),
 m("iphone-12-mini","iPhone 12 mini","IPhone 12","2020-11-13",4,[64,128,256],2227,133,(131.5,64.2,7.4),5.4,"2340x1080",OLED,"Apple A14 Bionic","14.2",CUR,ip="IP68",cam=[12,12]),
 m("iphone-12-pro","iPhone 12 Pro","IPhone 12 Pro","2020-10-23",6,[128,256,512],2815,189,(146.7,71.5,7.4),6.1,"2532x1170",OLED,"Apple A14 Bionic","14",CUR,ip="IP68",cam=[12,12,12]),
 m("iphone-12-pro-max","iPhone 12 Pro Max","IPhone 12 Pro","2020-11-13",6,[128,256,512],3687,228,(160.8,78.1,7.4),6.7,"2778x1284",OLED,"Apple A14 Bionic","14",CUR,ip="IP68",cam=[12,12,12]),
 m("iphone-13","iPhone 13","IPhone 13","2021-09-24",4,[128,256,512],3227,173,(146.7,71.5,7.65),6.1,"2532x1170",OLED,"Apple A15 Bionic","15",CUR,ip="IP68",colors=C_13,cam=[12,12]),
 m("iphone-13-mini","iPhone 13 mini","IPhone 13","2021-09-24",4,[128,256,512],2406,140,(131.5,64.2,7.65),5.4,"2340x1080",OLED,"Apple A15 Bionic","15",CUR,ip="IP68",colors=C_13,cam=[12,12]),
 m("iphone-13-pro","iPhone 13 Pro","IPhone 13 Pro","2021-09-24",6,[128,256,512,1024],3095,204,(146.7,71.5,7.65),6.1,"2532x1170",OLED,"Apple A15 Bionic","15",CUR,ip="IP68",colors=C_13P,cam=[12,12,12]),
 m("iphone-13-pro-max","iPhone 13 Pro Max","IPhone 13 Pro","2021-09-24",6,[128,256,512,1024],4352,240,(160.8,78.1,7.65),6.7,"2778x1284",OLED,"Apple A15 Bionic","15",CUR,ip="IP68",colors=C_13P,cam=[12,12,12]),
 m("iphone-se-3rd-gen","iPhone SE (3. Generation)","IPhone SE (3rd generation)","2022-03-18",4,[64,128,256],2018,144,(138.4,67.3,7.3),4.7,"1334x750",LCD,"Apple A15 Bionic","15.4",CUR,ip="IP67",colors=["Midnight","(PRODUCT)RED","Starlight"],cam=[12]),
 m("iphone-14","iPhone 14","IPhone 14","2022-09-16",6,[128,256,512],3279,172,(146.7,71.5,7.8),6.1,"2532x1170",OLED,"Apple A15 Bionic","16",CUR,ip="IP68",colors=C_14,cam=[12,12]),
 m("iphone-14-plus","iPhone 14 Plus","IPhone 14","2022-10-07",6,[128,256,512],4325,203,(160.8,78.1,7.8),6.7,"2778x1284",OLED,"Apple A15 Bionic","16",CUR,ip="IP68",colors=C_14,cam=[12,12]),
 m("iphone-14-pro","iPhone 14 Pro","IPhone 14 Pro","2022-09-16",6,[128,256,512,1024],3200,206,(147.5,71.5,7.85),6.1,"2556x1179",OLED,"Apple A16 Bionic","16",CUR,ip="IP68",colors=C_14P,cam=[48,12,12]),
 m("iphone-14-pro-max","iPhone 14 Pro Max","IPhone 14 Pro","2022-09-16",6,[128,256,512,1024],4323,240,(160.7,77.6,7.85),6.7,"2796x1290",OLED,"Apple A16 Bionic","16",CUR,ip="IP68",colors=C_14P,cam=[48,12,12]),
 m("iphone-15","iPhone 15","IPhone 15","2023-09-22",6,[128,256,512],3349,171,(147.6,71.6,7.8),6.1,"2556x1179",OLED,"Apple A16 Bionic","17",CUR,ip="IP68",colors=C_15,cam=[48,12]),
 m("iphone-15-plus","iPhone 15 Plus","IPhone 15","2023-09-22",6,[128,256,512],4383,201,(160.9,77.8,7.8),6.7,"2796x1290",OLED,"Apple A16 Bionic","17",CUR,ip="IP68",colors=C_15,cam=[48,12]),
 m("iphone-15-pro","iPhone 15 Pro","IPhone 15 Pro","2023-09-22",8,[128,256,512,1024],3274,187,(146.6,70.6,8.25),6.1,"2556x1179",OLED,"Apple A17 Pro","17",CUR,ip="IP68",colors=C_15P,cam=[48,12,12]),
 m("iphone-15-pro-max","iPhone 15 Pro Max","IPhone 15 Pro","2023-09-22",8,[256,512,1024],4422,221,(159.9,76.7,8.25),6.7,"2796x1290",OLED,"Apple A17 Pro","17",CUR,ip="IP68",colors=C_15P,cam=[48,12,12]),
 m("iphone-16","iPhone 16","IPhone 16","2024-09-20",8,[128,256,512],3561,170,(147.6,71.6,7.8),6.1,"2556x1179",OLED,"Apple A18","18",CUR,ip="IP68",colors=C_16,cam=[48,12]),
 m("iphone-16-plus","iPhone 16 Plus","IPhone 16","2024-09-20",8,[128,256,512],4674,199,(160.9,77.8,7.8),6.7,"2796x1290",OLED,"Apple A18","18",CUR,ip="IP68",colors=C_16,cam=[48,12]),
 m("iphone-16-pro","iPhone 16 Pro","IPhone 16 Pro","2024-09-20",8,[128,256,512,1024],3582,199,(149.6,71.5,8.25),6.3,"2622x1206",OLED,"Apple A18 Pro","18",CUR,ip="IP68",colors=C_16P,cam=[48,48,12]),
 m("iphone-16-pro-max","iPhone 16 Pro Max","IPhone 16 Pro","2024-09-20",8,[256,512,1024],4685,227,(163.0,77.6,8.25),6.9,"2868x1320",OLED,"Apple A18 Pro","18",CUR,ip="IP68",colors=C_16P,cam=[48,48,12]),
 m("iphone-16e","iPhone 16e","IPhone 16e","2025-02-28",8,[128,256,512],4005,167,(146.7,71.5,7.8),6.1,"2532x1170",OLED,"Apple A18","18.3",CUR,ip="IP68",colors=["White","Black"],cam=[48]),
 m("iphone-17","iPhone 17","IPhone 17","2025-09-19",8,[256,512],3692,177,(149.6,71.5,7.95),6.3,"2622x1206",OLED,"Apple A19","26",CUR,ip="IP68",colors=C_17,cam=[48,48]),
 m("iphone-17-pro","iPhone 17 Pro","IPhone 17 Pro","2025-09-19",12,[256,512,1024],3988,206,(150.0,71.9,8.75),6.3,"2622x1206",OLED,"Apple A19 Pro","26",CUR,ip="IP68",colors=C_17P,cam=[48,48,48],note="Akku: 3988 mAh mit physischer SIM, 4252 mAh bei eSIM-only"),
 m("iphone-17-pro-max","iPhone 17 Pro Max","IPhone 17 Pro","2025-09-19",12,[256,512,1024,2048],4823,233,(163.4,78.0,8.75),6.9,"2868x1320",OLED,"Apple A19 Pro","26",CUR,ip="IP68",colors=C_17P,cam=[48,48,48],note="Akku: 4823 mAh mit physischer SIM, 5088 mAh bei eSIM-only"),
 m("iphone-air","iPhone Air","IPhone Air","2025-09-19",12,[256,512,1024],3149,165,(156.2,74.7,5.64),6.5,"2736x1260",OLED,"Apple A19 Pro","26",CUR,ip="IP68",colors=["Sky Blue","Light Gold","Cloud White","Space Black"],cam=[48]),
 m("iphone-17e","iPhone 17e","IPhone 17e","2026-03-11",8,[256,512],4005,169,(146.7,71.5,7.8),6.1,"2532x1170",OLED,"Apple A19","26.3",CUR,ip="IP68",colors=["Soft Pink","White","Black"],cam=[48]),
 m("iphone-18-pro","iPhone 18 Pro","IPhone 18 Pro","2026-09-18",12,None,4056,211,None,6.3,"2622x1206",OLED,"Apple A20 Pro","27",CUR,ip="IP68",colors=C_18P,cam=None,note="Akku: 4056 mAh mit physischer SIM, 4288 mAh bei eSIM-only. Masse in der Infobox identisch mit 17 Pro (vermutlich Kopierfehler) – nicht übernommen."),
 m("iphone-18-pro-max","iPhone 18 Pro Max","IPhone 18 Pro","2026-09-18",12,None,5391,249,None,6.9,"2868x1320",OLED,"Apple A20 Pro","27",CUR,ip="IP68",colors=C_18P,cam=None,note="Akku: 5391 mAh mit physischer SIM, 5567 mAh bei eSIM-only. Masse/Speicheraufteilung in der Infobox unklar – nicht übernommen."),
 m("iphone-duo","iPhone Duo","IPhone Duo","2026-10-23",12,[256,512,1024,2048],4883,254,(117.8,84.1,11.3),7.6,None,OLED,"Apple A20 Pro","27.1",CUR,ip="IP68",colors=["Night Sky","Star White"],cam=[48,48],note="Faltbar: innen 7.6\", aussen 5.4\". Masse zusammengeklappt; aufgeklappt 117.8 × 164.6 × 5.2 mm."),
]
