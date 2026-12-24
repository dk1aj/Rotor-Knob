# Rotor-Knob v0.1.17 operator acceptance

The operator confirmed acceptance of v0.1.17 in ORDER #028. This accepts the integrated passwordless local web operation from ORDER #026 and Liquid Glass from ORDER #027. The earlier v0.1.16 candidate remains a historical build and signing reference.

- The running device reported v0.1.17. Anonymous GETs for the dashboard, CONFIG and status returned HTTP 200 without a challenge. The installed dashboard and CONFIG matched the signed production resources byte-for-byte, including Liquid Glass and the updated branding. Production handler and browser tests verified commands, favorites, protected administration, STOP priority and replay checks offline.
- The v0.1.17 native LVGL harness produced the three 360 × 360 README captures and passed 44 checks for boot handover, operating screen and touch access to CONFIG. Production web captures use both themes with simulated feedback. The Windows Flasher shows the v0.1.17 package with a simulated target.
- The 2,035,712-byte application SHA-256 is `E332D77E75F7453B2106407804C7C5C9CBB4948C7364D96A851FC0E10F84DD0B`. RSA-3072 and all package hashes passed. The non-erase plan verifies the table at `0x8000` and writes only the bootloader, initial OTA data and application. Existing NVS and Wi-Fi persistence paths passed their regressions. Independent before-and-after device NVS contents were not measured.
- Regression evidence includes production HTTP, Node CONFIG, fresh Edge and dual sessions, six UDP simulator cases, comparative object verification and 36 Flasher unit tests plus both GUI simulations. Live measurements and their boundaries are in the [dual-processor report](../../order028-dual-processor.md).

The original [installation manifest](manifest.json) and [SHA-256 checksums](SHA256SUMS.txt) preserve the build-time package evidence. This record supplies later operator acceptance independently of their original offline status.
