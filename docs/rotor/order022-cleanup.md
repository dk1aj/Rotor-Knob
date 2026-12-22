# ORDER #022 — Rotor-Knob-only project cleanup

## Approved baseline and backup

The operator-approved starting commit was `8443765b7de12ffc9ceea8c4e5d96284fefbe736` on `rotorknob`. The accepted signed v0.1.12 application remains SHA-256 `5693D8D74E3E36FEE6F4A35301A4686C63F8362D6EC96C172EBB3A78B74B7B68`. The annotated v0.1.12 tag is retained. The protected remote `main` was `c9337ea51a8f6313bc167c52fb056c573422aca3`.

**CONFIRMED — backup verified before cleanup:** `D:\DOKU\GURU\Rotor-Knob-Backup-ORDER022-20261222-145017\` contains the complete project including hidden Git data, local modifications, firmware packages, build outputs, device backups and original project documents. All **37,836 files**, 2,301,380,015 bytes, independently matched SHA-256. `Rotor-Knob-all.bundle` records complete history and all 81 local branch/tag references (plus tracked remote/HEAD references). Bundle SHA-256 `2e78a1b6097cdee40ddcf0104ed0f908891d4d6d89946161c6cd394b1eb1dfc5`. `verification.json`, `copy.log` and `RESTORE.txt` remain in the private backup. The original external signing key remains in its protected location. A supplementary verified GitHub mirror and `Rotor-Knob-GitHub-all.bundle` in the same private backup contain all 14 remote branches and 78 tags before publication. Bundle SHA-256 `506E7EB9EF43EE49A2F5C11ABC43CE16A836C6ABDCF033D8D831BAF54B5BF8A4`. Both bundle verifications succeeded. The remote mirror includes the original upstream main history.

To restore, copy the backup's `project` folder, including its hidden `.git`, into a new empty directory and compare its files against `verification.json`. Alternatively clone the verified bundle into a fresh directory and restore untracked and local project files from the complete copy. The remote bundle or `github-mirror.git` can be cloned into a separate directory to recover the original remote branches and tags. Keep the backup private. Verify the selected firmware hashes, signing reference, target and configuration before using the restored working tree.

## Dependency investigation

The accepted build's `project_description.json`, `compile_commands.json`, Ninja dependency records and linked map were examined together with CodeGraph and RTK. The variant selected `clock_client` as its shared no-radio interface and `rotor_client` as the actual controller connection. All unrelated application clients in the CMake exclusion list were absent from the accepted compilation. Six additional protocol components were compiled but had no allocated application sections. No retained compiled translation unit included their headers. Their remaining direct CMake requirements were removed.

The archive/map comparison confirmed that retained common components such as `audio`, `bt_link`, `ptt_fsm`, `vfo_tune` and `clock_client` still contribute application code or data. They support shared UI, protected diagnostic and settings interfaces. Removing or replacing those implementations would risk altering the approved image. Thin headers such as `beam.h` and `vu_band.h` remain because the shared compiler-visible source requires their definitions. The physical UI implementation, runtime HTTP handlers, controller client, configuration model, persistence, signing mechanism and Flasher production code were not rewritten.

The only build variant is now `rotorknob`. Its SDK configuration, partition CSV, lock file, project name, compile definitions and version are retained. The new build uses the same nine managed components and ESP-IDF 5.5.5. The removed build components are exactly `kiwi_proto`, `owrx_proto`, `sdr_rx`, `websdr_link`, `ws_bt` and `wsdr_proto`. No new components were added.

## Removed content

| Group | Removed or archived |
| --- | --- |
| Excluded applications | ADS-B, AIS, EpiBeam, FlexRadio, Icom, K4, KiwiSDR, OpenWebRX, SIP phone, setup client, SvxLink, TailChaser, TCI, TC tag, UberSDR, weather, Wi-Fi test, WebSDR, MicroLink |
| Unlinked SDR/Bluetooth transport components | Six components identified above |
| Unlinked core and UI objects | Thirteen unrelated core implementations, legacy VU renderer and three radio-specific icon fonts; their required shared headers are retained |
| Legacy frontend and OTA | Legacy index/radio HTML, clock web configuration, inherited active OTA implementation and separate companion firmware sources |
| Configuration and tooling | Non-Rotor SDK configurations and lock files, old upstream install/release tools, unrelated simulators and test targets |
| Documentation and assets | Upstream radio/receiver/application manuals and graphics, legacy migration archive, generated PPM previews, old build directories; Rotor-Knob documentation, curated screenshots and release metadata remain |
| Recovery | Existing `dist` packages, `windows-install` recovery packages and device backups, external signing key and appropriate recovery tools retained |

Before deletion, **26,151 files** under 666 selected roots were checked again against the verified backup (814 were tracked files), totaling about 1.333 GiB. The exact path inventory is `build_order022/removal-plan.json`; every removed byte is recoverable from the private backup. Historic logs and build evidence from the former `build_rotorknob` and `build_preserve` directories are retained in that backup. The local canceled stability-monitor tool is archived there as well.

## Tests and verification

The shared-component PC test runner retains the original test coverage for tuning, PTT state, NVS/SD settings merge, battery, shared diagnostic list handling, audio level and Bluetooth shared routines. The Rotor-Knob LVGL harness and clock screensaver tests, UDP/NVS, HTTP/browser, linked web resources and Flasher tests remain. Legacy frontend test data are explicit test-only sentinels. The new `tools/rotorhost/compare_release.py` compares the actual signed application payload segments after independent image/signature validation and masks only the build date/time and ELF hash fields in the application descriptor.

The earlier initial fresh CMake configuration exposed an IDF requirements-pass restriction on generated resources; the original real-pass guard was restored. The retained diagnostic-list test's preprocessor macro required individual assertions. The final CMake input and shared-host results are recorded in `build_order022`. The final build and regressions passed. The retained build and test evidence is in `build_order022/`.

| Check | Result | Evidence |
| --- | --- | --- |
| Clean ESP-IDF 5.5.5 / LVGL 9.3.0 application build | PASS | `clean-build-final.log` |
| Native 360 × 360 Rotor-Knob UI | 8,593 checks, zero failures | `native.log` |
| Native clock screensaver | 11,665 checks, zero failures | `clockfaces.log` |
| Shared host regression | 10/10 | `host-test-final.log` (Windows UCRT64, sanitizers disabled) |
| UDP simulator and production NVS/UDP host checks | 6/6 and 100 loss/recovery cycles, no additional commands | `udp.log`, `firmware-offline.log` |
| HTTP/access/JavaScript | PASS, 20 administrative method guards; credentials omitted and protected operations retained | `web-api.log`, `web-config.log` |
| Fresh 800 × 480 browser and responsive layouts | PASS, two independent sessions, reload/reconnect without replay | `browser.log` (loopback only) |
| Embedded production web assets | PASS, exact dashboard gzip, settings and portal bytes | `web-image.log` |
| Flasher | 36/36, source GUI and portable EXE simulator PASS | `flasher-unit.log`, `flasher-source-smoke.txt`, `flasher-exe-smoke.txt` |
| Original release and recovery files | 159/159 SHA-256 identical | `preservation-and-layout.log` |

### Application equivalence

The new ordinary clean build is 1,773,568 bytes, app version v0.1.12, SHA-256 `C2BB7DE4E3DFD8A2F74AD767B321CFD566ACA934A9ABEFA792CF20ED74FFE775`. Native esptool image checksum and validation hash are valid. RSA-3072 verification with the original signing reference passed. The partition table, initial OTA data, original SDK and lock files and regenerated SDK are byte-identical. The bootloader comparison shows 40 differing bytes, limited to its description timestamp and trailing validation data; its retained object inputs otherwise match.

The direct application comparison initially found an IROM size difference of 28 bytes, offset by 28 bytes of padding. `changed-objects.json` proves 1,877 of 1,880 retained object files are entirely byte-identical; the other three are the application and bootloader descriptions with build timestamp changes and identical relocation records. Thirty-one objects were removed and no objects were added. Generated memory and section linker scripts and linker flags match. The allocated ELF function/object symbol set is unchanged. Three function sizes differ in the ordinary link due to Xtensa linker placement and relaxation, with other addresses relocated (`elf-difference-fast.json`).

To isolate that cause, the audit reused the accepted build's `LINK_LIBRARIES` sequence from the private backup's `project/build_rotorknob/build.ninja`, omitted its nine references to the six removed zero-allocated archives, and linked the freshly compiled retained objects using the unchanged linker flags and scripts. The audit response file is `reference-link-order.rsp`. The audit ELF and map are `reference-order-relink.elf` and `reference-order-relink.map`. The pinned esptool generated `reference-order-relink-unsigned.bin` using the accepted ESP32-S3 image settings including `--secure-pad-v2`. `compare_release.py` confirmed exact agreement of all seven segment addresses, lengths and payload bytes after masking only the app descriptor timestamp and ELF hash. See `reference-link-order-audit.log`. This establishes that the ordinary build's changed library ordering accounts for the observed application binary layout difference, and confirms the retained executable input and application data against the accepted baseline. The audit image is unsigned and serves solely as comparison evidence. The ordinary candidate is signed; the original accepted installation package is unchanged and remains the installation reference.

### Workspace and repository

VS Code's built-in Git integration and repository auto-detection are enabled in `.vscode/settings.json` and `Rotor-Knob.code-workspace`. The running application opened the correct repository and displayed Source Control, the `rotorknob` branch, all working changes and a settings diff. The ESP-IDF settings were preserved. Private local evidence is `vscode-scm-final-diff.png`.

The original Git tree contained 1,115 files and 15,972,238 bytes of tracked blob content. Cleanup commit `8934d119bac9c04a552f8a4e0fca9c86e418c3b3` contains 304 files and 6,076,965 bytes (62% reduction), removing 814 tracked files, modifying 29 and adding the report, physical UI preview and payload comparator. The active complete project measured 14,467 files / 1,191,489,432 bytes after rebuilding and testing, compared with 37,836 files / 2,301,380,015 bytes in the original full backup. Measurements include local build, dependency, recovery and Git storage. Git history is retained.

The staged removal set exactly matched the backed-up removal inventory. Review found no private key, credential, device backup or local build artifact added to the commit. The requested cleanup commit was published to [GitHub](https://github.com/dk1aj/Rotor-Knob/commit/8934d119bac9c04a552f8a4e0fca9c86e418c3b3). Local and remote branch SHA matched, remote HEAD and GitHub metadata confirmed default `rotorknob`, and all 169 other published ref entries (including peeled tags) matched the pre-cleanup list. Remote `main` remained at `c9337ea51a8f6313bc167c52fb056c573422aca3`; annotated `v0.1.12` remains at tag object `0b9fc325ab4c36b7d87ff47f5419127e8ce63e40`, accepted commit `625a4752f89a1ded23f8724ec56314f6d158a6cf`. GitHub returned identical Git blob hashes for README, third-party inventory, the new physical screenshot, release manifest and cleanup report. The verification record is a documentation-only follow-up on the same branch.

No flashing or real rotor command is part of ORDER #022. The CPU metric remains **NOT MEASURED** as approved for the accepted firmware.
