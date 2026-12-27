"""Exercise the actual dashboard in headless Edge against a loopback-only
simulated HTTP service. Never contact an ESP32 or rotor controller."""
import base64
import gzip
import json
import os
import re
import statistics
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import websocket

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build_rotorknob"
VERSION = re.search(r'set\(PROJECT_VER "(v[0-9.]+)"\)', (ROOT / 'CMakeLists.txt').read_text()).group(1)
OUT = Path(os.environ.get("ROTOR_WEB_PREVIEWS", ROOT / "docs/rotor/previews" / VERSION))
DASHBOARD = Path(os.environ.get("ROTOR_WEB_DASHBOARD", ROOT / "components/webcfg/www/dashboard.html"))
CONFIG = ROOT / "components/webcfg/www/rotor.html"
BEAM_MAP = Path(os.environ.get("ROTOR_WEB_MAP", ROOT / "assets/maps/beam-map-example.svg"))
AUTH = "Basic " + base64.b64encode(b"operator:fixture-pass").decode()
BROWSER = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
lock = threading.Lock()
motion = []
requests = []
offline = False
state = {
    "version": VERSION, "generation": 1, "fields": {
        "demo": "1", "host": "192.0.2.10", "command_port": "12000", "local_port": "12001",
        "encoder_step": "5", "brightness": "80", "rotation": "0", "saver": "1",
        "idle_minutes": "5", "ring": "1", "opacity": "40", "callsign": "DK1AJ",
        "locator": "JO31AB", "long_path": "0", "ssid": "Fixture WiFi", "dhcp": "1",
        "ip": "", "mask": "", "gateway": "", "dns": "", "haptic": "1"
    },
    "schema": 1, "ip": "192.0.2.50", "wifi_connected": True, "wifi_password_set": True,
    "haptic_available": True, "queries": 1, "replies": 1, "invalid_replies": 0,
    "controller_go_tolerance_deg": 2.5, "controller_park_tolerance_deg": 0, "display_tolerance_deg": 2,
    "target": 128, "position_valid": True, "position_tenths": 720,
    "feedback_age_ms": 100, "link_ok": True, "simulated": True,
    "favorite_revision": 1, "web_session": 12345678, "command_revision": 0,
    "last_command": 0, "last_send_ok": False,
    "favorites": [
        {"name": name, "target": target}
        for name, target in [
            ("North", 0), ("Scandinavia", 35), ("East Europe", 72),
            ("Middle East", 128), ("South", 180), ("Africa", 210),
            ("South America", 235), ("North America", 290),
            ("West", 270), ("Overlap East", 450)
        ]
    ]
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, code, body, kind="application/json", headers=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def authorized(self):
        if self.headers.get("Authorization") == AUTH:
            return True
        self.send(403, b"Valid administrator credentials required.", "text/plain")
        return False

    def do_GET(self):
        requests.append(("GET", self.path, bool(self.headers.get("Authorization"))))
        if self.path == "/":
            self.send(200, gzip.compress(DASHBOARD.read_bytes(), mtime=0),
                      "text/html; charset=utf-8", {
                          "Content-Encoding": "gzip",
                          "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
                      })
        elif self.path == "/beam-map.svg" and BEAM_MAP.is_file():
            packed = BEAM_MAP.read_bytes()
            if BEAM_MAP.suffix != ".gz":
                packed = gzip.compress(packed, mtime=0)
            self.send(200, packed, "image/svg+xml", {
                "Content-Encoding": "gzip",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'none'; sandbox",
            })
        elif self.path in ("/config", "/config?login=1"):
            self.send(200, CONFIG.read_bytes(), "text/html; charset=utf-8", {"X-Frame-Options": "DENY"})
        elif self.path == "/api/config":
            if self.authorized():
                self.send(200, {"user": "operator", "pwforce": False})
        elif self.path == "/api/rotor":
            with lock:
                self.send(503 if offline else 200, state)
        else:
            self.send(404, {})

    def do_POST(self):
        if self.headers.get("X-Rotor-Request") != "1":
            self.send(403, {})
            return
        if self.path != "/api/rotor":
            self.send(404, {})
            return
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        requests.append(("POST", self.path, bool(self.headers.get("Authorization"))))
        action = data["action"]
        ordinary_fields = {"encoder_step", "brightness", "rotation", "saver", "idle_minutes", "ring",
                           "opacity", "callsign", "locator", "long_path", "haptic"}
        public_save = action == "save" and set(data.get("fields", {})) <= ordinary_fields
        if (action in ("backup", "restore") or (action == "save" and not public_save)) and not self.authorized():
            return
        with lock:
            if offline:
                self.send(503, {})
                return
            if action == "save":
                if data["generation"] != state["generation"]:
                    self.send(409, {})
                    return
                state["fields"].update(data["fields"])
                state["generation"] += 1
            elif action == "target":
                state["target"] = data["target"]
            elif action == "favorite":
                if data["revision"] != state["favorite_revision"]:
                    self.send(409, {})
                    return
                state["favorites"][data["slot"]] = {"name": data["name"], "target": data["target"]}
                state["favorite_revision"] += 1
            elif action in ("go", "park", "stop"):
                if action != "stop" and (data["generation"] != state["generation"]
                        or data["web_session"] != state["web_session"]
                        or data["command_revision"] != state["command_revision"]
                        or not state["position_valid"]):
                    self.send(409, {})
                    return
                if action == "go" and data["target"] != state["target"]:
                    self.send(409, {})
                    return
                motion.append(action)
                state["command_revision"] += 1
                state["last_command"] = ["", "go", "stop", "park"].index(action)
                state["last_send_ok"] = True
                if action in ("go", "stop"):
                    state["external_target_pending"] = False
            else:
                self.send(400, {})
                return
            self.send(200, state)


def wait_for(predicate, seconds=10):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        result = predicate()
        if result:
            return result
        time.sleep(.10)
    raise AssertionError("Timed out waiting for browser state")


class Tab:
    def __init__(self, devtools, url, width, height,
                 ready="document.readyState==='complete' && document.querySelector('#actual')?.textContent==='72.0°'"):
        req = Request(devtools + "/json/new?about:blank", method="PUT")
        page = json.load(urlopen(req))
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=25, suppress_origin=True)
        self.id = 0
        self.challenges = []
        self.call("Page.enable")
        self.call("Network.enable")
        self.resize(width, height)
        self.call("Page.navigate", {"url": url})
        wait_for(lambda: self.eval(ready))

    def call(self, method, params=None):
        self.id += 1
        self.ws.send(json.dumps({"id": self.id, "method": method, "params": params or {}}))
        while True:
            result = json.loads(self.ws.recv())
            if result.get("method") == "Network.responseReceived":
                response = result["params"]["response"]
                if response["status"] == 401 or any(k.lower() == "www-authenticate" for k in response["headers"]):
                    self.challenges.append(response["url"])
            if result.get("id") == self.id:
                if "error" in result:
                    raise RuntimeError(result["error"])
                return result.get("result", {})

    def eval(self, expression):
        result = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in result:
            raise RuntimeError(result["exceptionDetails"])
        return result["result"].get("value")

    def resize(self, width, height):
        self.call("Emulation.setDeviceMetricsOverride", {
            "width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 600
        })

    def click(self, selector):
        self.call("Page.bringToFront")
        assert self.eval(f"document.querySelector({json.dumps(selector)})?.click(); true")

    def tap(self, selector):
        """Use a real browser hit test and pointer event at the control center."""
        self.call("Page.bringToFront")
        position = self.eval(f"""(()=>{{const r=document.querySelector({json.dumps(selector)}).getBoundingClientRect();return {{x:r.left+r.width/2,y:r.top+r.height/2}}}})()""")
        self.call("Input.dispatchMouseEvent", {"type": "mousePressed", "button": "left", "clickCount": 1, **position})
        self.call("Input.dispatchMouseEvent", {"type": "mouseReleased", "button": "left", "clickCount": 1, **position})

    def activate(self):
        self.call("Page.bringToFront")
        wait_for(lambda: self.eval("online() && !busy && !stopBusy"), 20)

    def screenshot(self, name):
        self.call("Page.bringToFront")
        time.sleep(.3)
        png = self.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        (OUT / name).write_bytes(base64.b64decode(png["data"]))

    def close(self):
        self.ws.close()


