# OneMobile Specs

Offene, geprüfte Handy-Datenbank für die Android-App **OneMobile** (Handy-Lebenslauf) von A1N.
Die App lädt die Daten automatisch, damit niemand Specs eintippen muss.

**Data from TechAPI** · Wikipedia · Lizenz: [CC BY-SA 4.0](LICENSE)

## Inhalt

Stand 2026-12-12: **6880 Geräte** von 92 Herstellern (4004 Smartphones, 2876 Tastenhandys), davon 1331 mit bestätigten Werten und 462 mit Herstellerwerten.

Herstellerdatenblätter: Apple, Samsung, Google Pixel, Xiaomi/Redmi/POCO, OnePlus, HONOR, Motorola, Nokia/HMD, OPPO. Übrige Werte: TechAPI, abgeglichen mit Wikipedia (Regel 11).

| Hersteller | Geräte | davon mit bestätigten Werten |
|---|---|---|
| LG | 852 | 68 |
| Motorola | 795 | 86 |
| Nokia | 708 | 242 |
| Samsung | 456 | 189 |
| Alcatel | 454 | 5 |
| HTC | 339 | 96 |
| Sony Ericsson | 307 | 78 |
| Philips | 185 | 1 |
| Sony | 167 | 64 |
| Xiaomi | 157 | 119 |
| BlackBerry | 144 | 29 |
| Huawei | 133 | 31 |
| Sagem | 115 | 1 |
| Panasonic | 111 | 1 |
| Siemens | 104 | 8 |
| Oppo | 101 | 45 |
| Allview | 95 | 0 |
| T-Mobile | 93 | 22 |
| ZTE | 82 | 2 |
| Prestigio | 70 | 0 |
| Vivo | 70 | 5 |
| Wiko | 70 | 0 |
| Archos | 63 | 0 |
| Orange | 61 | 7 |
| O2 | 58 | 4 |
| realme | 57 | 11 |
| Vodafone | 56 | 4 |
| Apple | 55 | 55 |
| Asus | 55 | 10 |
| Ericsson | 48 | 3 |
| Honor | 44 | 25 |
| Google | 43 | 35 |
| Palm | 43 | 6 |
| Ulefone | 37 | 1 |
| Mitsubishi | 36 | 1 |
| BenQ | 35 | 1 |
| Doogee | 34 | 0 |
| OnePlus | 34 | 25 |
| HP | 29 | 1 |
| Vertu | 25 | 1 |
| BenQ-Siemens | 24 | 0 |
| Microsoft | 24 | 11 |
| Blackview | 23 | 0 |
| Fujitsu Siemens | 23 | 0 |
| Qtek | 23 | 3 |
| Cat | 22 | 1 |
| TCL | 20 | 2 |
| BQ | 18 | 4 |
| Sendo | 18 | 3 |
| Lenovo | 16 | 1 |
| Meizu | 16 | 7 |
| Dell | 15 | 2 |
| Haier | 15 | 0 |
| Sonim | 15 | 0 |
| Emporia | 14 | 0 |
| Energizer | 12 | 0 |
| Infinix | 10 | 0 |
| i-mate | 10 | 1 |
| Benefon | 9 | 0 |
| Nothing | 9 | 3 |
| myPhone | 9 | 1 |
| Fairphone | 8 | 3 |
| Ibm | 8 | 0 |
| Mobira | 8 | 0 |
| Toshiba | 8 | 0 |
| Casio | 7 | 0 |
| Sharp | 7 | 0 |
| General Mobile | 6 | 0 |
| Yota | 6 | 0 |
| Fly | 5 | 0 |
| INQ | 5 | 4 |
| Maxcom | 5 | 0 |
| Acer | 4 | 0 |
| HMD | 3 | 2 |
| Hisense | 3 | 0 |
| Medion | 3 | 0 |
| NGM | 3 | 0 |
| Neffos | 3 | 0 |
| Tecno | 3 | 0 |
| Unihertz | 3 | 1 |
| Coolpad | 2 | 0 |
| Hagenuk | 2 | 0 |
| Kruger&Matz | 2 | 0 |
| Wileyfox | 2 | 0 |
| Bittium | 1 | 0 |
| Crosscall | 1 | 0 |
| Gigabyte | 1 | 0 |
| Jolla | 1 | 0 |
| Mitac | 1 | 0 |
| Razer | 1 | 0 |
| Thuraya | 1 | 0 |
| Trekstor | 1 | 0 |

## Aufbau

