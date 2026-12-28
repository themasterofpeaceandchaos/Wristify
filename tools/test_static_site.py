import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/'
can = [x for x in cdp.targets() if x['type'] == 'page']
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Runtime.enable'); t.send('Log.enable')
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)
cdp.goto(t, URL, wait=5)
time.sleep(3)
print('title:', cdp.js(t, 'document.title'))
errs = [e for e in t.events if e.get('method') in ('Runtime.exceptionThrown', 'Log.entryAdded')]
for e in errs[:8]:
    print('ERR', json.dumps(e.get('params'))[:240])
print('cards:', cdp.js(t, "document.querySelectorAll('.wf-card').length"), 'imgs loaded:', cdp.js(t, "Array.from(document.querySelectorAll('.wf-card img')).filter(i=>i.complete && i.naturalWidth>0).length"))
print('first prices:', cdp.js(t, "JSON.stringify([...document.querySelectorAll('.wf-price')].map(e=>e.textContent))"))
print('fonts:', cdp.js(t, "getComputedStyle(document.querySelector('.wf-title')).fontFamily.slice(0,40)"))
# interaction: add 2 items, open cart
cdp.js(t, "(() => { localStorage.removeItem('wf_cart_v1'); return 1; })()")
cdp.goto(t, URL, wait=4)
time.sleep(2)
cdp.js(t, "(() => { document.querySelectorAll('.wf-card').forEach(c => { if (c.innerText.includes('Onyx Anchor') || c.innerText.includes('Duo Lock Pair')) c.querySelector('.wf-add').click(); }); return 1; })()")
time.sleep(1.5)
print('badge:', cdp.js(t, "document.querySelector('.wf-count').textContent"))
cdp.js(t, "document.querySelector('.wf-cartbtn').click()")
time.sleep(1.2)
print('summary:', cdp.js(t, "JSON.stringify({sub: document.querySelector('[data-sum=sub]').textContent, disc: document.querySelector('[data-sum=disc]').textContent, total: document.querySelector('[data-sum=total]').textContent, items: document.querySelectorAll('.wf-item').length, overlay: getComputedStyle(document.querySelector('.wf-overlay')).display})"))
cdp.js(t, "(() => { const d=document.querySelector('.wf-drawer'); d.classList.remove('is-on'); return 1; })()")
time.sleep(0.6)
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/static_site.png', full=False))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/static_site_full.png', full=True))
