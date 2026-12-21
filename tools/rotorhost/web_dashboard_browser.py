"""Exercise the actual dashboard in headless Edge against a loopback-only
simulated HTTP service. Never contact an ESP32 or rotor controller."""
import base64
import gzip
import json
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
OUT = ROOT / "docs/rotor/previews" / VERSION
DASHBOARD = ROOT / "components/webcfg/www/dashboard.html"
AUTH = "Basic " + base64.b64encode(b"operator:fixture-pass").decode()
BROWSER = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
lock = threading.Lock()
motion = []
offline = False
state = {
    "version": VERSION, "generation": 1, "fields": {"demo": "1"},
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
        self.send(401, b"authentication required", "text/plain",
                  {"WWW-Authenticate": 'Basic realm="Rotor fixture"'})
        return False

    def do_GET(self):
        if not self.authorized():
            return
        if self.path == "/":
            self.send(200, gzip.compress(DASHBOARD.read_bytes(), mtime=0),
                      "text/html; charset=utf-8", {
                          "Content-Encoding": "gzip",
                          "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
                      })
        elif self.path == "/api/rotor":
            with lock:
                self.send(503 if offline else 200, state)
        else:
            self.send(404, {})

    def do_POST(self):
        if not self.authorized():
            return
        if self.headers.get("X-Rotor-Request") != "1":
            self.send(403, {})
            return
        if self.path != "/api/rotor":
            self.send(404, {})
            return
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            if offline:
                self.send(503, {})
                return
            action = data["action"]
            if action == "target":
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
    def __init__(self, devtools, url, width, height):
        req = Request(devtools + "/json/new?about:blank", method="PUT")
        page = json.load(urlopen(req))
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=25, suppress_origin=True)
        self.id = 0
        self.call("Page.enable")
        self.call("Network.enable")
        self.call("Network.setExtraHTTPHeaders", {"headers": {"Authorization": AUTH}})
        self.resize(width, height)
        self.call("Page.navigate", {"url": url})
        wait_for(lambda: self.eval("document.readyState==='complete' && document.querySelector('#actual')?.textContent==='72.0°'"))

    def call(self, method, params=None):
        self.id += 1
        self.ws.send(json.dumps({"id": self.id, "method": method, "params": params or {}}))
        while True:
            result = json.loads(self.ws.recv())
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
      const elements=[...document.querySelectorAll('.favorite button,#manualTarget,#manual button,#go,#stop,#park,#lang,#theme')];
      if(!document.querySelector('#editor').hidden) elements.push(...document.querySelectorAll('#editor input,#editor button'));
      const controls=elements.map(e=>{const r=rect(e),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
        return {label:e.id||e.textContent.trim(),width:r.width,height:r.height,visible:inView(r),hit:!!hit&&(e===hit||e.contains(hit)),font:parseFloat(getComputedStyle(e).fontSize)};});
      const names=[...document.querySelectorAll('.favorite button:first-of-type span:first-child')].map(e=>({name:e.textContent,clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      const links=[...document.querySelectorAll('header nav a,.favorites-heading a')].map(e=>{const r=rect(e),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return {text:e.textContent,width:r.width,height:r.height,visible:inView(r),hit:!!hit&&(e===hit||e.contains(hit))};});
      const dial=rect(document.querySelector('#compass'));
      const readings=[...document.querySelectorAll('.reading')].map(e=>({visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      const header=[...document.querySelectorAll('header .brand,#connection,#mode,header nav a')].map(e=>({text:e.textContent,visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      const feedback=[...document.querySelectorAll('#message,#lastCommand')].map(e=>({text:e.textContent,visible:inView(rect(e)),clipped:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}));
      return {viewport:[innerWidth,innerHeight],document:[doc.scrollWidth,doc.scrollHeight],dial:[dial.width,dial.height,dial.left],
       favorites:document.querySelectorAll('.favorite').length,editor:!document.querySelector('#editor').hidden,controls,names,readings,header,feedback,links};
    })()""")
    assert metrics['viewport'] == [width, height], metrics
    assert metrics['document'] == [width, height], f"Page scroll at {width}x{height}: {metrics['document']}"
    assert metrics['favorites'] == 10 and metrics['editor'] == editor, metrics
    assert abs(metrics['dial'][0] - metrics['dial'][1]) < 1 and metrics['dial'][2] < width / 2, metrics['dial']
    if width == 800:
        assert 280 <= metrics['dial'][0] <= 320, metrics['dial']
    for control in metrics['controls']:
        assert control['visible'] and control['hit'], control
        assert control['width'] >= 40 and control['height'] >= 40 and control['font'] >= 12, control
    assert all(r['visible'] and not r['clipped'] for r in metrics['readings']), metrics['readings']
    if not allow_long_name:
        assert not any(n['clipped'] for n in metrics['names']), metrics['names']
    assert all(r['visible'] and not r['clipped'] for r in metrics['header'] + metrics['feedback']), metrics
    assert all(r['visible'] and r['hit'] and r['width']>=24 and r['height']>=24 for r in metrics['links']), metrics['links']
    print(f"PASS {width}x{height} {tab.eval('language')} {tab.eval('theme')} editor={editor}: zero scroll, compass {metrics['dial'][0]:.0f}px, {len(metrics['controls'])} visible hit targets")


def preferences(tab, language, theme):
    tab.eval(f"document.querySelector('#lang').value={json.dumps(language)};document.querySelector('#lang').dispatchEvent(new Event('change'))")
    if tab.eval('document.documentElement.dataset.theme') != theme:
        tab.click('#theme')
    assert tab.eval('document.documentElement.lang') == language
    assert tab.eval('document.documentElement.dataset.theme') == theme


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
        try:
            urlopen(url + "api/rotor", timeout=3)
            raise AssertionError("unauthenticated request accepted")
        except HTTPError as exc:
            assert exc.code == 401
        active = profile / "DevToolsActivePort"
        wait_for(active.exists, 20)
        port = active.read_text().splitlines()[0]
        devtools = f"http://127.0.0.1:{port}"
        wait_for(lambda: urlopen(devtools + "/json/version", timeout=10).status == 200, 30)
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
                    if height <= 600:
                        compact_layout(b,width,height)
                    else:
                        assert b.eval("document.documentElement.scrollWidth<=innerWidth")
                        assert b.eval("document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
                    b.screenshot(f'web-{width}x{height}-{language}-{theme}.png')
                    if (width,height)==(800,480):
                        b.tap('.favorite:nth-child(1) button:last-child')
                        assert b.eval("!document.querySelector('#editor').hidden")
                        compact_layout(b,width,height,editor=True)
                        b.screenshot(f'web-{width}x{height}-{language}-{theme}-editor.png')
                        b.tap('#cancel')
            if width==390:
                b.eval('scrollTo(0,document.body.scrollHeight)')
                assert b.eval("document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
                b.screenshot('web-390x844-de-light-favorites.png')
        b.resize(800,480)
        b.activate()
        preferences(b,'de','light')
        b.eval('scrollTo(0,0)')
        preferences(a,'en','dark')
        preferences(b,'de','light')
        compact_layout(b,800,480)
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
        point=b.eval("(()=>{const r=document.querySelector('#compass').getBoundingClientRect();return {x:r.left+r.width*.9,y:r.top+r.height*.5}})()")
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
        b.tap("#stop")
        wait_for(lambda: motion == ["go", "stop"])
        a.activate()
        wait_for(lambda: a.eval("!document.querySelector('#park').disabled&&state.command_revision") == state['command_revision'])
        a.click("#park")
        wait_for(lambda: motion == ["go", "stop", "park"])
        # Invalid or old feedback disappears and GO/PARK are disabled.
        with lock:
            state["feedback_age_ms"] = 4000
        wait_for(lambda: a.eval("document.querySelector('#actual').textContent==='---'"))
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='---'"))
        compact_layout(b,800,480)
        assert a.eval("document.querySelector('#go').disabled&&document.querySelector('#actualNeedle').style.display==='none'")
        assert a.eval("!document.querySelector('#stop').disabled")
        with lock:
            state["feedback_age_ms"] = 100
            offline = True
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='---'&&document.querySelector('#connection').textContent==='Browser offline'"))
        compact_layout(b,800,480)
        with lock:
            offline = False
        wait_for(lambda: a.eval("document.querySelector('#actual').textContent==='72.0°'"))
        wait_for(lambda: b.eval("document.querySelector('#actual').textContent==='72.0°'"))
        assert motion == ["go", "stop", "park"]
        # Refresh both tabs, including language/theme persistence. No motion replay.
        a.call("Page.reload")
        b.call("Page.reload")
        wait_for(lambda: b.eval("document.documentElement.lang==='de'&&document.querySelector('#target')?.textContent==='450°'"))
        wait_for(lambda: a.eval("document.querySelector('#target')?.textContent==='450°'"))
        assert motion == ["go", "stop", "park"]
        # Browser timing is local simulation only.
        elapsed = []
        for _ in range(20):
            start = time.perf_counter()
            with urlopen(Request(url + "api/rotor", headers={"Authorization": AUTH}), timeout=3) as response:
                json.load(response)
            elapsed.append((time.perf_counter() - start) * 1000)
        print(f"PASS browser: dual sessions, manual/compass/favorite selection, German/light persistence, explicit GO/STOP/PARK, stale and reconnect without replay")
        print(f"Loopback simulated GET /api/rotor: median {statistics.median(elapsed):.2f} ms, max {max(elapsed):.2f} ms (20 requests)")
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
