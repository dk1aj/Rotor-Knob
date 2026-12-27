# ORDER #045 — Clockwise red progress arc

ORDER #045 used hardware-accepted v0.1.34 as its baseline. v0.1.35 changes the red arc on the physical dial to the clockwise geographic angle from ACTUAL to TARGET. It starts at the ACTUAL needle and wraps through north to the TARGET needle. A shared geographic bearing hides the arc, including mechanical targets one turn away.

The renderer uses fresh measured feedback before GO, during movement and after STOP. If the controller moves counterclockwise, the clockwise visual arc can grow as ACTUAL changes. The dial shows angles in whole degrees and retains tenths of a degree internally. Stale or unavailable feedback hides the arc. PARK uses the existing amber segments. At geographic north, the PARK text field is blank and the segments are off. This geographic reading cannot distinguish mechanical 0° from 360°.

The arc retains six pixels of width, full opacity and `#FF3030`. The renderer checks bearing equality in tenths of a degree and rounds a nonzero span to LVGL’s whole-degree resolution. Mechanical routing, command handling, the web dashboard, the controller and the Companion retain their v0.1.34 behavior.

| ACTUAL | TARGET | Clockwise arc |
|---:|---:|---:|
| 30° | 120° | 90° |
| 120° | 30° | 270° |
| 350° | 10° | 20° |
| 10° | 350° | 340° |
| 90° | 90° or 450° | hidden |

The LVGL tests check endpoints, clockwise orientation, rendered RGB565 pixels inside and outside the arc, identical bearings, tenths-of-a-degree wrap, GO and STOP during simulated measured motion, PARK and stale feedback in both rotations.

The corrected candidate passed 137 focused native LVGL checks, including the four clockwise spans, equal bearings, sub-degree feedback, the whole-degree IST and PARK readouts, and the blank PARK field at geographic north in both rotations.

## Signed package

The corrected ESP-IDF 5.5.5 ESP32-S3 build produced a 2,297,856-byte RSA-3072-signed application. SHA-256 `83A9078035E7AA6A5ECFEAA472EB680B61AE0F2972416C440F12DDB943758AD2`. Its signed dashboard, CONFIG and private Natural Earth map match the v0.1.34 package byte for byte.

The accepted v0.1.34 recovery package retains its verified [ORDER #044.3 reference path](../../RUNBOOK.md#order-0443--accepted-v0134-baseline-and-recovery).

The sole active private package is `dist/Rotor-Knob-v0.1.35/`. Its manifest and checksums preserve the existing non-erase writes at `0x0`, `0xF000` and `0x20000`. The previous v0.1.35 candidate is archived under `release-archive/order045-superseded-v0.1.35/`.

## Hardware acceptance

In ORDER #045.1 the operator confirmed installation, verification and hardware acceptance of the corrected v0.1.35. It is the accepted primary firmware baseline, and ORDER #045 is **DONE**. The private recovery archive contains all eleven active package files. The archive matched their SHA-256 checksums and passed RSA-3072 signature and non-erase package validation. [Recovery procedure](../../RUNBOOK.md#order-0451--accepted-v0135-baseline-and-recovery)
