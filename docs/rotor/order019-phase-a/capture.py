"""Capture and verify the isolated Phase A prototype using local, headless Edge.

No device, production server, credentials or command endpoint is contacted.
Run with the existing Python environment containing websocket-client and Pillow.
"""
import base64
import json
import statistics
import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen

import websocket
from PIL import Image


FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[2]
BROWSER = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
SCENARIOS = ("normal", "different", "moving", "reached", "offline", "stale", "missing")


def wait_for(predicate, seconds=15):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(.05)
    raise AssertionError("Timed out waiting for offline browser")


class Tab:
    def __init__(self, devtools, width=800, height=480):
        page = json.load(urlopen(Request(devtools + "/json/new?about:blank", method="PUT")))
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=20, suppress_origin=True)
        self.serial = 0
        self.requests = []
        self.exceptions = []
        self.call("Page.enable")
        self.call("Runtime.enable")
        self.call("Network.enable")
        self.call("Performance.enable")
        self.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height,
                  "deviceScaleFactor": 1, "mobile": False})

    def call(self, method, params=None):
        self.serial += 1
        self.ws.send(json.dumps({"id": self.serial, "method": method, "params": params or {}}))
        while True:
            event = json.loads(self.ws.recv())
            if event.get("method") == "Network.requestWillBeSent":
                self.requests.append(event["params"]["request"]["url"])
            elif event.get("method") == "Runtime.exceptionThrown":
                self.exceptions.append(event["params"]["exceptionDetails"]["text"])
            if event.get("id") == self.serial:
                if "error" in event:
                    raise RuntimeError(event["error"])
                return event.get("result", {})

    def evaluate(self, expression):
        reply = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in reply:
            raise RuntimeError(reply["exceptionDetails"])
        return reply["result"].get("value")

    def navigate(self, name, capture=True):
        url = (FOLDER / "prototype.html").as_uri() + f"?state={name}&capture={int(capture)}"
        started = time.perf_counter()
        self.call("Page.navigate", {"url": url})
        wait_for(lambda: self.evaluate("document.readyState==='complete' && document.querySelectorAll('.favorite').length===10"))
        return (time.perf_counter()-started)*1000

    def capture(self, name):
        response = self.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        path = FOLDER / f"800x480-{name}.png"
        path.write_bytes(base64.b64decode(response["data"]))
        with Image.open(path) as image:
            assert image.size == (800, 480), image.size

    def metrics(self):
        return self.evaluate(r"""(()=>{
          const el=document.documentElement,rect=n=>n.getBoundingClientRect();
          const shown=n=>n.getClientRects().length>0 && getComputedStyle(n).visibility!=='hidden';
          const controls=[...document.querySelectorAll('button,input,select')].filter(shown).map(n=>{
            const r=rect(n),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
            return {id:n.id||n.title||n.textContent,width:r.width,height:r.height,
              onScreen:r.left>=-.01&&r.top>=-.01&&r.right<=innerWidth+.01&&r.bottom<=innerHeight+.01,
              hit:hit===n||n.contains(hit)};
          });
          const texts=[...document.querySelectorAll('.brand,.connection,.simulation,.reading span,.reading strong,.panel-heading,.favorite-title small,.feedback')].filter(shown).map(n=>({text:n.textContent,clipped:n.scrollWidth>n.clientWidth+1&&n.clientWidth>0}));
          const dial=rect(document.querySelector('#compass'));
          const ctm=document.querySelector('#compass').getScreenCTM();
          const panels=[...document.querySelectorAll('.layout,.instrument,.controls-column,.control-panel,.favorites-panel')].map(n=>({name:n.className,width:rect(n).width,height:rect(n).height}));
          const overlaps=[];
          for(const badge of document.querySelectorAll('.instrument-state,.telemetry-state'))for(const label of document.querySelectorAll('.degree,.cardinal')){
            const a=rect(badge),b=rect(label);
            if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5)overlaps.push([badge.textContent,label.textContent]);
          }
          return {viewport:[innerWidth,innerHeight],document:[el.scrollWidth,el.scrollHeight],controls,texts,panels,svg:[dial.width,dial.height],compassDiameter:328*ctm.a,
            actual:document.querySelector('#actual').textContent,target:document.querySelector('#target').textContent,
            needleVisible:document.querySelector('#actualNeedle').style.display!=='none',
            goDisabled:document.querySelector('#go').disabled,parkDisabled:document.querySelector('#park').disabled,stopDisabled:document.querySelector('#stop').disabled,overlaps};
        })()""")

    def close(self):
        self.ws.close()


