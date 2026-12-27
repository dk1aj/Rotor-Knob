// Use only the loopback fixture and, when provided, resources extracted from the signed app.
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { mkdir, writeFile } = require('node:fs/promises');
const { createInterface } = require('node:readline');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../../..');
const output = path.resolve(process.env.ROTOR_WEB_PREVIEWS || path.join(root, 'build_map_v025/screenshots'));
const fixture = [
  'import os, sys',
  'from pathlib import Path',
  'from http.server import ThreadingHTTPServer',
  'import web_dashboard_browser as f',
  'if os.environ.get("ROTOR_TEST_DASHBOARD"): f.DASHBOARD=Path(os.environ["ROTOR_TEST_DASHBOARD"])',
  'if os.environ.get("ROTOR_TEST_BEAM_MAP"): f.BEAM_MAP=Path(os.environ["ROTOR_TEST_BEAM_MAP"])',
  'with ThreadingHTTPServer(("127.0.0.1",0),f.Handler) as s:',
  '    print(f"http://127.0.0.1:{s.server_port}",flush=True)',
  '    s.serve_forever()',
].join('\n');

async function box(page, id) {
  const { x, y, width, height } = await page.locator(id).boundingBox();
  return [x, y, width, height];
}

async function checkFrame(page, width, height) {
  assert.deepEqual(await box(page, 'body'), [0, 0, width, height]);
  assert.deepEqual(await page.evaluate(() => [document.documentElement.scrollWidth,
    document.documentElement.scrollHeight]), [width, height]);
  const [x, y, w, h] = await box(page, '#stop');
  assert(x >= 0 && y >= 0 && x+w <= width && y+h <= height);
}

async function checkFavoriteGrid(page) {
  const slots = page.locator('#favorites .favorite');
  assert.equal(await slots.count(),10);
  assert.deepEqual(await slots.locator('.slot').allTextContents(),
    Array.from({length:10},(_,i)=>String(i+1).padStart(2,'0')));
  const cards = await slots.evaluateAll(rows => rows.map(row => {
    const [select, edit] = row.children;
    const b = row.getBoundingClientRect();
    const hit = el => {
      const {x,y,width,height} = el.getBoundingClientRect();
      return el.contains(document.elementFromPoint(x+width/2,y+height/2));
    };
    const icon = edit.firstElementChild.getBoundingClientRect();
    const name = select.querySelector('.name');
    const range = document.createRange();
    range.selectNodeContents(name);
    const lines = [...range.getClientRects()];
    const label = name.getBoundingClientRect();
    const panel = row.closest('.favorites-panel').getBoundingClientRect();
    return {x:b.x,y:b.y,w:b.width,h:b.height, ix:icon.x-b.x,iy:icon.y-b.y,
      iconW:icon.width,iconH:icon.height,hit:hit(select)&&hit(edit),
      fits:b.bottom<=panel.bottom&&lines.every(line=>line.left>=label.left-1&&line.right<=label.right+1&&line.bottom<=b.bottom+1)};
  }));
  const near = (a,b) => assert(Math.abs(a-b)<0.04, `${a} vs ${b}`);
  const [first, second, third] = cards;
  near(second.x-first.x-first.w,third.y-first.y-first.h);
  cards.forEach((card,i)=>{
    for (const k of ['w','h','ix','iy','iconW','iconH']) near(card[k],first[k]);
    near(card.x,cards[i%2].x);
    near(card.y,first.y+Math.floor(i/2)*(third.y-first.y));
    assert(card.hit && card.fits, `favorite ${i+1} is clipped or covered`);
  });
}