```
index.json                       Liste aller Geräte + Version/Datum
devices/<marke>/<modell>.json    ein Gerät pro Datei
review/conflicts.json            Werte, bei denen die Quellen sich widersprechen (Feld bleibt leer)
tools/build.py                   baut die Datenbank aus TechAPI + Wikipedia
tools/wiki_apple.py              Werte aus den Wikipedia-Infoboxen (Apple)
tools/wiki_samsung.py            Werte aus den Wikipedia-Infoboxen (Samsung)
tools/build_samsung.py           Samsung-Abgleich (viele TechAPI-Datensätze pro Modell)
tools/build_samsung_eu.py        alle übrigen in Europa verkauften Samsung-Handys
tools/official_samsung*.py/.json offizielle Samsung-Spec-Tabellen (Samsung Mobile Press)
```

### Laden in der App

```
https://raw.githubusercontent.com/a1n-one/onemobile-specs/main/index.json
https://raw.githubusercontent.com/a1n-one/onemobile-specs/main/devices/apple/iphone-15-pro.json
```

`index.json` enthält `version` (z. B. `2026.12.05`) und `schemaVersion`. Die App lädt nur neu, wenn sich `version` geändert hat, und zeigt Daten mit einer höheren `schemaVersion` nicht an.

## Felder pro Gerät

| Feld | Beispiel | Bemerkung |
|---|---|---|
| `id` | `apple/iphone-15-pro` | eindeutig, = Dateipfad |
| `manufacturer`, `model` | `Apple`, `iPhone 15 Pro` | |
| `modelCodes[]` | `A2848, A3101 …` | Modellnummern (nur eindeutige) |
| `releaseYear` | `2023` | |
| `deviceType` | `PHONE` | PHONE / FEATURE / TABLET / WATCH |
| `os` | `IOS` | ANDROID / IOS / … |
| `variant` | `null` | z. B. `EU · Exynos` |
| `display` | `6.1" OLED, 2556 × 1179` | |
| `processor` | `Apple A17 Pro` | |
| `ram` | `8 GB` | |
| `storage` | `128 GB / 256 GB / 512 GB / 1 TB` | |
| `camera` | `48 + 12 + 12 MP` | Rückkameras |
| `battery` | `3274 mAh` | |
| `charging` | `27 W Kabel · 15 W kabellos` | |
| `androidVersion` | `Android 14 → Android 17` | Start → letzte Version (bei iPhones iOS) |
| `dimensions` | `146.6 × 70.6 × 8.25 mm` | H × B × T |
| `weight` | `187 g` | |
| `ipRating` | `IP68` | |
| `connectivity` | `Wi-Fi 6E · Bluetooth 5.3 · NFC · USB-C 3.2` | |
| `availableColors[]` | `Natural Titanium …` | englische Originalnamen |
| `updatesUntil` | `null` | Apple nennt kein festes Datum |
| `confirmed[]` | `["ram", "battery", …]` | Felder vom Hersteller oder von zwei übereinstimmenden Quellen |
| `fieldSources{}` | `{"weight": "Apple (offiziell)"}` | Quelle pro Feld |
| `sources[]` | TechAPI, Wikipedia | mit Link und Lizenz |
| `note` | | Hinweise, z. B. zwei Akkuwerte (SIM/eSIM) |

Ein fehlender Wert ist `null` (bzw. `[]`). **Lieber leer als falsch.**

### Ausführliches Datenblatt (`specs`)

Zusätzlich hat jedes Gerät ein ausführliches Datenblatt in Abschnitten: `launch`, `body`, `display`, `platform`, `memory`, `mainCamera`, `selfieCamera`, `comms`, `battery`, `misc`. Jedes Feld hat die Form `{"value": …, "source": …}`; leere Felder fehlen. Quelle sind die offiziellen Herstellerwerte bzw. die strukturierten TechAPI-Felder – nicht die GSMArena-Rohdaten, die TechAPI teilweise mitführt.

## Regeln

