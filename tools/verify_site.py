import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

URL = 'https://zpgfzi-sd.myshopify.com/?key=e186d20a6fbf5cdd192d7c7a4e7eccb763616e6c29c86519122a4d441720fb93&_fd=0&_sc=1'
can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)
cdp.goto(t, URL, wait=6)
time.sleep(3)
cdp.js(t, "localStorage.removeItem('wf_cart_v1')")
cdp.goto(t, URL, wait=5)
time.sleep(3)
print('title:', cdp.js(t, 'document.title'))
print('cards:', json.loads(cdp.js(t, "JSON.stringify([...document.querySelectorAll('.wf-title')].map(e=>e.textContent.trim()))")))
# add now (offers alignment) - measure offer line heights and button offsets
print('offerline heights:', cdp.js(t, "JSON.stringify([...document.querySelectorAll('.wf-offerline')].map(e=>e.getBoundingClientRect().height))"))
print('overlay display (closed):', cdp.js(t, "getComputedStyle(document.querySelector('.wf-overlay')).display"))
cdp.js(t, "(() => { document.querySelectorAll('.wf-card').forEach(c => { if (c.innerText.includes('Onyx Anchor') || c.innerText.includes('Duo Lock Pair')) c.querySelector('.wf-add').click(); }); document.querySelector('.wf-cartbtn').click(); return 1; })()")
time.sleep(1.5)
print('overlay:', cdp.js(t, "(() => { const o=document.querySelector('.wf-overlay'); const cs=getComputedStyle(o); const r=o.getBoundingClientRect(); return JSON.stringify({disp:cs.display, op:cs.opacity, w:r.width, h:r.height}); })()"))
print('summary:', cdp.js(t, "JSON.stringify({sub: document.querySelector('[data-sum=sub]').textContent, disc: document.querySelector('[data-sum=disc]').textContent, total: document.querySelector('[data-sum=total]').textContent})"))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/drawer_v3.png', full=False))
