import sys, time
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

PREVIEW = 'https://zpgfzi-sd.myshopify.com/?_ab=0&_fd=0&_sc=1&key=e186d20a6fbf5cdd192d7c7a4e7eccb763616e6c29c86519122a4d441720fb93&preview_theme_id=192251527411'
OUT = '/home/scatiux/Projs/Wristify/screenshots'
can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2, mobile=True)
HIDE_PBAR = "(() => { let s=document.getElementById('wf-hide-preview'); if(!s){ s=document.createElement('style'); s.id='wf-hide-preview'; s.textContent='#PBarNextFrame{display:none!important}'; document.head.appendChild(s);} return 1; })()"

cdp.goto(t, PREVIEW, wait=6)
time.sleep(2)
cdp.js(t, "(() => { localStorage.removeItem('wf_cart_v1'); return 1; })()")
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
cdp.js(t, HIDE_PBAR)
cdp.js(t, "(() => { const s=document.createElement('style'); s.id='wf-hide-bar'; s.textContent='.wf-bar{display:none!important}'; document.head.appendChild(s); return 1; })()")
time.sleep(0.5)
print('05:', cdp.shot(t, OUT + '/05-mobile-home.png', full=True))

# populate cart (2 items), show sticky bar, scroll
cdp.js(t, "(() => { document.querySelectorAll('.wf-card').forEach(c => { if (c.innerText.includes('Onyx Anchor') || c.innerText.includes('Duo Lock Pair')) c.querySelector('.wf-add').click(); }); return 1; })()")
time.sleep(1.6)
cdp.js(t, "(() => { const s=document.getElementById('wf-hide-bar'); if(s) s.remove(); window.scrollTo(0, 520); return 1; })()")
time.sleep(1.2)
print('bar text:', cdp.js(t, "document.querySelector('.wf-bar').innerText.replace(/\\n/g,' | ')"))
print('06:', cdp.shot(t, OUT + '/06-mobile-sticky-bar.png', full=False))