def compact_layout(tab, width, height, editor=False, allow_long_name=False):
    """Measure actual browser boxes and hit targets, including the open editor."""
    metrics = tab.eval(r"""(()=>{
      const doc=document.documentElement,rect=e=>e.getBoundingClientRect();
      const inView=r=>r.left>=-0.5&&r.top>=-0.5&&r.right<=innerWidth+0.5&&r.bottom<=innerHeight+0.5;
      const elements=[...document.querySelectorAll('.favorite button,#manualTarget,#manual button,#go,#stop,#park,#lang,#theme')].filter(e=>e.getClientRects().length);
      if(!document.querySelector('#editor').hidden) elements.push(...document.querySelectorAll('#editor input,#editor button'));
      const controls=elements.map(e=>{const r=rect(e),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
        return {label:e.id||e.textContent.trim(),width:r.width,height:r.height,visible:inView(r),hit:!!hit&&(e===hit||e.contains(hit)),font:parseFloat(getComputedStyle(e).fontSize)};});
      const names=[...document.querySelectorAll('.favorite-name')].filter(e=>e.getClientRects().length).map(e=>({name:e.textContent,clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      const links=[...document.querySelectorAll('header nav a,.diagnostics')].map(e=>{const r=rect(e),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return {text:e.textContent,width:r.width,height:r.height,visible:inView(r),hit:!!hit&&(e===hit||e.contains(hit))};});
      const dial=rect(document.querySelector('#compass')),diameter=328*document.querySelector('#compass').getScreenCTM().a;
      const overlaps=[];
      for(const badge of document.querySelectorAll('.instrument-state,.telemetry-state'))for(const label of document.querySelectorAll('.degree,.cardinal')){
        const a=rect(badge),b=rect(label);if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5)overlaps.push([badge.textContent,label.textContent]);
      }
      const readings=[...document.querySelectorAll('.reading')].map(e=>({text:e.textContent,visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1,client:[e.clientWidth,e.clientHeight],scroll:[e.scrollWidth,e.scrollHeight]}));
      const header=[...document.querySelectorAll('header .brand,#connection,#mode,header nav a')].map(e=>({text:e.textContent,visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      const feedback=[...document.querySelectorAll('#message,#lastCommand')].map(e=>({text:e.textContent,visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      return {viewport:[innerWidth,innerHeight],document:[doc.scrollWidth,doc.scrollHeight],dial:[dial.width,dial.height,dial.left],diameter,overlaps,
       favorites:document.querySelectorAll('.favorite').length,editor:!document.querySelector('#editor').hidden,controls,names,readings,header,feedback,links};
    })()""")
    assert metrics['viewport'] == [width, height], metrics
    assert metrics['document'] == [width, height], f"Page scroll at {width}x{height}: {metrics['document']}"
    assert metrics['favorites'] == 10 and metrics['editor'] == editor, metrics
    assert metrics['dial'][2] < width / 2 and not metrics['overlaps'], metrics
    if width == 800:
        assert 320 <= metrics['diameter'] <= 350, metrics['diameter']
    for control in metrics['controls']:
        assert control['visible'] and control['hit'], control
        assert control['width'] >= 40 and control['height'] >= 40 and control['font'] >= 12, control
    assert all(r['visible'] and not r['clipped'] for r in metrics['readings']), metrics['readings']
    if not allow_long_name:
        assert not any(n['clipped'] for n in metrics['names']), metrics['names']
    assert all(r['visible'] and not r['clipped'] for r in metrics['header'] + metrics['feedback']), metrics
    assert all(r['visible'] and r['hit'] and r['width']>=24 and r['height']>=24 for r in metrics['links']), metrics['links']
    print(f"PASS {width}x{height} {tab.eval('language')} {tab.eval('theme')} editor={editor}: zero scroll, compass {metrics['diameter']:.0f}px, {len(metrics['controls'])} visible hit targets")


