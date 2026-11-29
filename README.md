# lite-addon-homebrew

[:uk: English README](README.en.md)

[![CI](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml/badge.svg)](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml)

**Homebrew-Geräte für [openccu-lite](https://github.com/openccu-lite/openccu-lite):** die Gerätebeschreibungen,
Gerätebilder und Einträge der Gerätedatenbank der Homebrew-Geräte (`HB-*`, gebaut mit
[AskSin++](https://github.com/pa-pa/AskSinPP)), damit `rfd` sie anlernen und bedienen kann.

Das Addon **ersetzt das Addon [JP-HB-Devices](https://github.com/jp112sdl/JP-HB-Devices-addon)** auf openccu-lite. Die
Daten kommen aus [OpenCCU-Base](https://github.com/OpenCCU/OpenCCU-Base), das die Homebrew-Geräte aus JP-HB-Devices
übernommen hat; eine CI liest sie aus jedem neuen OpenCCU-Base-Release und baut daraus das Addon.

> **Stand:** noch kein Release. Das erste kommt, sobald ein OpenCCU-Base-Release die Homebrew-Geräte enthält. Bis
> dahin baut und prüft die CI das Paket probeweise aus dem Stand des Pull Requests, mit dem OpenCCU-Base sie aufnimmt.

## Was es ist

- **Nur Daten.** Ein Paket für alle Architekturen, ohne Programm und ohne eigenen Prozess. Das Addon läuft
  eingeschränkt (als eigener Benutzer) und braucht kein Zusatzrecht.
- **Das System legt die Daten an ihren Platz.** Das Manifest `openccu-lite.json` meldet die Gerätedaten an; das System
  verlinkt bei der Installation und bei jedem Update die Gerätebeschreibungen dorthin, wo `rfd` sie liest, startet
  `rfd` neu und stellt die Bilder unter den gewohnten Adressen der CCU bereit (`/config/img/devices/50/…`,
  `/config/img/devices/250/…`). Bei der Deinstallation entfernt es genau das wieder. Dafür braucht es eine
  openccu-lite-Version, die diese Gerätedaten kennt; ältere Versionen lehnen die Installation ab.
- **Was drin ist:** genau das, was `rfd` und die Bilder brauchen:
  - die Gerätebeschreibungen (`rftypes/hb-*.xml`, `hb_*.xml`),
  - die Gerätebilder in 50 und 250 Pixeln,
  - die Einträge der Gerätedatenbank (Gerätetyp → Bild, Beschreibung) als `devdb.tcl` in der Form von `DEVDB.tcl`,
  - die Geräteliste als `devices.json` und die Herkunft jeder Datei als `SOURCE.json`.
- **Was nicht drin ist:** alles, was nur die WebUI der CCU betrifft (Easymodes, Kanalsteuerungen, Dialoge, Patches).
  openccu-lite hat keine WebUI. Namen von Kanälen und Parametern und die Verknüpfungsprofile bekommt
  [Homematic Manager](https://github.com/hobbyquaker/homematic-manager) aus seinen eigenen Gerätedaten.
- **Nicht für die CCU3 und OpenCCU:** OpenCCU bringt die Homebrew-Geräte selbst mit; das Installationsscript bricht
  dort ab.

## Wechsel von JP-HB-Devices

JP-HB-Devices wird aus dem Katalog von openccu-lite genommen; eine installierte Kopie läuft weiter. Beide Addons bringen
dieselben Gerätebeschreibungen unter denselben Dateinamen. Wie der Wechsel mit angelernten Geräten abläuft, wird vor
dem ersten Release geprüft und hier beschrieben. Selbst geänderte Gerätebeschreibungen (`customized_firmware` von
JP-HB-Devices) übernimmt dieses Addon nicht.

## Geräte

Die Liste wird bei jedem Release aus den Daten erzeugt.

<!-- devices -->
_Noch kein Release._
<!-- /devices -->

## Quellen und Lizenzen

- **Gerätebeschreibungen und Einträge der Gerätedatenbank:** aus OpenCCU-Base, ursprünglich aus JP-HB-Devices von
  jp112sdl und Mitwirkenden. jp112sdl hat seine Arbeit dafür zusätzlich unter die
  [Apache-Lizenz 2.0](LICENSES/Apache-2.0.txt) gestellt; JP-HB-Devices selbst bleibt unter CC BY-NC-SA 4.0. Die
  Beiträge anderer stehen unter den Bedingungen, unter denen OpenCCU-Base sie veröffentlicht.
- **Gerätebilder:** die meisten stammen von [Icons8](https://icons8.com) ([Icons8-Lizenz](https://icons8.com/license))
  und von [popcic](https://www.flaticon.com/authors/popcic/others?author_id=6817) auf
  [Flaticon](https://www.flaticon.com) (freie Flaticon-Lizenz mit Namensnennung); OpenCCU-Base nennt außerdem das
  [KNX-UF-Iconset](https://github.com/OpenAutomationProject/knx-uf-iconset)
  ([CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/)).
- **Die Scripte, das Manifest und die erzeugten Dateien des Addons:** [MIT](LICENSE).

Im Paket stehen alle Hinweise in `homebrew/NOTICE.md` ([NOTICE.md](NOTICE.md)), die Lizenztexte in
`homebrew/LICENSES/`.

## Entwicklung

```sh
scripts/pipeline.sh                 # OpenCCU-Base holen (upstream.json), Daten herausziehen, Paket bauen
python3 -m unittest discover -s test -p 'test_*.py'
test/rfd-load.sh build/data         # rfd lädt jeden Gerätetyp (Docker, hm-radio-simulator)
```

- `scripts/extract.py` zieht die Homebrew-Geräte aus einem OpenCCU-Base-Stand: jede Datei, deren Name mit `hb-` oder
  `hb_` beginnt, aus den Gerätebeschreibungen, den Gerätebildern und der Gerätedatenbank. Es prüft dabei gegen den Rest
  des Stands: keine Gerätebeschreibung außerhalb dieser Auswahl mit einem `HB-`-Typ, keine Modell-ID, die ein
  Standardgerät schon hat, kein Typ, der genau dasselbe erkennt wie ein anderer, kein fehlendes Bild.
- Die Tests prüfen das Paket: wohlgeformtes XML in der angegebenen Kodierung, keine Kollision mit den
  Standard-Gerätetypen, jedes Bild vorhanden, Manifest, Lizenzen und Namensnennungen. Der Ladetest startet das echte
  `rfd` eines OpenCCU-Base-Releases im [hm-radio-simulator](https://github.com/openccu-lite/hm-radio-simulator) mit den
  Standard-Gerätebeschreibungen und denen des Addons, legt von jedem Gerätetyp ein Gerät an und liest seine
  Beschreibungen und Paramsets.
- `upstream.json` nennt den OpenCCU-Base-Release, aus dem das letzte Release gebaut ist; `data/` hält dessen
  Geräteliste und die Prüfsummen aller Dateien, gegen die ein neuer Stand verglichen wird.

### Releases

- Ein Release ist ein Tag `v<Version>` auf `main` (`release.yml`): Version im Manifest und Eintrag im `CHANGELOG.md`
  müssen passen, und das Paket muss aus einem OpenCCU-Base-Release gebaut sein, nie aus einem Pull Request.
  `scripts/prepare-release.sh <OpenCCU-Base-Tag>` bereitet es vor.
- Die Version ist die eigene des Addons: neue Gerätetypen erhöhen die zweite Stelle, geänderte Daten die dritte. Die
  Release-Notizen nennen den OpenCCU-Base-Tag und -Commit.
- `auto-release.yml` prüft täglich, ob es einen neuen OpenCCU-Base-Release gibt, baut und testet daraus und
  veröffentlicht nur, wenn sich die Homebrew-Daten geändert haben. Die Repository-Variable `AUTO_RELEASE` schaltet das:
  `off` (Vorgabe) prüft nur und meldet Neues in einem Issue, `draft` legt ein Release als Entwurf an, `publish`
  veröffentlicht es. Entfernte Gerätetypen werden nie automatisch veröffentlicht.
