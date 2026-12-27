---
name: rotor-knob-ui-design
description: Analyze or improve the Rotor-Knob dashboard and CONFIG using the approved Liquid Glass requirements, existing embedded HTML and CSS, and loopback browser evidence. Use for Rotor-Knob frontend design, UI and UX review, layout, readability, accessibility, and visual regressions.
metadata:
  version: "1.0.0"
---

# Rotor-Knob UI design

Start with the approved scope in [AGENTS.md](../../../AGENTS.md). Use the [Liquid Glass record](../../../docs/rotor/order032-liquid-glass-v2.md) and accepted primary baseline in [SPEC.md](../../../SPEC.md). Review the production [dashboard](../../../components/webcfg/www/dashboard.html) and [CONFIG](../../../components/webcfg/www/rotor.html). Use CodeGraph for the C handlers and RTK for repository reads.

- Preserve the 800 × 480 dashboard geometry, navigation, typography, compass hit area, ACTUAL/TARGET semantics and ten favorites unless the operator authorizes a specific change. Check mobile overflow and both English and German labels. Keep dark and light CONFIG synchronized with the dashboard.
- For CSS analysis, inspect the theme variables, translucent panel layers, local SVG fills and `backdrop-filter` fallback. Compare computed styles and settled screenshots for both themes. The firmware serves self-contained pages.
- For UI/UX analysis, assess hierarchy and legibility around the compass, current feedback and explicitly labeled GO, STOP and PARK controls. Check focus, labels, clipping and actual hit areas at the 800 × 480 viewport and at a narrow viewport. Inspect contrast against the rendered glass or fallback. A sampled check does not establish full accessibility conformance.
- Run `npm run --prefix tools/rotorhost/browser-tools audit` with the locked Playwright dependencies and the installed Edge channel. The [tooling record](../../../docs/rotor/order037-tooling.md) documents setup. Use the existing loopback simulator and simulated telemetry for screenshots. Keep live requests, credentials and real rotor commands outside browser design verification.
- For an explicitly requested visual asset, use built-in ImageGen when raster output is suitable. The approved compass, typography and native DK1AJ branding are existing project assets. Protect the physical 360 × 360 screen and boot behavior when the approved work concerns only web pages.
