# ORDER #025 — Full-size DK1AJ boot logo (v0.1.15)

## Design and source preservation

The operator selected v0.1.14 as the baseline and explicitly approved removing both prior splash text labels. The original `components/ui/assets/dk1aj_2_inverted.png` remains byte-identical (SHA-256 `A99580A5AA18FD07243E259FF0C462BE9503118D1841EBC436E538C4E8BC6FD3`). The original 1254 × 1254 RGBA canvas contains transparent margins beyond its circular motif. `tools/mklogo.py` determines the real visible bounds using LVGL's `LV_OPA_MIN` transparency threshold and proportionally resizes the complete image to 400 × 400 using Lanczos. It then trims only outside the visible contour to a centered 322 × 322 crop. The source image and previous artwork/build are preserved. The generated alpha plane and all visible color pixels match the resampled source. No visible pixels are cropped.

The settled logo center is (180,180). Its bounds at alpha >=128 are 312 × 316 pixels and its maximum solid-edge radius is 158.08 px. The original 332 px sweep has a 4 px stroke and inner radius 162 px. The settled minimum solid-edge gap is 3.92 px. The circle's source proportions are retained. The faint visible alpha boundary at maximum measured zoom scale 258 has radius 161.60 px. The ring is drawn above the logo to keep every ring pixel visible. The 200-to-256 zoom animation, opacity, sweep, 2,900 ms splash and 320 ms transition retain their original durations and code. Only the two label objects/fades and ring z-order change in the startup code. The normal rotor operating screen and update screen are unchanged.

| Native 360 × 360 preview | Result |
| --- | --- |
| [Normal](previews/v0.1.15/boot-normal.png) | Ring-filling circular logo without extra text |
| [Inverted](previews/v0.1.15/boot-inverted.png) | Upright logical render in inverted display orientation |
| [Normal transition](previews/v0.1.15/boot-transition-normal.png) | Existing normal rotor screen showing v0.1.15 |
| [Inverted transition](previews/v0.1.15/boot-transition-inverted.png) | Existing rotor screen in inverted orientation |

The actual native splash passed 66 checks in the normal, inverted and update-interrupted runs. All 4,104 pixels in the 162–166 px ring region match the real native backdrop at rest and peak zoom in both orientations. Exact RGB565A8 artwork and alpha bytes, 24,839 fully transparent pixels and 674 fully opaque pixels in each native render match their expected data. The 78,171 partially transparent pixels blend within RGB565 rounding tolerance. The generated image has 311,052 static bytes, 168,948 fewer than retaining the resized transparent canvas. It is 171,084 static bytes larger than the previous smaller artwork. The native LVGL peak is 67,496 bytes, 712 below the v0.1.14 peak of 68,208. The pool use after transition is 55,512 bytes and repeated free pool space stays exactly 982,152 bytes. These are host measurements. Device heap and CPU remain NOT MEASURED.

## Signed build and verification

Before edits, the entire v0.1.14 working source and build was copied to `build_order025_v014_baseline`. Verification of the 321 archived source, 2,677 archived build and 181 previous release/recovery file hashes passed again after compilation. The original signed v0.1.14 package and asset are unchanged. The source-only firmware scope is the logo and startup splash plus the version. Exactly three compiled objects differ (logo, splash and app descriptor), and 1,878 remaining objects are byte-identical to the v0.1.14 baseline. No object was added or removed. SDK, partition table, initial OTA data, exact web resources, rotor and network/driver source match the baseline.

ESP-IDF 5.5.5, LVGL 9.3.0, ESP32-S3, `VFO_RADIO=rotorknob`, accepted configuration. The 2,035,712-byte v0.1.15 application has SHA-256 `1D8DC9C6278B4A0B55C399D13CA763BE7BEF942E7111DD839E8F580C0E1D3359`. The ESP image checksum, validation hash and RSA-3072 signature passed. The application partition has 1,110,016 bytes free. The signed image contains the exact generated pixel data once.

| Affected regression | Result |
| --- | --- |
| Native splash | 66/66 |
| Native alpha, ring clearance and transparency | PASS at rest and maximum zoom in both orientations |
| UDP simulator and production NVS/UDP | 6/6 and 100 loss/recovery cycles, no additional commands |
| Production HTTP and configuration JavaScript | PASS |
| Fresh 800 × 480 loopback browser | PASS |
| Linked signed web resources | PASS |
| Flasher | 36/36 unit tests, v0.1.15 manifest and source/portable EXE offline GUI simulation PASS |

The full accepted v0.1.13 operating UI and clockface tests remain earlier evidence. Their production objects are unchanged. The v0.1.15 order reruns the real splash path, transition and affected regressions. Logs and inventories are in `build_order025/`. The initial NVS/UDP host-link invocation omitted `rotor.c`; rerunning with the complete existing sources passed.

The verified package `dist/Rotor-Knob-v0.1.15/` includes the signed app, the original v0.1.14 layout binaries, manifest, SHA-256 list and preserved license notices. The Flasher validated the actual package and non-erase plan. No firmware upload, commit or push occurred during ORDER #025. The operator subsequently confirmed installation of v0.1.15 and authorized release publication under ORDER #025.1. See the [acceptance record](releases/v0.1.15/acceptance.md).
