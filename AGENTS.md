# Project working rules

## Rotor-Knob skills

- For Rotor-Knob firmware, read `.agents/skills/dk1aj-rotor-knob/SKILL.md` and `.agents/skills/esp32-embedded/SKILL.md` before source changes or verification.
- Use the project skill for protocol, hardware constraints, approved ACTUAL semantics, and simulator procedures. Use `esp32-embedded` for the pinned ESP-IDF environment, LVGL host checks, and embedded diagnostics/testing practices.
- If a skill conflicts with the approved SPEC.md or current order, follow the approved project requirements and update the skill when authorized.
- For dashboard and CONFIG design or review, use [.agents/skills/rotor-knob-ui-design/SKILL.md](.agents/skills/rotor-knob-ui-design/SKILL.md). Run the [project-local Playwright audit](docs/rotor/order037-tooling.md#reproduce-the-browser-audit) on the installed Edge channel and loopback simulator. Use native ImageGen for raster assets when the approved task calls for them.

## Copyright and publication

Retain original authorship, license texts and modification notices. Verify component versions against lock files and binary inventories where applicable. Review the exact Git tree for private station data, maps, installation packages, credentials, signing keys, backups and station screenshots before publishing. ORDER #041 authorized the audited publication on the former `rotorknob` branch. [License audit](docs/rotor/order041-license-audit.md)

## Repository branch

ORDER #047 established `main` as the sole local and GitHub branch and the GitHub default. Preserve all existing release tags and the private verified pre-cleanup bundle. Rotor-Knob v0.1.36 is the hardware-accepted primary baseline. [Branch recovery](RUNBOOK.md#order-047--branch-backup-and-recovery)

## Scope

These rules apply to the entire repository `D:\DOKU\GURU\Rotor-Knob`. More specific AGENTS.md files may add compatible rules.

## ORDER #042 — Hardware acceptance and Favorites

The operator accepted v0.1.30 and authorized its scope-limited publication with ORDER #041. The operator subsequently accepted v0.1.31 as the hardware baseline for the physical display redesign. Preserve its private recovery copy.

## ORDER #043 — Physical Liquid Glass

The v0.1.31 acceptance authorizes the v0.1.32 physical display release work, offline checks and private signed non-erase package. Preserve the web dashboard, motion controls, protocols, Companion, Yaesu and DK1AJ boot screen. Installation, commit and push require separate approval.

## ORDER #040.3 — ACTUAL needle at startup

The operator authorized the startup investigation, Knob changes, regression tests and one private v0.1.30 package at `dist/Rotor-Knob-v0.1.30/`. Preserve calibration, motion protections, the installed Yaesu ORDER #040.2 application, Companion and verified DK1AJ map. Installation, commit and push require operator approval.

## ORDER #040.2 — Independent feedback and private v0.1.29 candidates (historical)

The operator confirmed the installation of v0.1.29 and the paired controller from `dist-controller/Yaesu-G1000DXC-Remote-ORDER040.2/`. The superseded Knob package is kept in the release archive.

## ORDER #040.1 — External azimuth bugfix and private v0.1.28 candidate (historical)

The operator reported failed v0.1.27 hardware acceptance. ORDER #040.1 authorized scoped read-only live UDP and state diagnosis, Knob fixes, offline regression tests and the signed private v0.1.28 non-erase candidate. Keep that candidate in `release-archive/`.

## ORDER #040 — External azimuth notification and private v0.1.27 release (historical)

The operator authorized the scoped Knob and Yaesu controller informational target changes, offline tests and the local firmware packages. ORDER #040 established the v0.1.27 Knob package with the verified private station map. Keep the separately verified Yaesu controller application package in `dist-controller/` and the prior Knob packages in the ignored release archive. Preserve companion firmware, command and position behavior, and mechanical protections. Flashing, commit and push require separate operator approval.

## ORDER #039.2 and #039.3 — Single private v0.1.26 release (historical)

These orders established `dist/Rotor-Knob-v0.1.26/` as the single local package before ORDER #040. Release builds and packaging require the private DK1AJ SVG verified against the confirmed local QTH input. The public example is a standalone SVG asset. Only approved source, the generator and public map data are eligible for publication. Store superseded packages in the ignored `release-archive/` directory and keep firmware, station data and location-specific captures local.

## Operator authority and agent working rules

The operator alone decides what the Rotor-Knob project changes, tests and accepts. These rules bind Codex and every current or future agent, including lead agents, subagents, developers, testing and verification agents, and reviewers. No agent may override them.

- Carry out only the work the operator has explicitly approved. Do not make independent project decisions, extend the scope, or add features or requirements without approval.
- Preserve accepted functionality. Any modification to accepted functionality requires explicit operator authorization.
- Treat recommendations as proposals. They become authorized work only when the operator explicitly approves them. Never assume approval. If any requirement or authorization is unclear, stop and ask the operator before proceeding.
- Run only operator-approved tests within the approved scope. Obtain the operator's approval before requesting or assigning additional hardware tests. Do not prescribe unnecessary long-term tests.
- Previously authorized build, compilation and verification procedures remain valid within their approved scope. Use the 80/20 principle to keep approved work focused while meeting every approved requirement. Follow the established CodeGraph, RTK, hardware and development procedures.
- Communicate this entire section to every participating agent. Include it in every future delegated task, including downstream delegation. Each agent must follow the same operator approval boundaries.

## STEP-BY-STEP

Inspect the existing state, describe files, commands, risks and verification, execute the authorized scope, verify the result and maintain STATUS.md and DECISIONS.md. When an order grants end-to-end approval, proceed through its authorized phases without additional intermediate approval. Otherwise obtain explicit approval before mutations and hardware operations. Record exactly one next step upon completion.

### ORDER #034 — Operator authority and agent working rules (DONE)

The operator establishes the rules above for all agents. Rotor-Knob v0.1.20 remains the accepted firmware baseline. The operator cancels the proposed 24-hour endurance test. This order authorizes documentation only. It grants no approval for tests, firmware changes, a version increase or a new installation package.

### ORDER #037 — Tooling and skill installation (DONE)

The operator authorizes inventory, installation of missing tooling, a project-local UI design skill where appropriate and functional verification. The [tooling record](docs/rotor/order037-tooling.md) records the verified configuration. The task scope covers tooling and simulated review of existing pages.

### ORDER #035 — Dual-processor Windows Flasher

The operator authorizes the scoped Flasher source changes, the portable Windows executable build with the existing pinned dependencies, offline verification against AC-01 through AC-13, and documentation. Preserve the previous executable and both accepted firmware packages. The primary uses the existing non-erase plan. The companion uses the qualified ORDER #031 factory application path and readback. Physical device access, flashing, firmware changes, additional tests and Git writes require separate authorization.

The SD-free extension authorizes removing the primary firmware's SD runtime dependencies, preserving active configuration in NVS, building the next signed non-erase candidate, and verification within the order. The existing card must never be formatted or overwritten. Preserve the accepted firmware and companion backups. Use the existing companion installation evidence. No repeat flash or destructive restore is authorized. Git writes remain pending operator acceptance.

### ORDER #033 — Independent rotor startup (accepted)

The operator accepts v0.1.20 after successful installation and hardware verification, including startup without a transceiver. Final acceptance authorizes documentation closure, one commit of the related accepted source and documentation, and a normal push to `rotorknob`. Preserve the signed local non-erase package, prior releases and third-party credits. Further firmware changes, hardware access and flashing require separate authorization.

### ORDER #032 — Liquid Glass web refinement

The operator authorizes the v0.1.19 web styling, production-browser captures and regressions, and the signed local non-erase primary package using v0.1.18 as the accepted baseline. Preserve web geometry, typography, supported languages, themes, inputs and controller behavior. Preserve the physical display, DK1AJ boot screen, companion v0.1.0, hardware protections and prior packages. Finish at operator installation and visual acceptance. Flashing, Git commit and push require separate authorization.

### ORDER #031 — Final acceptance and publication

The operator accepts primary v0.1.18 and companion v0.1.0, including the 30-minute test. The operator confirmed deliberate GO and PARK commands and no unintended movement. The 60-minute test is cancelled. Close ORDER #030 and ORDER #031. Publish one reviewed source and documentation commit to `rotorknob` and create the annotated `v0.1.18` and `companion-v0.1.0` tags. Preserve `main`, previous tags and third-party credits. Firmware changes, builds, hardware operations, further tests and force-push are outside this order.

### ORDER #030 — Companion UART diagnostics (closed)

ORDER #030 implemented the primary v0.1.18 diagnostics and prepared the signed non-erase package. UART1 uses the existing pins and CRC-16 framing with HELLO, PING and PONG. Serial and HTTP diagnostics are read-only, and the primary retains sole rotor authority. ORDER #029 supplied the recovery qualification, and ORDER #031 supplied live hardware acceptance.

### ORDER #029 — Companion access and recovery qualification

The operator authorizes verification of the accepted v0.1.17 baseline, passive USB inventory, archive review and device-specific recovery documentation. Companion-only ROM identification and full read-only backup are authorized after independent target identification and operator confirmation of any physical steps and safe stationary conditions. Keep the primary ESP32-S3 operating normally. Stop at ambiguous identity, possible effect on the primary, restricted reads or unexpected behavior. Keep the verified ORDER #022 archive read-only. Write private companion data only to the authorized external backup directory after qualifying access. Restore the original normal boot state after authorized diagnostics. Compilation, firmware writes, security changes and Git writes are outside this order.

### ORDER #028 — Publish accepted v0.1.17 and investigate the companion

The operator accepts v0.1.17 and authorizes release verification, current production UI captures and documentation, one release commit, an annotated v0.1.17 tag and normal push to `rotorknob`. Maintain the default branch, main and existing tags. The investigation authorizes read-only diagnostics and archive inspection. Stop at unverified hardware identity or unavailable read-only backup access. Preserve both processors, all firmware and backups, signatures and eFuses, GPIO and controller behavior. Firmware changes, flashing and implementation of a dual-processor design require separate authorization.

### ORDER #027 — Liquid Glass web interface and v0.1.17 package

The operator visually approved the Phase A previews and requested the flash package. The approved scope is production web styling, required theme inheritance in CONFIG, offline regressions and a signed local v0.1.17 non-erase package. Use v0.1.16 for passwordless operation and protect the existing HTTP, UDP, NVS, display and controller behavior. Preserve previous releases, the signing key and approved previews. Physical installation, hardware access and Git writes require separate authorization.

### ORDER #026 — v0.1.16 local web operation and branding

The operator authorizes scoped HTTP, browser and visible branding changes from v0.1.15, offline regressions, the pinned signed ESP32-S3 build, local non-erase installation package and affected documentation. Normal rotor operation and ordinary configuration require no web credentials on a trusted LAN. Keep explicit administrator authentication for sensitive operations without browser challenges. Preserve Wi-Fi authentication, request validation, controller authorization, STOP priority, the DK1AJ boot and physical display, previous packages, backups and credits. Stop at operator installation and hardware acceptance. Hardware access, flashing and Git writes require separate authorization.

### ORDER #025.1 — v0.1.15 installed release and GitHub synchronization

The operator confirmed installation of v0.1.15 and authorized current README previews, documentation, complete source review, commit, annotated `v0.1.15` tag and push only on `rotorknob`. Preserve `main`, every existing tag, accepted images, firmware code, original artwork, signing key and device backups. The screenshots use verified offline native LVGL, production HTML and the actual Windows Flasher GUI with simulated inputs. No further firmware changes, hardware flashing or force-push are authorized. Verify the remote branch, tag and rendered README.

### ORDER #025 — full-size DK1AJ boot logo

The operator selects v0.1.14 as baseline and authorizes enlarging the visible circular logo to the inner edge of the animated ring, trimming transparent margins from the generated image, preserving the original PNG and previous builds, native previews and tests, signed v0.1.15 local installation package and affected documentation. The operator separately approved removing both existing splash text labels. Preserve original logo proportions and alpha, ring geometry, logo and ring animation timing, screen transition, normal operating UI and all other firmware functionality. Flashing, commit and push require separate approval.

### ORDER #024 — transparent circular DK1AJ boot logo

The operator accepts v0.1.13 and authorizes replacing the active DK1AJ PNG with the supplied transparent circular image, preserving the previous source and accepted build, verifying native previews, running affected regressions, building and signing v0.1.14, preparing its local installation package and updating documentation. Preserve the existing splash logic and all other firmware functionality. Stop after the deliverables for operator visual acceptance. No firmware upload, Git commit or push is authorized before acceptance.

### ORDER #023 — DK1AJ branding

The operator authorizes scoped v0.1.13 boot branding, original DK1AJ PNG source preservation, generated LVGL logo, visible product-name updates, native splash and relevant offline regressions, pinned ESP-IDF 5.5.5 signed build, local non-erase package and documentation. Preserve the accepted v0.1.12 package, boot animation and timing, LVGL lock and cleanup, physical rotor operating screen, web behavior, rotor control, drivers, settings, hardware protections and applicable copyright notices. Physical installation, Git commit and push require separate approval.

### ORDER #022 — verified Rotor-Knob-only cleanup

The operator authorizes a complete dated local backup outside the project, verified Git bundle, removal of confirmed unused upstream components and artifacts, Rotor-Knob-only build and documentation consolidation, workspace Git configuration, ESP-IDF 5.5.5 clean compilation, relevant offline regressions and the named Git commit/push on `rotorknob`. Verify the backup before any removal. Preserve the accepted v0.1.12 functionality and signed packages, original signing key, device recovery backups, remote `main`, all existing tags and controller. Preserve linked/shared code and validate code/data equivalence with the accepted image. Do not merge upstream, force-push, flash or command the rotor. Keep private backup data outside Git.

### Pre-ORDER #021 review and approved GitHub synchronization

On 2026-12-22 the operator confirmed installed v0.1.12 and successful hardware acceptance, separately approved read-only HTTP GET diagnostics, and expressly approved Option 2. CPU utilization is **NOT MEASURED**. The operator accepted this measurement limitation; additional CPU instrumentation, credential access and firmware changes for the acceptance are excluded. After all ORDER #018, #019 and #020 acceptance gates passed, the operator approved publishing the reviewed accepted source, tests, documentation, release metadata and curated previews as a new `rotorknob` GitHub branch with an annotated `v0.1.12` tag and setting that branch as the default. Preserve remote `main` and private keys, backups and local build artifacts. No additional flash, hardware writes, force push or upstream merge is approved.

### ORDER #020 — Windows Flasher simplification

ORDER #020 authorizes the scoped Windows Flasher source changes, simulator and offline tests, portable EXE rebuild using the existing pinned dependencies and documentation updates. Firmware installation requires explicit confirmation, live device/MAC/ESP32-S3/flash capacity/security checks, validated manifest and SHA-256, partition layout validation, non-erase writes and native esptool integrity/error handling. A new backup and independent final readback are manual options for firmware installation. Existing full-backup restoration retains its verified pre-restore safety backup and readback. Transfer rates are 115200, 230400, 460800 (default) and 921600. Firmware changes, real hardware operations, flash, commit and push require separate approval.

### ORDER #019 — RotorControl web interface, approved integration and offline verification

ORDER #019 Phase A produced an isolated HTML/CSS/SVG visual prototype with simulated data only. The operator explicitly granted visual approval on 2026-12-22 (“freigabe”). Phase B integration of the approved design and the subsequent ORDER #019 offline Phase C regression tests, ESP-IDF 5.5.5 signed build and local non-erase release preparation are authorized. Preserve ORDER #018 authentication boundaries, the 360 × 360 physical display, hardware, controller, earlier releases and approved protocol. Hardware diagnostics, installation, flash, real movement, commit and push require separate authorization.

### ORDER #018 — previous passwordless web configuration authorization

ORDER #018 authorizes investigation and scoped Rotor-Knob v0.1.11 HTTP/UI configuration changes, offline and fresh-browser regression checks, ESP-IDF 5.5.5 signed build, local non-erase package preparation and configuration documentation. Ordinary configuration and nonsecret read/export access are passwordless. Retain the existing login and request validation for sensitive operations, credentials, controller/transport configuration and all web rotor commands. Preserve Wi-Fi authentication, stored settings and previous releases. Hardware access, flashing, commit and push require separate approval.

### ORDER #016 — previous needle-foreground authorization

ORDER #016 authorizes the scoped v0.1.10 firmware change that displays both ACTUAL and TARGET needles above the existing command buttons, with unchanged needle geometry, colors, movement, non-clickable input behavior, button hit areas, callbacks and remaining layout. Native and offline regression tests, ESP-IDF 5.5.5 signed build, preview and local non-erase release package preparation are authorized. The operator-accepted v0.1.9 baseline and all previous packages remain preserved. Hardware access, flash, commit and push require separate approval.

### ORDER #015 — baseline preservation authorization (closed)

ORDER #015 authorized repository inventory, exclusion of local/private artifacts, preparation of the versioned source and documentation, and verification through an isolated rebuild of the accepted v0.1.9 source. The operator separately approved staging the reviewed 130 paths, the named local commit and the annotated local `v0.1.9` tag. Preserve existing source functionality, accepted release images, device backups, signing key and both ESP-IDF versions. Firmware changes, flashing, deletion of backups and pushing are outside this approval. Any subsequent Git write requires separate authorization.

### ORDER #014 — accepted project baseline (closed)

The operator confirms successful hardware acceptance of Rotor-Knob v0.1.9. The accepted release is `dist/Rotor-Knob-v0.1.9/`. All completed earlier orders are closed. Antenna Bearing, including the proposed DX locator interface and bearing/distance calculation, is CANCELLED / NOT PLANNED. ORDER #014 authorizes documentation consolidation and read-only review of existing evidence. Firmware changes, builds, hardware operations, flash, Git writes and further maintenance require a separate approved order. Preserve existing source, signed images, recovery backups, external signing key, controller, non-erase procedure and hardware drivers.

### ORDER #011.4 — historical authorization (closed)

ORDER #011.4 authorizes the scoped v0.1.7 compact dashboard layout, browser viewport and interaction tests, existing offline regressions, ESP-IDF 5.5.5 compilation, persistent-key signing and installation-package preparation. Operator confirms v0.1.6 firmware and web interface are operational. Preserve authentication, CSRF, existing HTTP routes, rotor state, NVS favorites, DEMO/LIVE, UDP behavior, 360x360 physical LVGL interface, drivers, GPIOs, controller and non-erase partition plan. No automatic flashing, real rotor movement, hardware/controller/companion changes, SD writes/format, partition/eFuse changes, full erase, unrelated features or Git writes/releases. Physical installation remains separately authorized.
### Historical authorization — SD-card repair (2026-12-06)

The COM assignments and exception in the historical record below applied to that earlier repair only. Dynamic identification governs current Rotor-Knob work.

Für den am 2026-12-06 ausdrücklich erteilten Auftrag zur Beseitigung des
`SD CARD FAULT` gilt abweichend vom phasenweisen Freigabevorbehalt eine
durchgehende Freigabe bis zum nachgewiesenen Abschluss. Sie umfasst die dafür
erforderlichen Entwicklungswerkzeuge, Quell- und Dokumentationsänderungen,
Builds und Offline-Prüfungen, COM12-/USB-Zugriffe, ein flüchtig geladenes
RAM-Reparaturprogramm, Zugriffe auf die eingebaute SD-Karte, Sicherung oder
Umbenennung von `VFO-CFG`, Neustarts, die vorhandene Web-API,
KV-Neuinitialisierung, notwendige Wiederholungen und die abschließende
Funktions- und Persistenzprüfung. Innerhalb dieses eng begrenzten Auftrags sind
keine erneuten Zwischenfreigaben erforderlich. Das verklebte Gehäuse bleibt
geschlossen, COM13 und der Companion-ESP32 bleiben unberührt, die offizielle
RF.Guru-Flash-Firmware bleibt erhalten und eine vollständige SD-Formatierung
wird nur verwendet, wenn der nicht formatierende Reparaturweg nachweislich
nicht funktioniert.

## Evidence

Label findings `CONFIRMED`, `INFERRED`, `UNKNOWN` or `CONFLICT` and support them with a path, symbol, line or tool output. Build success alone does not establish hardware compatibility. A missing search result does not rule out server-side rules.

## RTK

Use RTK for appropriate non-destructive commands, especially `rtk git`, `rtk read`, `rtk rg`, `rtk find` and `rtk diff`. Check original output when filtered output is incomplete or unusable. Retain errors, hashes and safety-relevant information. Installation and global configuration changes require approval.

## CodeGraph

If `.codegraph` exists, use CodeGraph before text search or extensive file reads for code and dependency questions. Prefer `codegraph_explore`, alternatively `codegraph explore`. Index initialization, installation and upgrades require approval. Verify findings in original source.

## Changes

Before changes, state purpose, files, approach, risks and verification. Additional approval is required only when the current order does not cover the change. Preserve preexisting files and independent user changes. Review diffs, run authorized tests and update documentation.

## Git

Git writes, including add, commit, push, pull, merge, rebase, branch switch, tags, reset, discard and pull requests, require approval. Read-only status, diff, log, show and remote -v are allowed. No destructive Git commands.

## Build and installation

ESP-IDF builds, installations, dependency updates and tool configuration changes require authorization in the current order. Before building, document IDF version, environment, target, variant, configuration, expected artifacts and writes.

## Hardware and flash

COM numbers are dynamic. Select the primary ESP32-S3 using USB VID/PID (native USB Serial/JTAG `303A:1001`), interface description, chip type and MAC `44:BD:8D:6E:43:E0`. Verify the live chip, MAC, flash size, security state and partition layout before an authorized installation. The secondary ESP32 companion was reported on COM11 (informational) and requires its own hardware authorization regardless of assignment. Its qualified CH340 route uses VID/PID `1A86:7523`. A CH340 or other UART bridge is not the primary interface.

Read-only diagnostics approved in the current order may use the identified primary device and verified endpoint. Flash, restore, OTA installation, reset or other hardware writes require separate authorization. Before writing confirm target identity, addresses, hashes, flash command and recovery path. Follow ORDER #020 for optional manual firmware-installation backup and the existing verified pre-restore safety backup. Preserve existing backups. Do not send real rotor movement commands under ORDER #011.

## MAC addresses and protections

- ESP32-S3: `44:BD:8D:6E:43:E0`
- ESP32-U4WDH: `48:3F:DA:D2:AA:30`

Require verifiable evidence of any MAC restriction. Do not change, clone or emulate MAC addresses. Preserve whitelists, license checks, signatures, secure boot, certificate pinning and OTA checks. Investigate local identification, server authorization and hardware compatibility using regular registration and configuration.

## Project documentation

- `PLAN.md`: phases, goals, tasks, prerequisites, risks and acceptance criteria.
- `STATUS.md`: use only `PLANNED`, `IN_PROGRESS`, `DONE`, `BLOCKED`, `FAILED` for status; mark DONE with evidence and maintain exactly one next step.
- `DECISIONS.md`: number, context, alternatives, rationale, risks and approval status.

## Current safety boundary

The active order governs approved scope. No implicit approval is granted for CodeGraph initialization, tool/dependency upgrades, global configuration changes, firmware installation, other hardware writes or Git writes. The historical SD-card exception applied only to the repair order described above.
