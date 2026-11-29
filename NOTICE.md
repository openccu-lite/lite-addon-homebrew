# lite-addon-homebrew: notices and licences

The package holds two kinds of content under different licences.

## The addon's own files: MIT

`update_script`, `homebrew/rc.d`, `homebrew/www/icon.svg`, the manifest `openccu-lite.json`, the
generated `homebrew/devdb.tcl`, `homebrew/devices.json` and `homebrew/SOURCE.json` (their content is
taken from the data below), and the build scripts of the repository:
MIT, Copyright (c) 2026 Sebastian Raff (`LICENSES/MIT.txt`).

## The homebrew device data: from OpenCCU-Base

The device descriptions (`homebrew/rftypes/hb-*.xml`, `hb_*.xml`), the device pictures
(`homebrew/img/devices/50/hb-*.png`, `homebrew/img/devices/250/hb-*.png`) and the device database
entries (in `homebrew/devdb.tcl`) are taken unchanged from
[OpenCCU-Base](https://github.com/OpenCCU/OpenCCU-Base), which took them over from the
[JP-HB-Devices-addon](https://github.com/jp112sdl/JP-HB-Devices-addon) by jp112sdl and its
contributors (OpenCCU-Base pull request #414). `homebrew/SOURCE.json` names the release tag and
commit they come from and lists every file.

- **Device descriptions and device database entries:** Apache License 2.0
  (`LICENSES/Apache-2.0.txt`). jp112sdl relicensed his own work in the addon under the Apache
  License 2.0 for OpenCCU-Base, as an additional grant; the JP-HB-Devices-addon itself stays
  under CC BY-NC-SA 4.0. The contributions of others in these files are licensed by their
  authors for OpenCCU-Base under the same terms (`hb-lc-dim5pwm-cv.xml`: Marco (stan23);
  `hb-lc-bl2-rd.xml`: Stefan Macher (SteMaker); `hb-cdl-6.xml`: trilu2000). This package takes
  exactly what an OpenCCU-Base release holds, under the terms OpenCCU-Base publishes it with: a
  file OpenCCU-Base removes or replaces is removed or replaced here with the next release.
- **Device pictures:** most of them are not the work of the JP-HB-Devices-addon's authors. As
  OpenCCU-Base's `licenses/licenses.md` names them, they keep the licences of their authors:
  - icons from [Icons8](https://icons8.com), used under the free
    [Icons8 licence](https://icons8.com/license), which requires a link to Icons8;
  - icons by [popcic](https://www.flaticon.com/authors/popcic/others?author_id=6817) from
    [Flaticon](https://www.flaticon.com), used under the free Flaticon licence, which requires
    crediting the author and Flaticon;
  - icons of the [KNX-UF iconset](https://github.com/OpenAutomationProject/knx-uf-iconset) of the
    OpenAutomationProject, licensed under
    [CC BY-SA 3.0 DE](https://creativecommons.org/licenses/by-sa/3.0/de/) (OpenCCU-Base names it for
    icons of the HB devices in its WebUI; it is listed here because the origin of each picture is
    not recorded file by file);
  - `hb-lc-bl2-rd.png`, `hb-lc-bl2-rd_thumb.png` by Stefan Macher (SteMaker) and `hb-cdl-6.png`,
    `hb-cdl-6_thumb.png` by trilu2000, under the terms of the device descriptions above.

Homematic is a registered trademark of eQ-3 AG. This addon is not affiliated with eQ-3 or the
OpenCCU project.
