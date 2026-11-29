# lite-addon-homebrew

[:de: Deutsches README](README.md)

[![CI](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml/badge.svg)](https://github.com/openccu-lite/lite-addon-homebrew/actions/workflows/ci.yml)

**Homebrew devices for [openccu-lite](https://github.com/openccu-lite/openccu-lite):** the device descriptions, device
pictures and device database entries of the homebrew devices (`HB-*`, built with
[AskSin++](https://github.com/pa-pa/AskSinPP)), so that `rfd` can pair and drive them.

The addon **replaces the [JP-HB-Devices](https://github.com/jp112sdl/JP-HB-Devices-addon) addon** on openccu-lite. The
data comes from [OpenCCU-Base](https://github.com/OpenCCU/OpenCCU-Base), which took the homebrew devices over from
JP-HB-Devices; a CI reads it from every new OpenCCU-Base release and builds the addon from it.

> **Status:** no release yet. The first one comes once an OpenCCU-Base release contains the homebrew devices. Until
> then the CI builds and checks the package as a dry run from the pull request by which OpenCCU-Base takes them in.

## What it is

- **Data only.** One package for every architecture, with no program and no process of its own. The addon runs
  confined (as its own user) and needs no privilege.
- **The system puts the data in place.** The manifest `openccu-lite.json` declares the device data; at the install and
  at every update the system links the device descriptions where `rfd` reads them, restarts `rfd`, and serves the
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
same device descriptions under the same file names. How the move goes with paired devices is checked before the first
release and described here. Device descriptions edited by hand (JP-HB-Devices' `customized_firmware`) are not taken
over by this addon.

## Devices

The list is generated from the data at every release.

<!-- devices -->
_No release yet._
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
- `upstream.json` names the OpenCCU-Base release the last release was built from; `data/` holds its device list and
  the checksums of all files, which a new revision is compared against.

### Releases

- A release is a tag `v<version>` on `main` (`release.yml`): the manifest's version and the `CHANGELOG.md` entry must
  match, and the package must be built from an OpenCCU-Base release, never from a pull request.
  `scripts/prepare-release.sh <OpenCCU-Base tag>` prepares it.
- The version is the addon's own: new device types raise the second number, changed data the third. The release notes
  name the OpenCCU-Base tag and commit.
- `auto-release.yml` checks daily for a new OpenCCU-Base release, builds and tests from it, and releases only when the
  homebrew data changed. The repository variable `AUTO_RELEASE` switches it: `off` (the default) only checks and
  reports news in an issue, `draft` creates a draft release, `publish` publishes it. Removed device types are never
  released automatically.
