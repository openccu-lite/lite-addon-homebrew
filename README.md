# lite-addon-homebrew

[:uk: English README](README.en.md)

[![CI](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml/badge.svg)](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml)

**Homebrew-Geräte für [openccu-lite](https://github.com/openccu-lite/openccu-lite):** die Gerätebeschreibungen,
Gerätebilder und Einträge der Gerätedatenbank der Homebrew-Geräte (`HB-*`, gebaut mit
[AskSin++](https://github.com/pa-pa/AskSinPP)), damit `rfd` sie anlernen und bedienen kann.

Das Addon **ersetzt das Addon [JP-HB-Devices](https://github.com/jp112sdl/JP-HB-Devices-addon)** auf openccu-lite. Die
Daten kommen aus [OpenCCU-Base](https://github.com/OpenCCU/OpenCCU-Base), das die Homebrew-Geräte aus JP-HB-Devices
übernommen hat; eine CI liest sie aus jedem neuen OpenCCU-Base-Release und baut daraus das Addon.

> **Stand:** das erste Release ist `3.89.14`: OpenCCU-Base 3.89.14 plus die Übernahme der Homebrew-Geräte in
> OpenCCU-Base (Pull Request #414), die nach 3.89.14 kam. Ab dem nächsten OpenCCU-Base-Release baut und veröffentlicht
> die CI das Addon selbst. Es braucht openccu-lite 2.1.0-dev.1 oder neuer.

## Warum ein Addon?

OpenCCU hat die Homebrew-Geräte in seine Firmware übernommen, und dieses Addon baut genau auf diesen Daten auf. openccu-lite verfolgt dabei einen etwas anderen Ansatz: Das Image enthält nur die Grundausstattung, alles Weitere kommt bei Bedarf als Addon dazu. So bleibt das System für die Mehrheit, die keine Homebrew-Geräte einsetzt, schlank. Wer AskSin++-Geräte betreibt, bekommt mit dem Addon denselben Gerätestand wie unter OpenCCU, automatisch aktualisiert mit jedem OpenCCU-Base-Release.

## Was es ist

- **Nur Daten.** Ein Paket für alle Architekturen, ohne Programm und ohne eigenen Prozess. Das Addon läuft
  eingeschränkt (als eigener Benutzer) und braucht kein Zusatzrecht.
- **Das System legt die Daten an ihren Platz.** Das Manifest `openccu-lite.json` meldet die Gerätedaten an; das System
  legt bei der Installation und bei jedem Update die Gerätebeschreibungen dorthin, wo `rfd` sie liest, startet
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
dieselben Gerätebeschreibungen unter denselben Dateinamen, deshalb lehnt das System die Installation ab, solange
JP-HB-Devices installiert ist, und nennt die Datei. Also zuerst JP-HB-Devices deinstallieren, dann gleich dieses Addon
installieren; das System startet `rfd` neu, sobald die Gerätebeschreibungen an ihrem Platz sind. Wie sich angelernte
Geräte beim Wechsel verhalten, wird noch auf einem Testsystem geprüft und hier ergänzt. Selbst geänderte Gerätebeschreibungen (`customized_firmware` von
JP-HB-Devices) übernimmt dieses Addon nicht.

## Geräte

Die Liste wird bei jedem Release aus den Daten erzeugt.

<!-- devices -->
| Gerätetyp | Beschreibung | Modell-ID | Datei |
| --- | --- | --- | --- |
| `HB-CDL-6` | Codelock device | 0xF6A9 | `hb-cdl-6.xml` |
| `HB-DIS-EP-42BW` | battery powered ePaper Display 4.2 b/w | 0xF343 | `hb-dis-ep-42bw_e_v1_0.xml` |
| `HB-DIS-EP-42BW` | battery powered ePaper Display 4.2 b/w | 0xF343 | `hb-dis-ep-42bw_e_v1_1.xml` |
| `HB-DIS-EP-42BW-MAINS` | mains powered ePaper Display 4.2 b/w | 0xF353 | `hb-dis-ep-42bw_e_v1_1_mains.xml` |
| `HB-DIS-EP-75BW` | battery powered ePaper Display 7.5 b/w | 0xF347 | `hb-dis-ep-75bw_e_1_0.xml` |
| `HB-DIS-EP-75BW-MAINS` | mains powered ePaper Display 7.5 b/w | 0xF357 | `hb-dis-ep-75bw_mains_e_1_0.xml` |
| `HB-EPTR-DPM` | EPEVER Solar Charger and DPM Power Supply | 0xF361 | `hb-eptr-dpm.xml` |
| `HB-ES-PMSw1-USB` | homebrew power meter switch actuator 1-channel for USB | 0xF35A | `hb-es-pmsw1-usb.xml` |
| `HB-GD-Sw1-TH-TS` | Garagentor-Aktor, Kontaktschnittstelle und Temperatur-/Luftfeuchtemessung | 0xF35C | `hb-gd-sw1-th-ts.xml` |
| `HB-IBUT-8` | iButton Control | 0xF206 | `hb-ibut-8.xml` |
| `HB-IR-Rcv-RC` | IR Receiver Remote Control | 0xF33D | `hb-ir-rcv-rc.xml` |
| `HB-LC-Bl1-FM-BAT` | battery powered radio-controlled blind actuator 1-channel (flush-mount) | 0xF321 | `hb-lc-bl1-fm-bat.xml` |
| `HB-LC-Bl1-Velux` | battery powered radio-controlled blind actuator 1-channel for Velux | 0xF20A | `hb-lc-bl1-fm-bat.xml` |
| `HB-LC-Bl1PBU-FM` | HM-LC-Bl1PBU-FM mit alternativer FW | 0xF337 | `hb-lc-bl1pbu-fm.xml` |
| `HB-LC-Bl2-RD` | HB-LC-Bl2-RD, zwei Rolladenaktoren plus Regensensor | 0xFA00 | `hb-lc-bl2-rd.xml` |
| `HB-LC-Dim5PWM-CV` | 5-fach LED PWM Dimmer | 0xF511 | `hb-lc-dim5pwm-cv.xml` |
| `HB-LC-Sw1-FM` | HM-LC-Sw1-FM mit alternativer FW | 0xF502 | `hb-lc-sw1-fm.xml` |
| `HB-LC-Sw1-TP` | radio-controlled switch actuator 1-channel, with time profile | 0xF323 | `hb_switch_tp.xml` |
| `HB-LC-Sw12-FM` | 12fach Schaltaktor | 0xF320 | `hb-lc-sw12-fm.xml` |
| `HB-LC-Sw1PBU-FM` | HM-LC-Sw1PBU-FM mit alternativer FW | 0xF335 | `hb-lc-sw1pbu-fm.xml` |
| `HB-LC-Sw2-FM` | HM-LC-Sw2-FM mit alternativer FW | 0xF501 | `hb-lc-sw2-fm.xml` |
| `HB-LC-Sw2-TP` | radio-controlled switch actuator 2-channel, with time profile | 0xF324 | `hb_switch_tp.xml` |
| `HB-LC-Sw2PBU-FM` | HM-LC-Sw2PBU-FM mit alternativer FW | 0xF336 | `hb-lc-sw2pbu-fm.xml` |
| `HB-LC-Sw3-LIDL` | radio-controlled switch actuator 3-channel | 0xF326 | `hb-lc-sw3-lidl.xml` |
| `HB-LC-Sw4-TP` | radio-controlled switch actuator 4-channel, with time profile | 0xF325 | `hb_switch_tp.xml` |
| `HB-LC-SwX-TP` | radio-controlled switch actuator X-channel, with time profile | 0xF322 | `hb_switch_tp.xml` |
| `HB-OU-AF-SEN-TEMP` | AirFlap control with Temperature sensor | 0xF340 | `hb-ou-af-sen-temp.xml` |
| `HB-OU-MOT-FAN` | PWM fan control | 0xF349 | `hb-ou-mot-fan.xml` |
| `HB-OU-MOT-FAN-RPM` | PWM fan control with rpm monitoring | 0xF34F | `hb-ou-mot-fan-rpm.xml` |
| `HB-OU-MOT-SERVO` | Servo motor control | 0xF348 | `hb-ou-mot-servo.xml` |
| `HB-OU-MOT-WIN` | Window motor control | 0xF35B | `hb-ou-mot-win.xml` |
| `HB-OU-MP3-LED` | MP3 Player with adressable LED | 0xF344 | `hb-ou-mp3-led.xml` |
| `HB-OU-RGB-TEALIGHT` | mains powered tealight with WS2812B RGB LED | 0xF351 | `hb-ou-rgb-tealight.xml` |
| `HB-OU-RGB-TEALIGHT-BAT` | battery powered tealight with WS2812B RGB LED | 0xF350 | `hb-ou-rgb-tealight-bat.xml` |
| `HB-OU-RGBW-LED-FX` | adressable LED FX Controller | 0xF352 | `hb-ou-rgbw-led-fx.xml` |
| `HB-RC-10-POS` | 10 channel RemoteControl | 0xF32C | `hb-rc-x-pos.xml` |
| `HB-RC-12-EP-BW` | RemoteControl with ePaper b/w | 0xF346 | `hb-rc-12-ep-bw.xml` |
| `HB-RC-12-EP-C` | RemoteControl with ePaper Color | 0xF345 | `hb-rc-12-ep-c.xml` |
| `HB-RC-2-PBU-LED` | 2 remote channel push button with led | 0xF330 | `hb-rc-2-pbu-led.xml` |
| `HB-RC-4-Dis-TH` | RemoteControl with Display and Temperature measurement | 0xF32F | `hb-rc-4-dis-th.xml` |
| `HB-RC-4-Dis-TH-CRG` | RemoteControl with Display and Temperature measurement (LiPo) | 0xF32E | `hb-rc-4-dis-th-crg.xml` |
| `HB-RC-4-TOUCH` | HB Remote Control 4 Touch | 0xF32D | `hb-rc-4-touch.xml` |
| `HB-RC-6-PBU-LED` | 6 remote channel push button with led | 0xF33E | `hb-rc-6-pbu-led.xml` |
| `HB-RC-X-POS` | multi channel RemoteControl | 0xF32B | `hb-rc-x-pos.xml` |
| `HB-Sec-RHS-3` | HB Rotary Handle Sensor with battery state | 0xF209 | `hb-sec-rhs-3.xml` |
| `HB-Sw1-TH-SC` | Schalt-Aktor, Kontaktschnittstelle und Temperatur-/Luftfeuchtemessung | 0xF35D | `hb-sw1-th-sc.xml` |
| `HB-UNI-DMX-Master` | Universal Simple DMX Controller (Master) | 0xF342 | `hb-uni-dmx-master_le_v10.xml` |
| `HB-UNI-RGB-LED-CTRL` | Adressable RGB LED Controller | 0xF341 | `hb-uni-rgb-led-ctrl.xml` |
| `HB-UNI-Sen-CAP-MOIST` | kapazitiver Bodenfeuchtesensor | 0xF311 | `hb-uni-sen-cap-moist.xml` |
| `HB-UNI-Sen-CAP-MOIST-T` | kapazitiver Bodenfeuchtesensor mit Temperaturmessung | 0xF312 | `hb-uni-sen-cap-moist-t.xml` |
| `HB-UNI-Sen-CURRENT` | universeller Stromsensor | 0xF34E | `hb-uni-sen-current.xml` |
| `HB-UNI-Sen-DIST-TOF` | universeller Time-of-Flight Entfernungsmesser | 0xF9D7 | `hb-uni-sen-dist-tof.xml` |
| `HB-UNI-Sen-DIST-US` | universeller Ultraschall Entfernungsmesser | 0xF9D6 | `hb-uni-sen-dist-us.xml` |
| `HB-UNI-Sen-DUMMY-BEACON` | Dummy Beacon Device | 0xF3FF | `hb-uni-sen-dummy-beacon.xml` |
| `HB-UNI-Sen-DUMMY-BEACON-V2` | Dummy Beacon Device V2 | 0xF3FE | `hb-uni-sen-dummy-beacon-v2.xml` |
| `HB-UNI-Sen-DUST` | NovaFitness SDS011 Feinstaubsensor | 0xF314 | `hb-uni-sen-dust.xml` |
| `HB-UNI-Sen-IAQ` | universeller Luftg&uuml;tesensor | 0xF1D1 | `hb-uni-sen-iaq.xml` |
| `HB-UNI-Sen-LDR-SC` | LDR-Ger&auml;tesensor mit Schliesserkontakt | 0xF313 | `hb-uni-sen-ldr-sc.xml` |
| `HB-UNI-Sen-LEV-TOF` | universeller Time-of-Flight F&uuml;llstandsmesser | 0xF9D3 | `hb-uni-sen-lev-tof.xml` |
| `HB-UNI-Sen-LEV-US` | universeller Ultraschall F&uuml;llstandsmesser | 0xF9D2 | `hb-uni-sen-lev-us.xml` |
| `HB-UNI-Sen-LEV-US` | universeller Ultraschall F&uuml;llstandsmesser | 0xF9D2 | `hb-uni-sen-lev-us_e_v1_1.xml` |
| `HB-UNI-Sen-LEV-US` | universeller Ultraschall F&uuml;llstandsmesser | 0xF9D2 | `hb-uni-sen-lev-us_ge_v1_2.xml` |
| `HB-UNI-Sen-PC-WM` | PulseCounter WaterMeter | 0xF315 | `hb-uni-sen-pc-wm.xml` |
| `HB-UNI-Sen-PF-SC` | Tierklappensensor | 0xF34D | `hb-uni-sen-pf-sc.xml` |
| `HB-UNI-Sen-PH` | universeller PH-Sensor | 0xF316 | `hb-uni-sen-ph.xml` |
| `HB-UNI-Sen-PH-ORP` | universeller PH- u. ORP-Sensor | 0xF317 | `hb-uni-sen-ph-orp.xml` |
| `HB-UNI-Sen-POOL` | Pool Multidevice | 0xF318 | `hb-uni-sen-pool.xml` |
| `HB-UNI-Sen-PRESS` | universeller 1..x Drucksensor | 0xE901 | `hb-uni-sen-press.xml` |
| `HB-UNI-Sen-PRESS-SC` | universeller Drucksensor mit Trigger- / Schaltausgang | 0xE902 | `hb-uni-sen-press-sc.xml` |
| `HB-UNI-Sen-RFID-RC` | RFID Remote Control | 0xF33C | `hb-uni-sen-rfid-rc.xml` |
| `HB-UNI-Sen-TEMP-DS18B20` | Universal 1..8x Temperatursensor DS18B20 | 0xF301 | `hb-uni-sen-temp.xml` |
| `HB-UNI-Sen-TEMP-IR` | Universal Infrarot Temperatursensor | 0xF308 | `hb-uni-sen-temp-ir.xml` |
| `HB-UNI-Sen-TEMP-MAX6675` | MAX6675 Temperatursensor | 0xF309 | `hb-uni-sen-temp-max6675.xml` |
| `HB-UNI-Sen-TEMP-MAX6675-DT` | MAX6675 Temperatur-Differenzsensor | 0xF310 | `hb-uni-sen-temp-max6675-dt.xml` |
| `HB-UNI-Sen-TEMP-SC` | Temperatursensor mit Grenzwert-Schliesserkontakt | 0xF306 | `hb-uni-sen-temp-sc.xml` |
| `HB-UNI-Sen-VOLT` | universeller Spannungsmesser | 0xF34A | `hb-uni-sen-volt.xml` |
| `HB-UNI-Sen-WEA` | universeller Wetterdatensensor | 0xF1D0 | `hb-uni-sen-wea.xml` |
| `HB-UNI-Sen-WEA` | universeller Wetterdatensensor | 0xF1D0 | `hb-uni-sen-wea_e_v12.xml` |
| `HB-UNI-Sen-WEA` | universeller Wetterdatensensor | 0xF1D0 | `hb-uni-sen-wea_e_v13.xml` |
| `HB-UNI-Sen-WEA` | universeller Wetterdatensensor | 0xF1D0 | `hb-uni-sen-wea_ge_v14.xml` |
| `HB-UNI-Sen-WEA` | universeller Wetterdatensensor | 0xF1D0 | `hb-uni-sen-wea_le_v10.xml` |
| `HB-UNI-Sen-WEIGHT` | universeller W&auml;gesensor | 0xF34B | `hb-uni-sen-weight.xml` |
| `HB-UNI-Sen-WEIGHT-SC` | universeller W&auml;gesensor mit Schlie&szlig;erkontakt | 0xF34C | `hb-uni-sen-weight-sc.xml` |
| `HB-UNI-SenAct-4-4-RC` | 4x Aktor u. 4x Taster | 0xF332 | `hb-uni-senact-4-4-rc.xml` |
| `HB-UNI-SenAct-4-4-RC-BAT` | 4x Aktor u. 4x Taster (Batteriebetrieb) | 0xF334 | `hb-uni-senact-4-4-rc-bat.xml` |
| `HB-UNI-SenAct-4-4-SC` | 4x Aktor u. 4x Kontakt | 0xF331 | `hb-uni-senact-4-4-sc.xml` |
| `HB-UNI-SenAct-4-4-SC-BAT` | 4x Aktor u. 4x Kontakt (Batteriebetrieb) | 0xF333 | `hb-uni-senact-4-4-sc-bat.xml` |
| `HB-UNI-SenAct-8-8-RC` | 8x Aktor u. 8x Taster | 0xF338 | `hb-uni-senact-8-8-rc.xml` |
| `HB-UNI-SenAct-8-8-RC-BAT` | 8x Aktor u. 8x Taster (Batteriebetrieb) | 0xF339 | `hb-uni-senact-8-8-rc-bat.xml` |
| `HB-UNI-SenAct-8-8-SC` | 8x Aktor u. 8x Kontakt | 0xF33A | `hb-uni-senact-8-8-sc.xml` |
| `HB-UNI-SenAct-8-8-SC-BAT` | 8x Aktor u. 8x Kontakt (Batteriebetrieb) | 0xF33B | `hb-uni-senact-8-8-sc-bat.xml` |
| `HB-WDS40-THP-I` | sensor with temperature, humidity, air pressure (indoor) | 0xF305 | `hb-wds40-thp-o.xml` |
| `HB-WDS40-THP-O` | sensor with temperature, humidity, air pressure (outdoor) | 0xF307 | `hb-wds40-thp-o.xml` |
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
- `upstream.json` nennt den OpenCCU-Base-Release (`tag`) und den Commit (`ref`, `commit`), aus dem das letzte Release
  gebaut ist; ein Commit statt eines Tags steht nur mit einer Notiz (`note`) da, die sagt, was er ist; `data/` hält dessen
  Geräteliste und die Prüfsummen aller Dateien, gegen die ein neuer Stand verglichen wird.

### Releases

- **Die Version ist der OpenCCU-Base-Tag,** aus dem die Daten stammen: `3.89.14`, `3.89.15`, … Jeder neue
  OpenCCU-Base-Release ergibt ein Release des Addons, auch wenn sich die Homebrew-Daten nicht geändert haben (dann
  steht im Changelog „no change to the device data; follows OpenCCU-Base …“). Ein neues Paket aus denselben Daten
  (etwa nach einer Änderung an den Scripten) bekommt eine vierte Stelle: `3.89.14.1`.
- Ein Release ist ein Tag `v<Version>` auf `main` (`release.yml`): Version im Manifest und Eintrag im `CHANGELOG.md`
  müssen passen, und das Paket muss aus einem OpenCCU-Base-Release gebaut sein (oder aus einem Commit darauf, mit
  Notiz in `upstream.json`), nie aus einem Pull Request. `scripts/prepare-release.sh <OpenCCU-Base-Tag> [<Version>]`
  bereitet es vor. Die Release-Notizen nennen den OpenCCU-Base-Tag und -Commit.
- `auto-release.yml` prüft täglich, ob es einen neuen OpenCCU-Base-Release gibt, baut und testet daraus und
  veröffentlicht es, mit oder ohne Änderung an den Homebrew-Daten. Die Repository-Variable `AUTO_RELEASE` schaltet das:
  `publish` veröffentlicht (eingestellt), `draft` legt einen Entwurf an, `off` prüft nur und meldet Neues in einem
  Issue. Entfernte Gerätetypen werden nie automatisch veröffentlicht.
