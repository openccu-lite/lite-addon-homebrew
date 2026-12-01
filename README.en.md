# lite-addon-homebrew

[:de: Deutsches README](README.md)

[![CI](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml/badge.svg)](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml)

**Homebrew devices for [openccu-lite](https://github.com/openccu-lite/openccu-lite):** the device descriptions, device
pictures and device database entries of the homebrew devices (`HB-*`, built with
[AskSin++](https://github.com/pa-pa/AskSinPP)), so that `rfd` can pair and drive them.

The addon **replaces the [JP-HB-Devices](https://github.com/jp112sdl/JP-HB-Devices-addon) addon** on openccu-lite. The
data comes from [OpenCCU-Base](https://github.com/OpenCCU/OpenCCU-Base), which took the homebrew devices over from
JP-HB-Devices; a CI reads it from every new OpenCCU-Base release and builds the addon from it.

> **Status:** the first release is `3.89.14`: OpenCCU-Base 3.89.14 plus OpenCCU-Base's takeover of the homebrew devices
> (pull request #414), which came after 3.89.14. From the next OpenCCU-Base release on, the CI builds and publishes the
> addon by itself. It needs openccu-lite 2.1.0-dev.1 or newer.

## Why an addon?

OpenCCU took the homebrew devices into its firmware, and this addon is built from exactly that data. openccu-lite takes a slightly different approach: the image holds only the basics, everything else comes as an addon when it is needed. That keeps the system lean for the majority who use no homebrew devices. Whoever runs AskSin++ devices gets the same device set as on OpenCCU with this addon, updated automatically with every OpenCCU-Base release.

## What it is

- **Data only.** One package for every architecture, with no program and no process of its own. The addon runs
  confined (as its own user) and needs no privilege.
- **The system puts the data in place.** The manifest `openccu-lite.json` declares the device data; at the install and
  at every update the system places the device descriptions where `rfd` reads them, restarts `rfd`, and serves the
  pictures at the CCU's usual URLs (`/config/img/devices/50/…`, `/config/img/devices/250/…`). At the uninstall it
  removes exactly that again. This needs an openccu-lite version that knows such device data; older versions refuse
  the install.
- **What is in it:** exactly what `rfd` and the pictures need:
  - the device descriptions (`rftypes/hb-*.xml`, `hb_*.xml`),
  - the device pictures in 50 and 250 pixels,
  - the device database entries (device type → picture, description) as `devdb.tcl`, in the shape of `DEVDB.tcl`,
  - the device list as `devices.json` and the origin of every file as `SOURCE.json`.
- **What is not in it:** everything that concerns only the CCU's WebUI (easymodes, channel controls, dialogs,
  patches). openccu-lite has no WebUI. Channel and parameter names and the link profiles reach
  [Homematic Manager](https://github.com/hobbyquaker/homematic-manager) through its own device data.
- **Not for the CCU3 and OpenCCU:** OpenCCU brings the homebrew devices itself; the install script stops there.

## Moving from JP-HB-Devices

JP-HB-Devices is being taken out of openccu-lite's catalogue; an installed copy keeps running. Both addons bring the
same device descriptions under the same file names, so the system refuses the install while JP-HB-Devices is installed
and names the file. Uninstall JP-HB-Devices first, then install this addon right away; the system restarts `rfd` once
the device descriptions are in place. How paired devices behave during the move is still being checked on a test system
and will be added here. Device descriptions edited by hand (JP-HB-Devices' `customized_firmware`) are not taken
over by this addon.

## Devices

The list is generated from the data at every release.

<!-- devices -->
| Device type | Description | Model id | File |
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

## Sources and licences

- **Device descriptions and device database entries:** from OpenCCU-Base, originally from JP-HB-Devices by jp112sdl
  and contributors. jp112sdl additionally licensed his work for it under the
  [Apache License 2.0](LICENSES/Apache-2.0.txt); JP-HB-Devices itself stays under CC BY-NC-SA 4.0. The contributions
  of others are under the terms OpenCCU-Base publishes them with.
- **Device pictures:** most of them come from [Icons8](https://icons8.com) ([Icons8 licence](https://icons8.com/license))
  and from [popcic](https://www.flaticon.com/authors/popcic/others?author_id=6817) on
  [Flaticon](https://www.flaticon.com) (free Flaticon licence with attribution); OpenCCU-Base also names the
  [KNX-UF iconset](https://github.com/OpenAutomationProject/knx-uf-iconset)
  ([CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/)).
- **The addon's scripts, manifest and generated files:** [MIT](LICENSE).

In the package, every notice is in `homebrew/NOTICE.md` ([NOTICE.md](NOTICE.md)), the licence texts in
`homebrew/LICENSES/`.

## Development

```sh
scripts/pipeline.sh                 # fetch OpenCCU-Base (upstream.json), extract the data, build the package
python3 -m unittest discover -s test -p 'test_*.py'
test/rfd-load.sh build/data         # rfd loads every device type (Docker, hm-radio-simulator)
```

- `scripts/extract.py` takes the homebrew devices out of an OpenCCU-Base revision: every file whose name starts with
  `hb-` or `hb_` among the device descriptions, the device pictures and the device database. It checks them against the
  rest of the revision: no device description outside the selection with an `HB-` type, no model id a stock device has
  already, no type that matches exactly what another one matches, no missing picture.
- The tests check the package: well-formed XML in the declared encoding, no collision with the stock device types,
  every picture present, the manifest, the licences and attributions. The load test starts the real `rfd` of an
  OpenCCU-Base release in [hm-radio-simulator](https://github.com/openccu-lite/hm-radio-simulator) with the stock
  device descriptions plus the addon's, creates one device of every type and reads its descriptions and paramsets.
- `upstream.json` names the OpenCCU-Base release (`tag`) and the commit (`ref`, `commit`) the last release was built
  from; a commit instead of a tag stands there only with a note (`note`) that says what it is; `data/` holds its device list and
  the checksums of all files, which a new revision is compared against.

### Releases

- **The version is the OpenCCU-Base tag** the data comes from: `3.89.14`, `3.89.15`, … Every new OpenCCU-Base release
  gives a release of the addon, also when the homebrew data did not change (the changelog then says "no change to the
  device data; follows OpenCCU-Base …"). A new package of the same data (after a change to the scripts, say) takes a
  fourth part: `3.89.14.1`.
- A release is a tag `v<version>` on `main` (`release.yml`): the manifest's version and the `CHANGELOG.md` entry must
  match, and the package must be built from an OpenCCU-Base release (or a commit on top of one, with a note in
  `upstream.json`), never from a pull request. `scripts/prepare-release.sh <OpenCCU-Base tag> [<version>]` prepares it.
  The release notes name the OpenCCU-Base tag and commit.
- `auto-release.yml` checks daily for a new OpenCCU-Base release, builds and tests from it, and releases it, whether
  the homebrew data changed or not. The repository variable `AUTO_RELEASE` switches it: `publish` publishes (the
  setting), `draft` creates a draft, `off` only checks and reports news in an issue. Removed device types are never
  released automatically.