def check_layout(metrics):
    assert metrics['viewport'] == metrics['document'] == [800, 480], metrics
    assert all(c['onScreen'] and c['hit'] and c['height'] >= 39.9 and c['width'] >= 39.9 for c in metrics['controls']), metrics['controls']
    assert not any(t['clipped'] for t in metrics['texts']), metrics['texts']
    assert not metrics['overlaps'], metrics['overlaps']
    assert 320<=metrics['compassDiameter']<=350, metrics['compassDiameter']
    assert not metrics['stopDisabled']


def main():
    profile=ROOT/'build_rotorknob'/f'order019-edge-{int(time.time())}'
    log=ROOT/'build_rotorknob'/'order019-edge.log'
    tabs=[]
    with log.open('w') as stream:
        process=subprocess.Popen([str(BROWSER),'--headless=new','--disable-gpu','--no-sandbox','--no-first-run',
            '--disable-background-networking','--disable-extensions','--disable-sync','--no-proxy-server',
            '--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows',
            '--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',f'--user-data-dir={profile}',
            'about:blank'],stdout=stream,stderr=stream,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            portfile=profile/'DevToolsActivePort';wait_for(portfile.exists,30)
            devtools='http://127.0.0.1:'+portfile.read_text().splitlines()[0]
            tab=Tab(devtools);tabs.append(tab)
            results={};loads=[]
            for name in SCENARIOS:
                loads.append(tab.navigate(name));metrics=tab.metrics();check_layout(metrics)
                valid=name not in ('offline','stale','missing')
                assert metrics['needleVisible']==valid and (metrics['actual']!='---')==valid
                assert metrics['goDisabled']==metrics['parkDisabled']==(not valid)
                assert tab.evaluate('simCommands.length')==0
                if name=='moving': assert tab.evaluate("document.querySelector('#instrumentState').dataset.kind==='moving'")
                if name=='reached': assert tab.evaluate("document.querySelector('#instrumentState').dataset.kind==='reached'")
                tab.capture(name);results[name]=metrics
                print(f"PASS {name}: {metrics['viewport']}, {len(metrics['controls'])} controls, compass {metrics['compassDiameter']:.1f}px, ACTUAL {metrics['actual']}, TARGET {metrics['target']}",flush=True)
            # A second independent browser tab uses fixtures only. Reconnection,
            # target choice and rendering never enqueue simulated commands.
            other=Tab(devtools);tabs.append(other);other.navigate('different',False)
            other.evaluate("setScenario('offline');document.querySelector('#stop').click();true")
            assert other.evaluate("simCommands.length===0&&messageKey==='notSent'")
            other.evaluate("setScenario('offline');setScenario('different');true")
            assert other.evaluate('simCommands.length')==0
            other.evaluate("document.querySelector('#manualTarget').value='450';document.querySelector('#manual').requestSubmit();true")
            assert other.evaluate('state.target')==450 and other.evaluate('simCommands.length')==0
            other.evaluate("selectTarget(451);true");assert other.evaluate('state.target')==450
            coords=other.evaluate("(()=>{const p=new DOMPoint(366,178).matrixTransform(document.querySelector('#compass').getScreenCTM());return {x:p.x,y:p.y}})()")
            other.call('Input.dispatchMouseEvent', {'type':'mousePressed','button':'left','clickCount':1,**coords})
            other.call('Input.dispatchMouseEvent', {'type':'mouseReleased','button':'left','clickCount':1,**coords})
            assert other.evaluate('state.target')==90 and other.evaluate('simCommands.length')==0
            other.evaluate("document.querySelector('.favorite-select').click();true")
            assert other.evaluate('state.target')==0 and other.evaluate('simCommands.length')==0
            other.evaluate("document.querySelector('#go').click();true")
            wait_for(lambda:other.evaluate('state.moving&&state.position_tenths!==720'))
            other.evaluate("document.querySelector('#stop').click();true")
            assert other.evaluate('!state.moving&&destination===null&&simCommands.length===2')
            other.evaluate("document.querySelector('#park').click();true")
            assert other.evaluate("simCommands[2].action==='park'")
            other.evaluate("document.querySelector('#stop').click();setScenario('stale');true")
            assert other.evaluate("document.querySelector('#go').disabled&&document.querySelector('#park').disabled&&!document.querySelector('#stop').disabled")
            other.navigate('different');assert other.evaluate('simCommands.length')==0
            other.evaluate("document.querySelectorAll('.favorite-edit')[9].click();true")
            check_layout(other.metrics())
            other.evaluate("document.querySelector('#favName').value='Long Favorite Name 30 Bytes';document.querySelector('#favTarget').value='450';document.querySelector('#editor').requestSubmit();true")
            assert other.evaluate("favorites[9].target===450&&favorites[9].name.length>20&&simCommands.length===0")
            check_layout(other.metrics())
            other.evaluate("document.querySelectorAll('.favorite-edit')[9].click();document.querySelector('#delete').click();true")
            assert other.evaluate("favorites[9].name===''&&simCommands.length===0")
            other.evaluate("document.querySelector('#settings').click();true")
            assert other.evaluate("document.querySelector('#settingsDialog').open")
            other.evaluate("document.querySelector('#language').value='en';document.querySelector('#language').dispatchEvent(new Event('change'));document.querySelector('#closeSettings').click();true")
            check_layout(other.metrics())
            # Confirm the existing wider/portrait usage remains navigable.
            wide=Tab(devtools,1024,600);tabs.append(wide);wide.navigate('different')
            assert wide.evaluate("document.documentElement.scrollWidth===1024&&document.documentElement.scrollHeight===600&&document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
            mobile=Tab(devtools,390,844);tabs.append(mobile);mobile.navigate('different')
            assert mobile.evaluate("document.documentElement.scrollWidth<=390&&document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
            mobile.evaluate('scrollTo(0,document.documentElement.scrollHeight);true')
            assert mobile.evaluate("document.querySelector('#stop').getBoundingClientRect().top>=0&&document.querySelector('#stop').getBoundingClientRect().bottom<=innerHeight")
            print('PASS 1024x600 and 390x844 responsive layout, STOP accessible in portrait before and after scrolling')
            tab.call('Page.bringToFront')
            for _ in range(5): loads.append(tab.navigate('different'))
            before={v['name']:v['value'] for v in tab.call('Performance.getMetrics')['metrics']}
            render_ms=tab.evaluate("(()=>{const t=performance.now();for(let i=0;i<100;i++)render();return performance.now()-t})()")
            performance_metrics={v['name']:v['value'] for v in tab.call('Performance.getMetrics')['metrics']}
            task_ms=(performance_metrics.get('TaskDuration',0)-before.get('TaskDuration',0))*1000
            for item in tabs:
                assert not item.exceptions,item.exceptions
                assert not [url for url in item.requests if not url.startswith(('file:','about:','data:'))],item.requests
            print('PASS local target/favorites, editor, explicit simulated GO/STOP/PARK, two independent tabs, no replay, no HTTP/network requests')
            print(f"Local load median {statistics.median(loads):.1f} ms; 100 render updates {render_ms:.1f} ms; renderer task {task_ms:.1f} ms; browser JS heap {performance_metrics.get('JSHeapUsedSize',0):.0f} bytes")
            (FOLDER/'verification.json').write_text(json.dumps({'scenarios':results,'load_median_ms':statistics.median(loads),'render_100_ms':render_ms,'renderer_task_ms':task_ms,'browser_metrics':performance_metrics,'wide_layout':'PASS','portrait_layout':'PASS','network_requests':0,'hardware_tested':False},indent=2),encoding='utf-8')
        finally:
            for tab in tabs:tab.close()
            process.terminate()
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.kill();process.wait(timeout=10)


if __name__=='__main__':
    main()