0. **Hersteller zuerst:** Steht ein Wert im offiziellen Datenblatt des Herstellers (Apple: support.apple.com Tech Specs; Samsung: samsungmobilepress.com Tech Specs; Google: support.google.com/pixelphone Tech Specs), gilt dieser Wert. Löst der Hersteller einen Widerspruch, ist er erledigt. Welche Quelle ein Feld hat, steht pro Gerät in `fieldSources`. Änderungen gegenüber dem Abgleich stehen in `review/official_changes.json`.
1. **Weitere Quellen:** [TechAPI](https://github.com/GetTechAPI/TechAPI) (CC BY-SA 4.0) und Wikipedia (CC BY-SA 4.0) für alles, was der Hersteller nicht veröffentlicht (z. B. RAM und Akku-mAh bei Apple). Keine Übernahme aus GSMArena, XDA o. Ä.
2. **Abgleich:** Stimmen TechAPI und Wikipedia überein → Feld kommt in `confirmed[]`.
   Toleranzen: Gewicht ±1.5 g, Masse ±0.15 mm, Display ±0.06", Akku ±0.5 % (mind. 10 mAh).
3. **Widerspruch:** Zuerst werden die TechAPI-Einzeldatensätze (pro Modellnummer) als Zweitmeinung geprüft. Bleibt der Widerspruch, bleibt das Feld **leer** und landet in `review/conflicts.json`.
4. **Nur eine Quelle:** Wert wird übernommen, aber nicht als bestätigt markiert (z. B. Farben nur aus Wikipedia, Laden/Konnektivität nur aus TechAPI).
5. **Plausibilität:** RAM 0–32 GB (kein RAM bei Tastenhandys), Akku 300–12 000 mAh, Gewicht 50–500 g, Display 1–10", Masse 3–260 mm.
6. **Modellnummern**, die TechAPI mehreren Modellen zuordnet, werden weggelassen.
7. **Samsung:** TechAPI hat pro Modell viele Datensätze (Speicher, Region, Importquelle). Verglichen wird der häufigste TechAPI-Wert. RAM/Speicher gelten als bestätigt, wenn der TechAPI-Wert eine der Wikipedia-Ausführungen ist. Bei mehreren Prozessoren (Exynos/Snapdragon) steht ein Hinweis in `note`.
9. **Weitere Samsung-Modelle (Europa):** Ein Modell = eine Samsung-Modellnummern-Familie mit mindestens einer europäischen Variante (SM-…F/FN/B, GT-, SGH-). Werte aus Samsungs Spec-Tabellen, sonst TechAPI (dann als «TechAPI» markiert, nicht bestätigt). RAM/Speicher aus automatisch gelesenen Herstellertabellen nur, wenn TechAPI denselben Wert kennt. Vor 2013 bleiben RAM/Speicher leer, wenn nur TechAPI sie nennt.
10. **Übrige Marken (alle ausser Apple, Samsung, Google Pixel):** Ein Modell = alle TechAPI-Datensätze mit gleichem bereinigtem Namen (ohne Region, Speicher, Edition, Modellcode). Aufgenommen wird ein Modell, wenn mindestens ein Datensatz den Markt «Europe» nennt; ohne Marktangabe nur bei Marken, die in Europa verkauft werden, und nur vor 2016. Modelle mit Betreiber-/Ländercodes ausserhalb Europas (z. B. Verizon, docomo, CN, US) und Tablets (ab 7") fallen weg. Widersprechen sich die Datensätze bei Akku, Gewicht, Display, Massen oder Chip, bleibt das Feld leer. Vor 2013 kein Speicher, RAM nur plausibel zum Jahr (vor 2010 ≤ 512 MB). Die Märkte stehen in `markets`. Herstellerwerte kommen Marke für Marke dazu (`tools/official_raw/<marke>.txt`, gelesen von den offiziellen Spec-Seiten): Stimmt der Herstellerwert mit TechAPI überein → `confirmed`. Fehlt TechAPI → Herstellerwert. Widerspruch: Masse, Gewicht, Akku und Displaygrösse nimmt der Hersteller; bei Chip, Auflösung, Speicher und Android bleibt TechAPI (mögliche Lesefehler). Jeder Widerspruch steht in `review/official_mismatch.json`.
11. **Wikipedia-Abgleich (übrige Marken):** Für jedes Modell wird der passende englische Wikipedia-Artikel gesucht (Infobox, Erscheinungsjahr ±1). Gleiche Werte → `confirmed`. Widerspruch → Feld leer, Eintrag in `review/conflicts.json`. Nur Wikipedia → übernommen. Felder mit Herstellerwert bleiben unberührt. Bei Handys vor 2012 gilt «1 GB RAM» aus TechAPI als Platzhalter und wird weggelassen.
8. **Faltbare:** Masse zugeklappt und aufgeklappt; nennt TechAPI nur das Aussendisplay, wird es zusätzlich angezeigt.

## Aktualisieren (monatlich)

```
git clone --depth 1 https://github.com/GetTechAPI/TechAPI.git
# neue Modelle in tools/wiki_apple.py (bzw. tools/wiki_<marke>.py) eintragen
python3 tools/build.py TechAPI .
```

Danach `review/conflicts.json` ansehen, committen und pushen. Die App merkt die neue `version` automatisch.

## Lizenz und Namensnennung

Die Daten stehen unter **Creative Commons Namensnennung – Weitergabe unter gleichen Bedingungen 4.0 (CC BY-SA 4.0)**.

- Data from TechAPI – <https://github.com/GetTechAPI/TechAPI> (CC BY-SA 4.0)
- Wikipedia, englische Ausgabe – Infoboxen der jeweiligen iPhone-Artikel (CC BY-SA 4.0); der Link steht in jedem Gerät unter `sources`.

Wer diese Daten weiterverwendet, muss die Quellen nennen und abgeleitete Daten ebenfalls unter CC BY-SA 4.0 veröffentlichen.

Kontakt: A1N · a1n.oneapps@gmail.com