async function capture(browser, origin) {
  const page = await browser.newPage({ viewport: { width: 800, height: 480 } });
  const errors = [], sent = [], external = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => {
    if (!request.url().startsWith(origin + '/')) external.push(request.url());
    if (request.method() === 'POST') sent.push(request.postDataJSON().action);
  });
  const delivered = page.waitForResponse(response => response.url() === origin + '/beam-map.svg');
  await page.goto(origin);
  const response = await delivered;
  assert.equal(response.status(), 200);
  assert.equal(response.headers()['content-type'], 'image/svg+xml');
  assert.equal(response.headers()['content-encoding'], 'gzip');
  assert.equal(response.headers()['x-content-type-options'], 'nosniff');
  const mapSource = await response.text();
  assert(/viewBox="-152 -152 304 304"/.test(mapSource), 'Beam map viewBox mismatch');
  const profile = process.env.ROTOR_EXPECT_MAP_PROFILE;
  if (profile) assert(mapSource.includes(`data-map="${profile}"`));
  await page.waitForSelector('#compass[data-view=map]');
  if (profile === 'local') assert.equal(await page.textContent('#mapNote'), 'Natural Earth');
  assert.equal(await page.inputValue('#resolution'), 'compact');
  assert.equal(await page.locator('#beamRings circle').count(), 4);
  assert(await page.locator('#beamCoastlines path').count() >= 120);
  assert(await page.locator('#beamCountries path').count() >= 170);
  assert(await page.locator('#beamPrefixes text').count() >= 50);
  await page.waitForSelector('#favorites .favorite:nth-child(10)');
  await page.waitForFunction(() => document.getElementById('target').textContent === '128°');
  assert.equal(await page.locator('#mapFavoriteDots .favorite-dot').count(), 10);
  const compactCompass = (await box(page, '#compass'))[2];

  for (const [mode, width, height] of [['compact',800,480], ['fullhd',1920,1080]]) {
    await page.setViewportSize({ width, height });
    await page.selectOption('#resolution', mode);
    await checkFrame(page, width, height);
    for (const theme of ['dark','light']) {
      if (await page.locator('html').getAttribute('data-theme') !== theme) await page.click('#theme');
      for (const [view, selector] of [['compass','#viewCompass'],['map','#viewMap']]) {
        await page.click(selector);
        assert.equal(await page.getAttribute('#compass','data-view'), view);
        await checkFavoriteGrid(page);
        await page.screenshot({path:path.join(output,`${width}x${height}-${theme}-${view}.png`)});
      }
    }
  }
  assert((await box(page, '#compass'))[2] > 2 * compactCompass);
  await page.reload();
  await page.waitForSelector('#compass[data-view=map]');
  assert.equal(await page.inputValue('#resolution'), 'fullhd');
  assert.equal(await page.getAttribute('html','data-theme'), 'light');
  await checkFrame(page, 1920, 1080);
  await page.waitForFunction(() => document.getElementById('target').textContent === '128°');

  let resolutionNavigations = 0;
  const resolutionMeasurements = [];
  page.on('framenavigated', frame => { if (frame === page.mainFrame()) ++resolutionNavigations; });
  for (const [width, height] of [[1920, 1080], [1920, 950], [1536, 780], [1280, 656], [1200, 640],
    [1200, 600], [1152, 618], [1024, 650], [800, 480]]) {
    await page.setViewportSize({ width, height });
    await page.selectOption('#resolution', 'compact');
    const compactFrame = await box(page, 'body');
    assert.deepEqual(compactFrame, [0, 0, 800, 480]);
    const compactGrid = await page.locator('.layout').evaluate(grid => getComputedStyle(grid).gridTemplateColumns);
    await page.locator('#resolution').press('ArrowDown');
    await checkFrame(page, width, height);
    const fullHdGrid = await page.locator('.layout').evaluate(grid => getComputedStyle(grid).gridTemplateColumns);
    assert.notEqual(fullHdGrid, compactGrid);
    resolutionMeasurements.push({viewport:[width,height], compactFrame, fullHdFrame:await box(page, 'body'), compactGrid, fullHdGrid});
    assert.equal(await page.evaluate(() => localStorage.getItem('rotor-resolution')), 'fullhd');
    assert.equal(await page.getAttribute('#compass', 'data-view'), 'map');
    assert.equal(await page.textContent('#target'), '128°');
    assert.equal(await page.locator('#favorites .favorite').count(), 10);
    const [, lastY, , lastHeight] = await box(page, '#favorites .favorite:last-child');
    assert(lastY + lastHeight <= height);
    assert(await page.locator('#stop').evaluate(button => {
      const {x, y, width, height} = button.getBoundingClientRect();
      return button.contains(document.elementFromPoint(x + width / 2, y + height / 2));
    }));
  }
  assert.equal(resolutionNavigations, 0);
  await writeFile(path.join(output, 'resolution-measurements.json'), JSON.stringify(resolutionMeasurements, null, 2) + '\n');
  await page.setViewportSize({ width: 1920, height: 1080 });
  await checkFrame(page, 1920, 1080);

  await page.click('#mapOptions summary');
  await page.uncheck('#showRings');
  assert(await page.locator('#beamRings').isHidden());
  assert(await page.locator('#beamPrefixes').isVisible());
  await page.uncheck('#showPrefixes');
  await page.check('#showRings');
  assert(await page.locator('#beamPrefixes').isHidden());
  assert(await page.locator('#beamRings').isVisible());
  await page.check('#showShort');
  await page.check('#showLong');
  await page.check('#showSector');
  assert.equal(await page.textContent('#beamWidthValue'), '60°');
  assert.equal(await page.textContent('#shortBearing'), '128°');
  assert.equal(await page.textContent('#longBearing'), '308°');
  await page.locator('#beamWidth').press('Home');
  assert.equal(await page.textContent('#beamWidthValue'), '10°');
  const narrow = await page.getAttribute('#beamSector','d');
  await page.locator('#beamWidth').press('End');
  assert.equal(await page.textContent('#beamWidthValue'), '180°');
  assert.notEqual(await page.getAttribute('#beamSector','d'), narrow);
  assert.deepEqual(sent, []);
  await page.click('#mapOptions summary');

  for (const angle of [0,90,180,270,360,450]) {
    await page.fill('#manualTarget', String(angle));
    await page.click('#manual button');
    await page.waitForFunction(expected => document.getElementById('target').textContent === expected + '°', angle);
    const bearing = angle % 360;
    assert.equal(await page.getAttribute('#targetNeedle','transform'), `rotate(${bearing} 210 178)`);
    assert.equal(await page.textContent('#shortBearing'), `${bearing}°`);
    assert.equal(await page.textContent('#longBearing'), `${(bearing+180)%360}°`);
    const short = page.locator('#beamShort');
    assert(Math.abs(Number(await short.getAttribute('x2')) - (210+152*Math.sin(bearing*Math.PI/180))) < 0.01);
    assert(Math.abs(Number(await short.getAttribute('y2')) - (178-152*Math.cos(bearing*Math.PI/180))) < 0.01);
  }
  for (const action of ['go','stop','park']) {
    const post = page.waitForResponse(r => r.url().endsWith('/api/rotor') && r.request().method()==='POST');
    await page.click('#'+action);
    assert.equal((await post).status(), 200);
  }
  assert.deepEqual(sent, [...Array(6).fill('target'),'go','stop','park']);
  const previous = sent.length;
  for (const [width,height] of [[300,700],[320,700],[390,700],[720,480],[800,400],[1024,700]]) {
    await page.setViewportSize({ width, height });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    const [, y] = await box(page, '#stop');
    assert(y >= 0 && y < 300);
  }
  assert.equal(sent.length, previous);
  for (const angle of [0,90,180,270,360,450]) {
    const telemetry = await page.request.get(origin + '/api/rotor');
    const snapshot = await telemetry.json();
    snapshot.position_tenths = angle * 10;
    await page.route('**/api/rotor', route => route.fulfill({ json:snapshot }), { times:1 });
    await page.waitForFunction(value => document.getElementById('actualNeedle').getAttribute('transform')
      === `rotate(${value} 210 178)`, angle);
  }
  await page.route('**/beam-map.svg', route => route.fulfill({status:404}));
  await page.reload();
  await page.waitForFunction(() => document.getElementById('mapNote').textContent
    === 'This firmware does not contain a beam map.');
  assert.equal(await page.textContent('#mapNote'), 'This firmware does not contain a beam map.');
  assert.equal(await page.getAttribute('#compass','data-view'), 'compass');
  assert.equal(sent.length, previous);

  await page.setViewportSize({width:800,height:480});
  await page.selectOption('#resolution','compact');
  const cards = page.locator('#favorites .favorite');
  const names = ['W'.repeat(30),'E','North Atlantic Test Station','S','East Asia','D','Seven','Eight','Nine','Ten'];
  for (const [slot,name] of names.entries()) {
    await cards.nth(slot).locator('.favorite-edit').click();
    await page.fill('#favName', name);
    await page.fill('#favTarget', String(20+slot));
    const saved = page.waitForResponse(r=>r.request().method()==='POST'&&r.request().postDataJSON().action==='favorite');
    await page.locator('#editor button[data-i=save]').click();
    const response = await saved;
    assert.equal(response.status(),200);
    assert.equal(response.request().postDataJSON().slot,slot);
    await page.waitForFunction(([index,expected])=>
      document.querySelectorAll('.favorite-name')[index]?.textContent===expected,[slot,name]);
  }
  await checkFavoriteGrid(page);
  await cards.nth(1).locator('.favorite-select').click();
  await page.waitForSelector('.favorite:nth-child(2) [aria-pressed=true]');
  await cards.nth(2).locator('.favorite-edit').click();
  await page.click('#delete');
  await page.waitForSelector('.favorite:nth-child(3).empty');
  await checkFavoriteGrid(page);
  await page.screenshot({path:path.join(output,'favorites-states.png')});
  await page.setViewportSize({width:320,height:900});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),320);
  const firstCard = cards.first();
  assert(await firstCard.locator('.favorite-edit').evaluate(el=>el.getBoundingClientRect().width>=40));
  assert.deepEqual(sent.slice(previous),[...Array(10).fill('favorite'),'target','favorite']);
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  await page.close();
}

(async () => {
  await mkdir(output,{recursive:true});
  const server = spawn(process.env.ROTOR_HOST_PYTHON || 'D:/Python/Python310/python.exe',
    ['-u','-c',fixture], { cwd:path.join(root,'tools/rotorhost'), windowsHide:true,
      env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'},stdio:['ignore','pipe','inherit'] });
  let browser;
  try {
    const origin = await new Promise((resolve,reject) => {
      server.once('error',reject);
      server.once('exit',code => reject(new Error('Fixture exited '+code)));
      createInterface({input:server.stdout}).once('line',resolve);
    });
    assert.match(origin,/^http:\/\/127\.0\.0\.1:[0-9]+$/);
    browser = await chromium.launch({ channel:'msedge', headless:true });
    await capture(browser, origin);
    console.log('PASS 8 desktop captures, browser-window resolution switching, persistence, SVG layers, bearings, beam width, favorites, simulated commands and fallback');
  } finally {
    if (browser) await browser.close();
    server.kill();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
