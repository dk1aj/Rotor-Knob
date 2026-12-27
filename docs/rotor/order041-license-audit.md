# ORDER #041 — Copyright, licensing and credits

The public branch was reviewed alongside the local v0.1.30 source, dependency lock, linked image map, font generator comments, Flasher archive inventory, controller source and historical license files. The tables in [THIRD_PARTY_LICENSES](../../THIRD_PARTY_LICENSES) distinguish source, build dependencies, bundled components and interoperating applications. The public branch can lag the private installation candidate.

## Development and provenance

| Area | Origin and development |
| --- | --- |
| Primary firmware and physical dial | DK1AJ developed the rotor-specific operating state, round ACTUAL and TARGET instrument, controls and configuration on the Guru-RF VFO-Knob firmware, using its hardware, LVGL, settings and network foundation. |
| Yaesu G-1000 DXC and UDP | DK1AJ implemented Knob client and controller integration using the existing PstRotator-style command convention and measured geographic feedback. The separate Yaesu project owns motor control and calibration. RotorControl's motor firmware is outside this integration. |
| WSJT-X, external AZ and GO | The separate controller reads WSJT-X UDP Status and derives an informational target. DK1AJ added the Knob target channel, validation, deduplication, separate ACTUAL and TARGET handling, and GO notification. WSJT-X is an external application. Its radio modes and algorithms are credited to the WSJT Development Group. |
| Dual processor and Companion | The board and upstream project supply the dual-processor context. DK1AJ developed Rotor-Knob's dedicated Companion diagnostic application, HELLO/PING/PONG UART integration and per-processor verification and recovery. CRC-16/CCITT-FALSE is an established algorithm. |
| Branding and splash | The operator supplied the DK1AJ artwork and developed its integration into the boot presentation. The historical RF.Guru mark is credited under its recorded permission. No blanket license is asserted for either mark or the original artwork. |
| Premium Liquid Glass and resolutions | DK1AJ implemented the local dashboard, CONFIG, glass presentation, themes and selectable layouts. The adapted RotorControl angle calculation, cardinal indexing, compass, favorites and visual design retain their attribution. |
| Natural Earth map | DK1AJ implemented the SVG generator, azimuthal equidistant projection, beam overlay and Short Path/Long Path display using standard spherical geometry and Natural Earth data. The opposite long-path heading is a display convention. Tom (NS6T) supplied the historical map reference and PNG source. |
| Installation and tests | DK1AJ developed the Windows Flasher GUI and its workflow around esptool, the signed non-erase and same-device recovery procedures, and the rotor, native-display, UDP, web and simulated Flasher regression coverage. |

## Evidence and open items

- **CONFIRMED.** The inherited panel table and its correspondence-based license record are in `components/panel/sh8601_init_cmds.c`. Repository searches did not identify retained Guition code or an attributable Guition sequence. Guition is therefore an unconfirmed provenance lead.
- **CONFIRMED.** The locked LVGL build includes font objects generated with Montserrat and Font Awesome glyphs. The archived Flasher PYZ lists esptool, serial and IntelHex. The installed Python environment contains additional packages, which does not establish that they were bundled.
- **UNKNOWN.** Obtain the original Waveshare correspondence if independent documentary evidence is needed. The historic NS6T PNG and operator-supplied art lack a verified general redistribution grant. The exact IANA dataset release and the font revisions underlying the generated LVGL subsets were not established beyond the versioned LVGL package. The separate Yaesu source baseline lacks a root license file in the examined revision.
- **CONFIRMED.** The current project links were reachable. The Natural Earth website rejected the automated HTTP request. Its [upstream repository terms](https://github.com/nvkelso/natural-earth-vector/blob/master/LICENSE.md) provide the public-domain statement. The recorded RF.Guru logo URL was unavailable during the audit and remains a historical reference.
- **OPEN FOR BINARY DISTRIBUTION.** The private Flasher EXE embeds GPL-2.0-or-later esptool. Confirm the applicable terms for the bundled build, source availability and required notices before distributing that executable. A PyInstaller exception does not extend to esptool. Firmware and executable packages remain private.

The repository's Apache-2.0 text is retained. The audit publishes documentation and original license notices. Preserve historical notices and review any future publication for private station data, credentials, signing keys, device backups, maps, installation packages and station screenshots.
