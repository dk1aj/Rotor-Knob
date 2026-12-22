# Rotor-Knob v0.1.15 operator acceptance

## Operator confirmation on 2026-12-22

In ORDER #025.1 the operator confirmed installation of Rotor-Knob v0.1.15 and authorized commit and push to GitHub plus annotated tag `v0.1.15`. This records the actual installation confirmation and acceptance for publication. The operator did not provide a separate detailed visual or hardware-functional test checklist beyond the installation confirmation. No additional live device tests or firmware upload were conducted in this order.

The verified signed application remains SHA-256 `1D8DC9C6278B4A0B55C399D13CA763BE7BEF942E7111DD839E8F580C0E1D3359`, 2,035,712 bytes. The original [manifest](manifest.json) and [checksums](SHA256SUMS.txt) preserve the release's offline build-time evidence. The manifest's build-time pending acceptance and hardware testing fields are historical. The subsequent installation confirmation is this separate record. Current device CPU utilization and actual heap usage are **NOT MEASURED**.

## Current README views

| View | Capture and evidence |
| --- | --- |
| DK1AJ boot | [Native 360 × 360 LVGL](../../previews/v0.1.15/boot-normal.png), ORDER #025 native splash regression 66/66 |
| Operating screen | [Native 360 × 360 LVGL](../../previews/v0.1.15/rotor-operating.png), current v0.1.15 rendering with simulated ACTUAL 072° and TARGET 128° |
| CONFIG menu | [Native 360 × 360 LVGL](../../previews/v0.1.15/rotor-config-home.png), actual CONFIG touch navigation in the same host run, 44/44 checks across operating and CONFIG |
| Web dashboard | [Native 800 × 480 browser](../../previews/v0.1.15/web-800x480-en-dark.png), production HTML with simulated telemetry from the verified ORDER #025 browser regression |
| Windows Flasher | [940 × 750 actual Windows GUI](../../previews/v0.1.15/flasher-windows.png), verified v0.1.15 package with offline simulated target and no hardware access |

The capture logs are `build_order0251/native-capture.log` and `flasher-capture.log`. The screenshot harness linked the current production UI and real splash using the existing LVGL 9.3 host build. The Windows capture used the actual Tkinter Flasher GUI and existing simulator. The portable EXE had already passed the v0.1.15 package simulator test. The captures are identified as native renders or simulation in README.

## Publication scope

The verified 56-path source, documentation and curated preview commit `70450e821cc4dc51a48c9139ae8089d65c9275ac` was published atomically with annotated tag `v0.1.15` (tag object `1cc381d899e5e8b42d8632a2b439c4a5c86fba14`) on the existing `rotorknob` branch. The tag resolves to the release commit. Remote `main` remains `c9337ea51a8f6313bc167c52fb056c573422aca3`. All 169 other existing remote reference entries, including the previous tags and peeled tag entries, match the pre-push inventory. GitHub reports `rotorknob` as the default branch. The current signed package, original artwork, recovery files and signing key remain preserved.

## Verified GitHub README

GitHub returned identical Git blob hashes for README, the five embedded images, third-party inventory, NOTICE, manifest and this acceptance record at the release tag. The GitHub Markdown HTML response and the public branch HTML contained all five image elements. Each published PNG returned HTTP 200 and matched the local file bytes and expected native dimensions. The fresh unauthenticated Edge browser loaded the actual GitHub branch page and confirmed all five images were complete and rendered with nonzero display dimensions. The three round previews retain their 360 × 360 intrinsic dimensions, the web dashboard is 800 × 480 and the Flasher is 940 × 750. The initial restricted browser invocation encountered a GPU-process failure, resolved using a fresh normally sandboxed Edge profile. No existing browser profile or device was accessed.

Verification evidence: `build_order0251/github-refs-release.txt`, `github-readme-rendered.html`, `github-readme-images.json` and `github-browser-images.json`. The documentation-only follow-up on `rotorknob` records this result while retaining the annotated release tag at the original reviewed source commit. The firmware and signed package were not changed during publication.