def preferences(tab, language, theme):
    tab.eval(f"document.querySelector('#lang').value={json.dumps(language)};document.querySelector('#lang').dispatchEvent(new Event('change'))")
    if tab.eval('document.documentElement.dataset.theme') != theme:
        tab.click('#theme')
    assert tab.eval('document.documentElement.lang') == language
    assert tab.eval('document.documentElement.dataset.theme') == theme


def external_notification(tab):
    global offline
    tab.activate()
    since = len(requests)
    commands = len(motion)
    with lock:
        state.update(target=0, target_valid=False, external_target_pending=False, simulated=False)
        state['fields']['demo'] = '0'
        state.update(position_valid=False, position_stale=False, position_tenths=None,
                     feedback_age_ms=4294967295, link_ok=True, link_age_ms=100)
    wait_for(lambda: tab.eval("document.querySelector('#instrumentState').textContent===tr('noPosition')"
                              "&&document.querySelector('#actualNeedle').style.display==='none'"
                              "&&document.querySelector('#actual').textContent==='---'"
                              "&&document.querySelector('#go').disabled&&document.querySelector('#park').disabled"
                              "&&!document.querySelector('#stop').disabled"))
    for heading in (0, 90, 180, 270):
        with lock:
            state.update(position_valid=True, position_tenths=heading * 10, feedback_age_ms=100)
        wait_for(lambda: tab.eval(f"document.querySelector('#actual').textContent==='{heading}.0°'"
                                  "&&document.querySelector('#actualNeedle').style.display!=='none'"
                                  f"&&document.querySelector('#actualNeedle').getAttribute('transform')==='rotate({heading} 210 178)'"
                                  "&&document.querySelector('#targetNeedle').style.display==='none'"))
    with lock:
        state.update(position_tenths=720)
    wait_for(lambda: tab.eval("document.querySelector('#target').textContent==='---'"
                              "&&document.querySelector('#targetNeedle').style.display==='none'"
                              "&&document.querySelector('#actual').textContent==='72.0°'"
                              "&&document.querySelector('#go').disabled&&!document.querySelector('#park').disabled"))
    with lock:
        state.update(target=359, target_valid=True, external_target_pending=True)
    alert = "document.querySelector('#go').hasAttribute('data-external-target')"
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#target').textContent==='359°'"))
    assert tab.eval("document.querySelector('#actual').textContent==='72.0°'")
    assert tab.eval("getComputedStyle(document.querySelector('#go')).animationDuration==='1s'")
    assert tab.eval("""(()=>{
      const go=document.querySelector('#go'), a=go.getAnimations()[0];
      a.pause();a.currentTime=0;const low=getComputedStyle(go).boxShadow;
      a.currentTime=500;const high=getComputedStyle(go).boxShadow;
      a.currentTime=1000;const cycle=getComputedStyle(go).boxShadow;
      a.play();window.externalAnimation=a;return low!==high&&low===cycle;
    })()""")
    for angle in (0, 450):
        with lock:
            state['target'] = angle
        wait_for(lambda: tab.eval(f"document.querySelector('#target').textContent==='{angle}°'"))
        assert tab.eval(f"document.querySelector('#targetNeedle').getAttribute('transform')==='rotate({angle % 360} 210 178)'")
    with lock:
        state.update(position_tenths=0)
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#target').textContent==='450°'"
                              "&&document.querySelector('#actual').textContent==='0.0°'"))
    with lock:
        offline = True
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#target').textContent==='450°'"
                              "&&document.querySelector('#actual').textContent==='---'"))
    with lock:
        state.update(position_tenths=720)
        offline = False
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#target').textContent==='450°'"
                              "&&document.querySelector('#actual').textContent==='72.0°'"))
    # A running controller can confirm the query without a usable ADC sample.
    with lock:
        state.update(position_valid=False, position_stale=True, position_tenths=None,
                     feedback_age_ms=100, link_ok=True, link_age_ms=100)
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#connection').textContent===tr('live')"
                              "&&document.querySelector('#telemetryState').textContent===tr('stale')"
                              "&&document.querySelector('#actual').textContent==='---'"
                              "&&document.querySelector('#target').textContent==='450°'"
                              "&&document.querySelector('#go').disabled&&document.querySelector('#park').disabled"
                              "&&!document.querySelector('#stop').disabled"))
    with lock:
        state.update(link_ok=False, link_age_ms=4000)
    wait_for(lambda: tab.eval(alert + "&&document.querySelector('#connection').textContent===tr('unavailable')"
                              "&&document.querySelector('#target').textContent==='450°'"))
    with lock:
        state.update(position_valid=True, position_stale=False, position_tenths=720,
                     feedback_age_ms=100, link_ok=True, link_age_ms=100)
    wait_for(lambda: tab.eval(alert + "&&!document.querySelector('#go').disabled"))
    with lock:
        state.update(position_tenths=0)
    wait_for(lambda: tab.eval("document.querySelector('#actual').textContent==='0.0°'"))
    for width, height, preset in ((800, 480, 'compact'), (1920, 1080, 'fullhd')):
        tab.resize(width, height)
        tab.eval(f"(()=>{{const choice=document.querySelector('#resolution');choice.value='{preset}';choice.dispatchEvent(new Event('change'));}})()")
        assert tab.eval(f"document.documentElement.dataset.resolution==='{preset}'")
        for theme in ('dark', 'light'):
            preferences(tab, 'de', theme)
            for view in ('Compass', 'Map'):
                tab.click('#view' + view)
                wait_for(lambda: tab.eval(f"document.querySelector('#view{view}').getAttribute('aria-pressed')==='true'"))
                assert tab.eval(alert + "&&document.querySelector('#go').getAnimations()[0]===window.externalAnimation"
                                "&&!document.querySelector('#go').disabled&&!document.querySelector('#stop').disabled"
                                "&&document.querySelector('#actual').textContent==='0.0°'"
                                "&&getComputedStyle(document.querySelector('#actualNeedle')).display!=='none'"
                                "&&document.querySelector('#actualNeedle').getAttribute('transform')==='rotate(0 210 178)'")
    with lock:
        state.update(position_tenths=720)
    assert len(motion) == commands and all(method == 'GET' for method, _, _ in requests[since:])
    tab.click('#park')
    wait_for(lambda: motion[commands:] == ['park'])
    wait_for(lambda: tab.eval(alert + "&&!document.querySelector('#go').disabled"))
    tab.click('#go')
    wait_for(lambda: not tab.eval(alert))
    with lock:
        state.update(target=94, external_target_pending=True)
    wait_for(lambda: tab.eval(alert))
    tab.click('#stop')
    wait_for(lambda: not tab.eval(alert))
    assert motion[commands:] == ['park', 'go', 'stop']
    print('PASS external target in Compass and Map, both themes and desktop presets: 1 Hz, no implicit POST, explicit PARK/GO/STOP')


