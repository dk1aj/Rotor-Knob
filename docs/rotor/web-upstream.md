# Upstream RotorControl web UI review

CONFIRMED — repository stefan-wr/esp-rotor-control, main revision
[5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44](https://github.com/stefan-wr/esp-rotor-control/commit/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44),
dated 2025-05-29, upstream UI version 0.10.2. The pinned source and
[LICENSE](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/LICENSE)
were retrieved using GitHub repository content and commit APIs. Apache License 2.0 applies.
The upstream root has LICENSE, and no separate NOTICE file was listed.

| Reviewed upstream file | Adaptation / applicability |
| --- | --- |
| [Compass.vue](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/Compass.vue) | Adapted bounding rectangle to clockwise atan2 polar-coordinate algorithm. The original path geometry is replaced by Rotor-Knob instrument-scale graphics and white/amber arrowheads. Point selection changes TARGET only. |
| [CompassInfoBox.vue](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/CompassInfoBox.vue) | Numeric position and target readout pattern. Missing feedback uses dashes. Remaining angle is geographic. |
| [Favorites.vue](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/components/Favorites.vue) | Adapted ten-slot named favorite concept, name and angle bounds, selection and editing. Firmware owns validation and NVS. Selecting never sends motion. |
| [rotor.js](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/stores/rotor.js) | Adapted cardinal normalization/index algorithm. Selected mechanical target and fresh geographic ACTUAL use the existing typed Rotor-Knob state. |
| [umbrella.js](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/stores/umbrella.js) | Reviewed connection timeout/reconnect and state distribution. Implemented same-origin authenticated GET polling with separate explicit POST and no motion replay. |
| [MainView.vue](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/src/views/MainView.vue) | Responsive instrument and favorites layout adapted to Rotor-Knob's visual language. |
| [vite.config.js](https://github.com/stefan-wr/esp-rotor-control/blob/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44/vue-app/vite.config.js) | Adapted single-file gzip delivery. IDF CMake invokes Python standard-library gzip and embeds bytes in the signed app. |

Modified/adapted source is marked Apache-2.0 in components/webcfg/www/dashboard.html.
The project-level Apache-2.0 LICENSE and NOTICE accompany the distributed app package,
and THIRD_PARTY_LICENSES identifies the adaptation. The existing project authorship
notices are retained. The upstream firmware, WebSocket server, mechanical telemetry,
calibration, speed control and motor I/O were outside this integration.

ORDER #019 Phase A reviewed the same pinned upstream source and original screenshot. The isolated `docs/rotor/order019-phase-a/` prototype adapts the petrol palette, header/card styling, compass scale, wedge needles and favorites markers to 800 × 480 and existing Rotor-Knob semantics. It has a separate LICENSE, NOTICE and German report with source links. The operator explicitly approved that preview on 2026-12-22. Phase B integrated the approved CSS/SVG into `components/webcfg/www/dashboard.html` while retaining the existing v0.1.11 HTTP polling and authenticated action paths. The original source attribution and Apache-2.0 license remain applicable in the v0.1.12 release; original Vue, FontAwesome, speed, lock, WebSocket and motor-control implementation are excluded.
