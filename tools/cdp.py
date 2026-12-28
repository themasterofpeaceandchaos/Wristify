"""Tiny CDP driver for the Wristify headed Chrome (port 9333).

Usage from a script:
    import sys; sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
    import cdp
    tab = cdp.tab()           # first page target
    cdp.goto(tab, 'https://...')
    print(cdp.js(tab, 'document.title'))
    cdp.shot(tab, '/tmp/x.png')
"""
import json, time, base64, os
import requests
from websockets.sync.client import connect

PORT = int(os.environ.get("CDP_PORT", "9333"))


class Tab:
    def __init__(self, ws_url, target_id, info=None):
        self.ws = connect(ws_url, max_size=None, open_timeout=20)
        self.id = target_id
        self.info = info or {}
        self._n = 0
        self.events = []

    def send(self, method, **params):
        self._n += 1
        mid = self._n
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        deadline = time.time() + 60
        while time.time() < deadline:
            msg = json.loads(self.ws.recv(timeout=60))
            if msg.get("id") != mid:
                self.events.append(msg)
                continue
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})
        raise TimeoutError(method)

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def targets():
    return requests.get(f"http://127.0.0.1:{PORT}/json/list", timeout=10).json()


def tab(match=None):
    """Return a Tab for the first page target (or one whose url contains `match`)."""
    for t in targets():
        if t.get("type") != "page":
            continue
        if match and match not in t.get("url", ""):
            continue
        return Tab(t["webSocketDebuggerUrl"], t["id"], t)
    raise RuntimeError("no page target")


def tab_all():
    return [Tab(t["webSocketDebuggerUrl"], t["id"], t) for t in targets() if t.get("type") == "page"]


def js(t, expr):
    r = t.send("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
    if "exceptionDetails" in r:
        raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
    return r.get("result", {}).get("value")


def goto(t, url, wait=2.0):
    t.send("Page.enable")
    t.send("Page.navigate", url=url)
    deadline = time.time() + 45
    while time.time() < deadline:
        time.sleep(0.7)
        try:
            if js(t, "document.readyState") == "complete":
                break
        except Exception:
            pass
    time.sleep(wait)


def shot(t, path, full=True, width=None):
    """Screenshot current tab. width => emulate that CSS width at 2x DPR first."""
    if width:
        t.send("Emulation.setDeviceMetricsOverride", width=width, height=900, deviceScaleFactor=2, mobile=width < 600)
        time.sleep(0.6)
    kw = {"format": "png", "fromSurface": True}
    if full:
        m = t.send("Page.getLayoutMetrics")
        cs = m.get("cssContentSize") or m.get("contentSize")
        kw["captureBeyondViewport"] = True
        kw["clip"] = {"x": 0, "y": 0, "width": cs["width"], "height": max(cs["height"], 100), "scale": 1}
    r = t.send("Page.captureScreenshot", **kw)
    open(path, "wb").write(base64.b64decode(r["data"]))
    return path


def click(t, x, y):
    for typ in ("mousePressed", "mouseReleased"):
        t.send("Input.dispatchMouseEvent", type=typ, x=x, y=y, button="left", clickCount=1)


def click_el(t, selector, nth=0):
    r = js(t, f"""(() => {{ const els=[...document.querySelectorAll({json.dumps(selector)})];
        const e=els[{nth}]; if(!e) return null; e.scrollIntoView({{block:'center'}});
        const r=e.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2]; }})()""")
    if not r:
        raise RuntimeError(f"selector not found: {selector} [{nth}]")
    time.sleep(0.3)
    click(t, r[0], r[1])


def type_text(t, text, clear=False, selector=None):
    if selector:
        click_el(t, selector)
        time.sleep(0.2)
    if clear:
        t.send("Input.dispatchKeyEvent", type="keyDown", key="a", code="KeyA", modifiers=2, windowsVirtualKeyCode=65)
        t.send("Input.dispatchKeyEvent", type="keyUp", key="a", code="KeyA", modifiers=2, windowsVirtualKeyCode=65)
    t.send("Input.insertText", text=text)


def key(t, key, code=None, vk=None, modifiers=0):
    code = code or key
    vk = vk or (ord(key.upper()) if len(key) == 1 else {"Enter": 13, "Escape": 27, "Tab": 9, "Backspace": 8, "ArrowDown": 40, "ArrowUp": 38}.get(key, 0))
    t.send("Input.dispatchKeyEvent", type="keyDown", key=key, code=code, modifiers=modifiers, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk)
    t.send("Input.dispatchKeyEvent", type="keyUp", key=key, code=code, modifiers=modifiers, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk)


def text(t):
    return js(t, "document.body ? document.body.innerText : ''")
