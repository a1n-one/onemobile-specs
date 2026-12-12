# OneMobile Specs

Offene, geprüfte Handy-Datenbank für die Android-App **OneMobile** (Handy-Lebenslauf) von A1N.
Die App lädt die Daten automatisch, damit niemand Specs eintippen muss.

**Data from TechAPI** · Wikipedia · Lizenz: [CC BY-SA 4.0](LICENSE)

## Inhalt

| Hersteller | Geräte | Stand |
|---|---|---|
| Apple (alle iPhones 2007–2026) | 55 | 2026-12-05 |
| Samsung: alle in Europa verkauften Handys (Galaxy S, Note, Z, A, M, J, Xcover, ältere Galaxy-Modelle, Tastenhandys) | 456 | 2026-12-12 |
| Google Pixel (Pixel 1 bis Pixel 11, inkl. Fold) | 38 | 2026-12-12 |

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
