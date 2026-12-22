# ORDER #023 — DK1AJ boot branding

## Source and design

ORDER #024 explicitly records the operator's acceptance of v0.1.13. The original opaque image referenced below has been retained byte-for-byte at `components/ui/assets/dk1aj_2_inverted-v0.1.13.png`. The original v0.1.13 source and build snapshot and signed package remain available. The active source path now contains the new transparent round PNG.

The operator supplied the complete opaque 1024 × 1024 RGB PNG, preserved unchanged at `components/ui/assets/dk1aj_2_inverted.png`. SHA-256 `07D86AB25CD3E4D528BAB66697503039B0F296CB50B2A6924DC454BB29CDCC4F`. The conversion script `tools/mklogo.py` uses Pillow's aspect-preserving Lanczos reduction and the existing little-endian LVGL RGB565 pixel encoding. Since the original image is opaque, the RGB565A8 alpha plane is unnecessary. The generated `components/ui/dk1aj_logo.c` contains 93,312 bytes of static color data, compared with the former 43,200 bytes of RGB565A8 data. The original source asset is retained for regeneration. The former RF.Guru image source and copyright notice remain available in the v0.1.12 Git history and `NOTICE`.

The entire 216 × 216 image is centered at (180,180). Its settled bounds are x/y 72 through 287. The original animation uses scale 200 to 256, with a measured maximum overshoot of 258. The complete square therefore remains within the 332 px sweep. The original fade and sweep delays and durations, 2,900 ms splash, 320 ms handover, LVGL lock ownership and screen replacement cleanup are preserved. The colors are neutral charcoal and silver to complement the grayscale image. The visible labels read DK1AJ and Rotor-Knob. The retained screensaver names, captive portal title and diagnostic product names also use Rotor-Knob. Technical firmware project name, mDNS hostname and Basic authentication realm are retained for compatibility. The original physical rotor controls, web dashboard, passwordless configuration, board, power and controller logic are unchanged.

## Native verification

| Native 360 × 360 capture | Result |
| --- | --- |
| [Normal](previews/v0.1.13/boot-normal.png) | Full image and both labels visible |
| [Inverted](previews/v0.1.13/boot-inverted.png) | Upright logical render in inverted orientation |
| [Inverted panel orientation](previews/v0.1.13/boot-inverted-panel.png) | 180-degree representation of the logical capture on the unturned panel |
| [Normal transition](previews/v0.1.13/boot-transition-normal.png) | Existing rotor screen after splash deletion |
| [Inverted transition](previews/v0.1.13/boot-transition-inverted.png) | Existing rotor screen in the other orientation |

The native LVGL 9.3 test links the actual splash and calls it through `ui_init`. It passed 16 checks each in normal, inverted and update-interrupted runs (48/48). `logo-pixels.log` confirms exact matches for all 46,656 settled logo pixels in each orientation against the RGB565-quantized original. The maximum animation extent, orientation setting, labels, active-screen replacement and deletion, and repeated cleanup are checked. The old splash and new splash were separately compiled in the same PC harness. Both measured 61,152 bytes immediately after start, 60,640 bytes while fully visible, 55,512 bytes after handover and a peak of 68,208 bytes. Repeated splash free pool space remained 982,152 bytes before and after the second run. Image size affects static flash data. The test shows no host LVGL pool increase. PC pointers and allocation details differ from ESP32-S3, so actual device heap usage and boot time remain unmeasured.

Evidence: `build_order023/splash-native.log`, `baseline-splash.log`, `logo-pixels.log` and the PPM sources in `boot-previews`. No actual device operation is involved. CPU utilization remains NOT MEASURED as previously accepted.

## Firmware and release

The original accepted v0.1.12 package and verified ORDER #022 build remain the baseline. The new build uses the same ESP-IDF 5.5.5, ESP32-S3, LVGL 9.3.0, variant, SDK configuration, partition layout and RSA-3072 signing reference. A fresh build was started, then interrupted after 378 compilation steps to use the verified previous build and recompile the affected sources. The original and partial build directories are archived locally under `build_order023_baseline` and `build_order023_partial_clean`. Full build and regression evidence is recorded in `build_order023`.

The signed application has SHA-256 `10A1A67E1B2E15B7F1A22B0F54213C593DE75C2C0F403210E97583462363FB19`. All native image integrity checks and RSA-3072 verification passed. At 1,839,104 bytes it is 65,536 bytes larger than v0.1.12, with 1,306,624 bytes remaining in the 3 MiB app partition. The linked image contains the 93,312-byte DK1AJ logo exactly once. The old RF.Guru logo symbol is absent. The generated SDK configuration, partition table and initial OTA data match the previous build exactly. The dashboard gzip and configuration HTML stay at 9,570 and 11,354 bytes. The captive portal is 5,969 bytes after the title and heading branding changes. All 167 original package, recovery, archived build, configuration and Flasher files retain their recorded hashes.

| Regression | Result |
| --- | --- |
| Native operating UI | 8,593/8,593 |
| Native clock screensavers | 11,665/11,665 |
| Shared host components | 10/10 |
| UDP and production NVS/UDP | 6/6 and 100 loss/recovery cycles without extra commands |
| Native CONFIG stress | 200 cycles, 12,800 detents, unchanged free pool, allocations and fragmentation |
| HTTP and web configuration JavaScript | PASS, passwordless ordinary routes and protected sensitive operations retained |
| Fresh loopback browser | PASS, 800 × 480, two sessions and reconnect without replay |
| Linked signed web resources | PASS |
| Current Flasher | 36/36 unit tests, v0.1.13 manifest and non-erase plan, source GUI and portable EXE simulator PASS |

The first portable EXE attempt under restricted default temporary storage could not load Tcl. Both the workspace-temp retry and the normal Windows temp simulator test passed with the unchanged EXE. The optional native preview converter reported an unavailable path. PPM captures and Pillow conversion provided the verified native PNGs.

`dist/Rotor-Knob-v0.1.13/` contains the signed app, the original three layout binaries, manifest, SHA-256 checksum list, installation README and preserved license notices. The Flasher validated the directory and ZIP fixture and simulated independent flash, backup, readback, restore, restart, all selected transfer rates and failure propagation. No actual device access occurred. Operator visual approval, physical installation and Git publication require separate approval.