def run():
    global offline
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    url = f"http://127.0.0.1:{server.server_port}/"
    profile = BUILD / f"edge-dashboard-{int(time.time())}"
    log = (BUILD / f"edge-dashboard-{VERSION}.log").open("w")
    process = subprocess.Popen([
        str(BROWSER), "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
        "--disable-background-networking", "--disable-extensions", "--disable-sync",
        "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows",
        "--no-proxy-server", "--remote-debugging-port=0", "--remote-debugging-address=127.0.0.1",
        f"--user-data-dir={profile}", "about:blank"
    ], stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
    tabs = []
    try:
        with urlopen(url + "api/rotor", timeout=3) as response:
            assert response.status == 200 and "password" not in json.load(response)["fields"]
        try:
            urlopen(Request(url + "api/rotor", method="POST",
                            headers={"X-Rotor-Request": "1", "Content-Type": "application/json"},
                            data=b'{"action":"save","generation":1,"fields":{"host":"192.0.2.11"}}'), timeout=3)
            raise AssertionError("unauthenticated controller configuration accepted")
        except HTTPError as exc:
            assert exc.code == 403 and not exc.headers.get("WWW-Authenticate")
        active = profile / "DevToolsActivePort"
        wait_for(active.exists, 20)
        port = active.read_text().splitlines()[0]
        devtools = f"http://127.0.0.1:{port}"
        wait_for(lambda: urlopen(devtools + "/json/version", timeout=10).status == 200, 30)
        # A newly created browser profile, without injected/cached credentials.
        fresh = Tab(devtools, url, 1024, 600)
        tabs.append(fresh)
        fresh.click("#theme")
        assert fresh.eval("document.documentElement.dataset.theme==='light'")
        fresh.click("#settings")
        wait_for(lambda: fresh.eval("document.readyState==='complete' && document.querySelector('[name=brightness]')?.value==='80'"))
        assert fresh.eval("document.documentElement.dataset.theme==='light' && getComputedStyle(document.querySelector('fieldset')).backgroundImage.includes('linear-gradient')")
        assert fresh.eval("performance.getEntriesByType('resource').every(entry=>entry.initiatorType!=='link')")
        assert fresh.eval("!document.querySelector('#config').hidden && document.querySelector('#administration').hidden")
        assert fresh.eval("document.querySelector('[name=password]').value==='' && document.querySelector('[name=password]').placeholder.includes('Stored')")
        fresh.eval("document.querySelector('[name=brightness]').value='81';document.querySelector('#config').dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#config').requestSubmit();true")
        wait_for(lambda: fresh.eval("document.querySelector('#message')?.textContent.startsWith('Saved.')"))
        assert state['fields']['brightness'] == '81' and not motion
        assert not any(auth for _, _, auth in requests), requests
        assert not any(path in ('/api/config', '/config?login=1') for _, path, _ in requests), requests
        fresh.screenshot('web-config-passwordless.png')
        fresh.eval("document.querySelector('[name=host]').value='192.0.2.11';document.querySelector('#config').dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#config').requestSubmit();true")
        assert fresh.eval("document.querySelector('#message').textContent.includes('Administration')&&document.querySelector('#administration').hidden")
        assert state['fields']['host'] == '192.0.2.10'
        fresh.click('#openAdmin')
        fresh.eval("document.querySelector('#adminUser').value='operator';document.querySelector('#adminPass').value='wrong';document.querySelector('#adminForm').requestSubmit();true")
        wait_for(lambda: fresh.eval("document.querySelector('#message').textContent.includes('Valid administrator credentials')"))
        fresh.eval("document.querySelector('#adminPass').value='fixture-pass';document.querySelector('#adminForm').requestSubmit();true")
        wait_for(lambda: fresh.eval("document.querySelector('#message').textContent.includes('signed in for this tab')"))
        fresh.eval("document.querySelector('#config').requestSubmit();true")
        wait_for(lambda: state['fields']['host'] == '192.0.2.11')
        wait_for(lambda: fresh.eval("document.querySelector('#message').textContent.startsWith('Saved.')"))
        assert fresh.eval("performance.getEntriesByType('navigation')[0].type==='navigate'")
        assert not fresh.challenges
        fresh.click('#closeAdmin')
        fresh.call("Page.navigate", {"url": "about:blank"})
        print("PASS fresh Edge profile: anonymous dashboard/configuration/brightness; explicit in-page administration, denied credentials without challenge, protected save, no reload or movement")
        public_start = len(requests)
        a = Tab(devtools, url, 1920, 1080)
        tabs.append(a)
        b = Tab(devtools, url, 800, 480)
        tabs.append(b)
        assert not motion
        assert a.eval("document.querySelectorAll('.favorite').length") == 10
        for width, height in ((800,480), (1024,600), (1920,1080), (390,844)):
            b.resize(width,height)
            b.activate()
            for language in ('en','de'):
                for theme in ('dark','light'):
                    preferences(b,language,theme)
                    b.eval('scrollTo(0,0)')
                    b.screenshot(f'web-{width}x{height}-{language}-{theme}.png')
                    if height <= 600:
                        compact_layout(b,width,height)
                    else:
                        assert b.eval("document.documentElement.scrollWidth<=innerWidth")
                        assert b.eval("document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
                    if (width,height)==(800,480):
                        edit_button = '.favorite:nth-child(1) button:last-child'
                        wait_for(lambda: b.eval(f"!document.querySelector({json.dumps(edit_button)}).disabled && Date.now()-received<1500"))
                        b.tap(edit_button)
                        wait_for(lambda: b.eval("!document.querySelector('#editor').hidden"))
                        compact_layout(b,width,height,editor=True)
                        b.screenshot(f'web-{width}x{height}-{language}-{theme}-editor.png')
                        b.tap('#cancel')
            if width==390:
                b.eval('scrollTo(0,document.body.scrollHeight)')
                assert b.eval("document.querySelector('#stop').getBoundingClientRect().top>=0&&document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
                b.screenshot('web-390x844-de-light-favorites.png')
        b.resize(800,480)
        b.activate()
        preferences(b,'de','light')
        b.eval('scrollTo(0,0)')
        preferences(a,'en','dark')
        preferences(b,'de','light')
        compact_layout(b,800,480)
        # A geometric change is observed only between fresh samples. A sample
        # after a generation change must not be presented as continuing motion.
        preferences(b,'de','dark')
        with lock:
            state['position_tenths']=735
        wait_for(lambda:b.eval("document.querySelector('#actual').textContent==='73.5°'&&document.querySelector('#instrumentState').dataset.kind==='moving'"))
        compact_layout(b,800,480)
        b.screenshot('web-state-azimuth-change.png')
        with lock:
            state['generation']+=1
            state['position_tenths']=720
        wait_for(lambda:b.eval("document.querySelector('#actual').textContent==='72.0°'&&document.querySelector('#instrumentState').dataset.kind!=='moving'"))
        assert not motion
        preferences(b,'de','light')
        # Exercise maximum-width numeric values and an existing long favorite.
        with lock:
            state['position_tenths']=3599
            state['target']=450
            previous=state['favorites'][0]
            full_name='Antenna North East Reference 1'
            assert len(full_name.encode())<=30
            state['favorites'][0]={'name':full_name,'target':450}
            state['favorite_revision']+=1
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='359.9°'&&document.querySelector('#target').textContent==='450°'"))
        compact_layout(b,800,480,allow_long_name=True)
        assert b.eval("document.querySelector('.favorite:first-child button').title") == full_name
        b.tap('.favorite:first-child button:last-child')
        assert b.eval("document.querySelector('#favName').value") == full_name
        compact_layout(b,800,480,editor=True,allow_long_name=True)
        b.tap('#cancel')
        with lock:
            state['position_tenths']=720
            state['target']=128
            state['favorites'][0]=previous
            state['favorite_revision']+=1
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='72.0°'&&document.querySelector('#target').textContent==='128°'"))
        # A real pointer tap on the compact compass at east must select 90°.
        b.activate()
        point=b.eval("(()=>{const p=new DOMPoint(366,178).matrixTransform(document.querySelector('#compass').getScreenCTM());return {x:p.x,y:p.y}})()")
        for event in ('mousePressed','mouseReleased'):
            b.call('Input.dispatchMouseEvent', {'type':event,'button':'left','clickCount':1,**point})
        wait_for(lambda: b.eval("document.querySelector('#target').textContent==='90°'"))
        wait_for(lambda: a.eval("document.querySelector('#target').textContent==='90°'"))
        assert not motion
        b.tap(".favorite:nth-child(6) button")
        wait_for(lambda: a.eval("document.querySelector('#target').textContent==='210°'"))
        assert not motion
        # Simulate physical encoder selection in authoritative service.
        with lock:
            state["target"] = 333
        wait_for(lambda: a.eval("document.querySelector('#target').textContent==='333°'"))
        wait_for(lambda: b.eval("document.querySelector('#target').textContent==='333°'"))
        a.activate()
        a.eval("document.querySelector('#manualTarget').value=450;document.querySelector('#manual').requestSubmit();true")
        wait_for(lambda: b.eval("document.querySelector('#target').textContent==='450°'"))
        assert not motion
        wait_for(lambda: a.eval("document.querySelector('#target').textContent==='450°'&&!document.querySelector('#go').disabled"))
        b.activate()
        b.tap(".favorite:nth-child(1) button:last-child")
        assert b.eval("!document.querySelector('#editor').hidden"), b.eval("document.querySelector('#message').textContent")
        b.eval("document.querySelector('#favName').value='Polar';document.querySelector('#favTarget').value=0;true")
        compact_layout(b,800,480,editor=True)
        b.tap("#editor button[data-i=save]")
        try:
            wait_for(lambda: a.eval("document.querySelector('.favorite:first-child button').textContent.includes('Polar')"))
        except AssertionError:
            print("Favorite debug", b.eval("({message:document.querySelector('#message').textContent,editSlot,busy,editRevision,rev:state?.favorite_revision,name:document.querySelector('#favName').value,valid:document.querySelector('#editor').checkValidity()})"), state["favorites"][0], flush=True)
            raise
        assert not motion
        # The second session observes the command revision and presses STOP.
        a.activate()
        a.click("#go")
        wait_for(lambda: motion == ["go"])
        # A mechanical TARGET of 450° can coincide geographically with 90°;
        # the badge must describe only that geographic match.
        with lock:
            state['position_tenths']=900
        wait_for(lambda:b.eval("document.querySelector('#actual').textContent==='90.0°'&&document.querySelector('#target').textContent==='450°'&&document.querySelector('#remaining').textContent==='0.0°'&&document.querySelector('#instrumentState').dataset.kind==='reached'"))
        preferences(b,'de','dark')
        b.screenshot('web-state-geographic-target.png')
        with lock:
            state['position_tenths']=720
        wait_for(lambda:b.eval("document.querySelector('#actual').textContent==='72.0°'"))
        b.tap("#stop")
        wait_for(lambda: motion == ["go", "stop"])
        a.activate()
        wait_for(lambda: a.eval("!document.querySelector('#park').disabled&&state.command_revision") == state['command_revision'])
        a.click("#park")
        wait_for(lambda: motion == ["go", "stop", "park"])
        # The fixture can present the LIVE send/unconfirmed status without any
        # connection to hardware. Do not retain a DEMO indication in LIVE.
        with lock:
            state['fields']['demo']='0';state['simulated']=False
        wait_for(lambda:b.eval("document.querySelector('#mode').textContent==='LIVE'&&document.querySelector('#lastCommand').textContent.includes('unbestätigt')"))
        with lock:
            state['fields']['demo']='1';state['simulated']=True
        wait_for(lambda:b.eval("document.querySelector('#mode').textContent==='DEMO'"))
        # Invalid or old feedback disappears and GO/PARK are disabled.
        with lock:
            state["feedback_age_ms"] = 4000;state['position_valid']=False;state['position_tenths']=None;state['link_ok']=False
        wait_for(lambda: a.eval("document.querySelector('#actual').textContent==='---'"))
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='---'"))
        compact_layout(b,800,480)
        assert a.eval("document.querySelector('#go').disabled&&document.querySelector('#actualNeedle').style.display==='none'")
        assert a.eval("!document.querySelector('#stop').disabled")
        assert b.eval("document.querySelector('#telemetryState').textContent==='AZ? VERALTET'&&document.querySelector('#park').disabled")
        b.screenshot('web-state-stale.png')
        with lock:
            state['feedback_age_ms']=4294967295
        wait_for(lambda:b.eval("document.querySelector('#telemetryState').textContent==='AZ? FEHLT'"))
        assert b.eval("document.querySelector('#actual').textContent==='---'&&document.querySelector('#go').disabled&&document.querySelector('#park').disabled&&!document.querySelector('#stop').disabled")
        compact_layout(b,800,480)
        b.screenshot('web-state-missing.png')
        with lock:
            state["feedback_age_ms"] = 100;state['position_valid']=True;state['position_tenths']=720;state['link_ok']=True
            offline = True
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='---'&&document.querySelector('#connection').textContent==='Browser offline'"))
        compact_layout(b,800,480)
        b.screenshot('web-state-disconnected.png')
        with lock:
            offline = False
        wait_for(lambda: a.eval("document.querySelector('#actual').textContent==='72.0°'"))
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='72.0°'"))
        assert motion == ["go", "stop", "park"]
        preferences(b,'de','light')
        # Refresh both tabs, including language/theme persistence. No motion replay.
        a.call("Page.reload")
        b.call("Page.reload")
        wait_for(lambda: b.eval("document.documentElement?.lang==='de'&&document.querySelector('#target')?.textContent==='450°'"))
        wait_for(lambda: a.eval("document.querySelector('#target')?.textContent==='450°'"))
        assert motion == ["go", "stop", "park"]
        b.activate()
        b.call('Performance.enable')
        before={x['name']:x['value'] for x in b.call('Performance.getMetrics')['metrics']}
        paint_ms=b.eval("(()=>{const t=performance.now();for(let i=0;i<100;i++)paint();return performance.now()-t})()")
        after={x['name']:x['value'] for x in b.call('Performance.getMetrics')['metrics']}
        task_ms=(after.get('TaskDuration',0)-before.get('TaskDuration',0))*1000
        print(f"Host browser 100 DOM updates: {paint_ms:.1f} ms; renderer task {task_ms:.1f} ms; JS heap {after.get('JSHeapUsedSize',0):.0f} bytes")
        # Browser timing is local simulation only.
        elapsed = []
        for _ in range(20):
            start = time.perf_counter()
            with urlopen(url + "api/rotor", timeout=3) as response:
                json.load(response)
            elapsed.append((time.perf_counter() - start) * 1000)
        assert not any(auth or path.startswith('/api/config') for _, path, auth in requests[public_start:])
        assert not any(tab.challenges for tab in tabs)
        print("PASS browser: anonymous dual sessions, manual/compass/favorite selection, German/light persistence, explicit GO/STOP/PARK, stale and reconnect without replay")
        print(f"Loopback simulated GET /api/rotor: median {statistics.median(elapsed):.2f} ms, max {max(elapsed):.2f} ms (20 requests)")
        external_notification(b)
    finally:
        for tab in tabs:
            tab.close()
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
        log.close()
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
