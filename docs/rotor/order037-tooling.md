# ORDER #037 — Tooling and skill installation

## Inventory and configuration

| Capability | Result | Version and location |
|---|---|---|
| Frontend design and UI/UX | New project-local skill covering both reviews. The installed skill inventory and OpenAI curated list contained no standalone match for the existing embedded dashboard and CONFIG workflow. | [rotor-knob-ui-design](../../.agents/skills/rotor-knob-ui-design/SKILL.md), 1.0.0 |
| Playwright | Newly installed from the official npm registry with its required core package. Both versions and tarball integrity values are locked. | 1.66.1 under `tools/rotorhost/browser-tools/node_modules/`. Built-in dependency `playwright-core` 1.66.1. |
| Chromium runtime | Reused the installed Microsoft Edge Chromium browser through Playwright's `msedge` channel. The browser check confirmed the runtime version. | 159.0.4402.78, `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`. |
| ImageGen | Built-in ImageGen tool and existing system skill are available. The availability check confirmed the tool is exposed in this session. Built-in mode requires no separately installed external plugin or API key. | `image_gen__imagegen`, `%USERPROFILE%/.codex/skills/.system/imagegen/SKILL.md`. The built-in interface exposes no version number. |
| CodeGraph | Existing CLI and MCP integration passed repository checks. The workspace index reported up to date. | CLI 1.6.2 at `D:\Tools\codegraph\current\bin\codegraph.cmd`, index at `.codegraph/`. |
| RTK | Existing command works directly. Its optional automatic hook is absent. | 1.0.1 at `D:\Tools\rtk\rtk.exe`. |

The browser audit reused Node.js 24.18.0, npm 12.0.1 and Python 3.10.11 with `websocket-client` 1.9.0. The Python process serves the existing simulator; Playwright drives Edge. The installation did not require a separate Playwright-managed browser download. See the [official curated skills catalog](https://github.com/openai/skills/tree/main/skills/.curated), the [Playwright npm package](https://www.npmjs.com/package/playwright/v/1.66.1) and the [supported Edge channel](https://playwright.dev/docs/browsers#google-chrome--microsoft-edge).

## Functional verification

| Check | Confirmed result |
|---|---|
| Skill validation | The official skill validator accepted the new skill. The CSS and layout workflows below exercised its project references and observable design checks. |
| Frontend design | Dashboard and CONFIG rendered with the correct dark and light theme variables and the active `blur(24px) saturate(1.6)` effect. The field gradients resolved in both themes. The sampled base text/background palette ratios were 18.02:1 in dark and 11.48:1 in light. These are solid base-color pairs, separate from contrast on composited glass. |
| UI/UX design | Both 800 × 480 dashboards fit without scrolling. GO, STOP and PARK were unobscured, approximately 104 × 42 CSS pixels, with keyboard focus moving from GO to STOP. Command text was 17 px and the selected azimuth values were 23 px. At 390 px the dashboard had vertical scroll and no horizontal overflow. Both CONFIG themes fit the viewport width with 15 px text in the sampled legends and save control. English and German dashboard screenshots were checked for legibility. |
| Playwright and Chromium | Five views rendered successfully on the installed Edge channel: dashboard Dark and Light at 800 × 480, mobile Dark at 390 × 844, and CONFIG Dark and Light at 800 px. Screenshots and measurements are stored under `build_order037/browser/`. |
| ImageGen | Native tool discovery and the system skill check succeeded. This order called for an availability check. Generated assets were unnecessary for the existing CSS review. |
| CodeGraph | MCP traced `root_get()` and `config_page()` to the firmware-embedded Dashboard and CONFIG resources in `components/webcfg/webcfg.c`. Direct CLI index status also succeeded. |
| RTK | `rtk --version`, `rtk git rev-parse --show-toplevel` and `rtk git status --short --branch` ran successfully. |

The browser audit used loopback simulated data from the project fixture. Its request guard permitted only GET requests to that test origin. The current source was rendered for the tooling check. The captured firmware label is simulated metadata and does not establish hardware installation or acceptance.

## Reproduce the browser audit

From the repository root, restore missing JavaScript dependencies through the lockfile. The existing Edge installation is selected automatically through its supported channel.

```powershell
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = '1'
npm ci --prefix tools/rotorhost/browser-tools --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org --cache "$PWD/build_order037/npm-cache"
$env:ROTOR_BROWSER_PYTHON = 'D:/Python/Python310/python.exe'
npm run --prefix tools/rotorhost/browser-tools audit
```

Set `ROTOR_BROWSER_PYTHON` to an existing Python with `websocket-client` for the shared simulator. The installed dependencies stay in the ignored local `node_modules/`. The audit writes JSON and PNG evidence to the ignored `build_order037/browser/` directory.
