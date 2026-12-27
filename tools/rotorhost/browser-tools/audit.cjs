const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { mkdir, writeFile } = require('node:fs/promises');
const path = require('node:path');
const { createInterface } = require('node:readline');
const { chromium } = require('playwright');

const output = path.resolve(__dirname, '../../../build_order037/browser');
const fixtureSource = [
  'from http.server import ThreadingHTTPServer',
  'from web_dashboard_browser import Handler',
  'with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:',
  '    print(f"http://127.0.0.1:{server.server_port}", flush=True)',
  '    server.serve_forever()',
].join('\n');

function fixtureOrigin(child) {
  const lines = createInterface({ input: child.stdout });
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('Loopback fixture did not start')), 10000);
    lines.once('line', (origin) => {
      clearTimeout(timer);
      if (/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(origin)) resolve(origin);
      else reject(new Error('Unexpected fixture origin'));
    });
    child.once('error', (error) => { clearTimeout(timer); reject(error); });
    child.once('exit', (code) => {
      clearTimeout(timer);
      reject(new Error(`Fixture exited with status ${code}`));
    });
  });
}

function colorContrast(a, b) {
  const luminance = (hex) => {
    assert.match(hex, /^#[\da-f]{6}$/i);
    const rgb = hex.slice(1).match(/../g).map((part) => parseInt(part, 16) / 255);
    const linear = rgb.map((v) => v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
  };
  const values = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return Number(((values[0] + 0.05) / (values[1] + 0.05)).toFixed(2));
}

async function capture(browser, origin, { name, url, theme, language, width, height }) {
  const context = await browser.newContext({ viewport: { width, height }, serviceWorkers: 'block' });
  try {
    const denied = [];
    await context.route('**/*', (route) => {
      const request = route.request();
      if (new URL(request.url()).origin === origin && request.method() === 'GET') return route.continue();
      denied.push(request.method());
      return route.abort();
    });
    await context.addInitScript(({ theme, language }) => {
      localStorage.setItem('rotor-theme', theme);
      localStorage.setItem('rotor-lang', language);
    }, { theme, language });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    assert.equal((await page.goto(origin + url)).status(), 200);
    const dashboard = url === '/';
    await page.locator(dashboard ? '#favorites .favorite' : '#config #save').first().waitFor();
    if (dashboard) await page.waitForFunction(() => !document.getElementById('go').disabled);
    await page.evaluate(() => document.fonts.ready);
    const metrics = await page.evaluate((dashboard) => {
      const root = getComputedStyle(document.documentElement);
      const surface = document.querySelector(dashboard ? '.instrument' : 'fieldset');
      const style = getComputedStyle(surface);
      const gradient = root.getPropertyValue('--field').trim();
      const labels = [...document.querySelectorAll(dashboard ? '#actual, #target, #go, #stop, #park' : 'legend, #save')];
      return {
        theme: document.documentElement.dataset.theme,
        width: document.documentElement.scrollWidth,
        height: document.documentElement.scrollHeight,
        text: root.getPropertyValue('--text').trim(),
        body: root.getPropertyValue('--body').trim(),
        gradient,
        backdrop: style.backdropFilter,
        favorites: document.querySelectorAll('#favorites .favorite').length,
        elements: labels.filter((node) => node.getClientRects().length).map((node) => {
          const box = node.getBoundingClientRect();
          const onScreen = box.top >= 0 && box.bottom <= innerHeight;
          const hit = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
          return {
            id: node.id, label: node.textContent.trim(), size: parseFloat(getComputedStyle(node).fontSize),
            width: box.width, height: box.height, onScreen, unobscured: node.contains(hit),
          };
        }),
      };
    }, dashboard);
    assert.equal(metrics.theme, theme);
    assert.ok(metrics.width <= width, `${name}: horizontal overflow`);
    assert.match(metrics.gradient, /linear-gradient\(/);
    assert.ok(metrics.elements.every(({ label, size }) => label.length > 0 && size > 0));
    if (dashboard) {
      assert.equal(metrics.favorites, 10);
      const commands = metrics.elements.filter(({ id }) => ['go', 'stop', 'park'].includes(id));
      assert.equal(commands.length, 3);
      if (width === 800) {
        assert.ok(metrics.height <= height, `${name}: dashboard scrolls`);
        assert.ok(commands.every(({ onScreen, unobscured }) => onScreen && unobscured));
      }
      await page.locator('#go').focus();
      await page.keyboard.press('Tab');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'stop');
      await page.locator('#stop').blur();
    }
    if ([metrics.text, metrics.body].every((value) => /^#[\da-f]{6}$/i.test(value))) {
      metrics.basePaletteContrast = colorContrast(metrics.text, metrics.body);
    }
    await page.screenshot({ path: path.join(output, `${name}.png`), fullPage: true, animations: 'disabled' });
    assert.deepEqual(errors, [], `${name}: uncaught page errors`);
    assert.deepEqual(denied, [], `${name}: unexpected non-GET or nonlocal request`);
    return { name, viewport: { width, height }, ...metrics };
  } finally {
    await context.close();
  }
}

async function main() {
  await mkdir(output, { recursive: true });
  const fixture = spawn(process.env.ROTOR_BROWSER_PYTHON || 'python', ['-u', '-c', fixtureSource], {
    cwd: path.resolve(__dirname, '..'),
    env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' },
    stdio: ['ignore', 'pipe', 'inherit'],
    windowsHide: true,
  });
  let browser;
  try {
    const origin = await fixtureOrigin(fixture);
    browser = await chromium.launch({ channel: 'msedge' });
    const views = [
      { name: 'dashboard-dark', url: '/', theme: 'dark', language: 'en', width: 800, height: 480 },
      { name: 'dashboard-light', url: '/', theme: 'light', language: 'de', width: 800, height: 480 },
      { name: 'dashboard-mobile', url: '/', theme: 'dark', language: 'de', width: 390, height: 844 },
      { name: 'config-dark', url: '/config', theme: 'dark', language: 'en', width: 800, height: 480 },
      { name: 'config-light', url: '/config', theme: 'light', language: 'en', width: 800, height: 480 },
    ];
    const results = [];
    for (const view of views) results.push(await capture(browser, origin, view));
    const report = { playwright: require('playwright/package.json').version, chromium: browser.version(), results };
    await writeFile(path.join(output, 'audit.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(`PASS ${results.length} loopback views on Edge Chromium ${report.chromium} with Playwright ${report.playwright}`);
  } finally {
    try { if (browser) await browser.close(); } finally { fixture.kill(); }
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
