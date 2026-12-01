# Changelog

## [Unreleased]

## [3.89.14] - 2026-12-01

- The homebrew devices of OpenCCU-Base [3.89.14](https://github.com/OpenCCU/OpenCCU-Base/tree/3.89.14) plus the later commits up to [`713f0116a39a`](https://github.com/OpenCCU/OpenCCU-Base/commit/713f0116a39a0450030b8a374718cbcd8b45c909): 86 device types.
- The first release: the homebrew devices (`HB-*`, AskSin++) as a data-only openccu-lite addon, replacing
  JP-HB-Devices. The device descriptions, device pictures and device database entries are taken unchanged from
  OpenCCU-Base, which took them over from the [JP-HB-Devices addon](https://github.com/jp112sdl/JP-HB-Devices-addon)
  in [pull request #414](https://github.com/OpenCCU/OpenCCU-Base/pull/414). OpenCCU-Base has not tagged a release with
  them yet, so this one is built from 3.89.14 plus the merge of that pull request; from the next OpenCCU-Base release
  on, the addon is built and released automatically, with the OpenCCU-Base tag as its version.
- Thanks to [@jp112sdl](https://github.com/jp112sdl), who wrote JP-HB-Devices and brought it into OpenCCU-Base, and
  to the other authors of device descriptions and pictures in it: [@stan23](https://github.com/stan23) (`HB-LC-Dim5PWM-CV`), Stefan
  Macher ([@SteMaker](https://github.com/SteMaker), `HB-LC-Bl2-RD`) and [@trilu2000](https://github.com/trilu2000) (`HB-CDL-6`).
- Licence: the device descriptions and device database entries are under the Apache License 2.0, as their authors
  licensed them for OpenCCU-Base; the device pictures keep the licences of their authors (Icons8, Flaticon/popcic,
  the KNX-UF iconset; `hb-lc-bl2-rd` and `hb-cdl-6` Apache 2.0); the addon's scripts are MIT. Every notice is in
  `homebrew/NOTICE.md` in the package.
- Needs openccu-lite 2.1.0-dev.1 or newer (the system places the device data). JP-HB-Devices has to be uninstalled
  first: the system refuses the install while its device descriptions are there, and names the file.
