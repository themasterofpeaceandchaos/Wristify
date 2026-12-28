import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

PREVIEW = 'https://zpgfzi-sd.myshopify.com/?_ab=0&_fd=0&_sc=1&key=e186d20a6fbf5cdd192d7c7a4e7eccb763616e6c29c86519122a4d441720fb93&preview_theme_id=192250904819'
can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])

t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
cdp.js(t, "localStorage.removeItem('wf_cart_v1')")
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
print('preview bar elements:', cdp.js(t, "JSON.stringify([...document.querySelectorAll('iframe,div')].filter(e=>/preview/i.test(e.id||'')||/preview/i.test(e.className||'')).map(e=>e.tagName+'#'+e.id).slice(0,6))"))
# hide preview bar for clean captures
cdp.js(t, "(() => { const s=document.createElement('style'); s.id='wf-hide-preview'; s.textContent='#preview-bar-iframe,#preview-bar-container,#shopify-preview-bar,div[id*=preview-bar],iframe[id*=preview-bar]{display:none!important}'; document.head.appendChild(s); return 1; })()")
print('after hide, body has Hide bar:', 'Hide bar' in cdp.js(t, "document.body.innerText"))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/site_clean_desktop.png', full=True))
print('size:', cdp.js(t, "innerWidth + 'x' + document.documentElement.scrollHeight"))
