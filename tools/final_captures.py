import sys, time, json, os
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

PREVIEW = 'https://zpgfzi-sd.myshopify.com/?_ab=0&_fd=0&_sc=1&key=e186d20a6fbf5cdd192d7c7a4e7eccb763616e6c29c86519122a4d441720fb93&preview_theme_id=192251527411'
OUT = '/home/scatiux/Projs/Wristify/screenshots'
os.makedirs(OUT, exist_ok=True)

can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])

HIDE_PBAR = "(() => { let s=document.getElementById('wf-hide-preview'); if(!s){ s=document.createElement('style'); s.id='wf-hide-preview'; s.textContent='#PBarNextFrame{display:none!important}'; document.head.appendChild(s);} return 1; })()"
FILL = """(() => {
  const v = {'wf-f-name':'Ayesha Khan','wf-f-phone':'+92 300 1234567','wf-f-email':'ayesha@example.com','wf-f-city':'Lahore','wf-f-addr':'House 12, Street 5, Gulberg','wf-f-postal':'54000',
             'wf-p-num':'4242 4242 4242 4242','wf-p-name':'AYESHA KHAN','wf-p-exp':'08/28','wf-p-cvv':'123'};
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  for (const k in v) { const el = document.getElementById(k); if (el) { set.call(el, v[k]); el.dispatchEvent(new Event('input', {bubbles:true})); } }
  return 1;
})()"""


def shot(path, full=True):
    p = cdp.shot(t, path, full=full)
    print('shot', path)
    return p


# ---------- DESKTOP ----------
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=2, mobile=False)
cdp.goto(t, PREVIEW, wait=6)
time.sleep(2)
cdp.js(t, "(() => { localStorage.removeItem('wf_cart_v1'); return 1; })()")
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
cdp.js(t, HIDE_PBAR)
time.sleep(0.5)

# 01 desktop home (empty cart)
shot(OUT + '/01-desktop-home.png', full=True)

# 02 added state: click Onyx Anchor then screenshot quickly
cdp.js(t, "(() => { const c=[...document.querySelectorAll('.wf-card')].find(x=>x.innerText.includes('Onyx Anchor')); c.querySelector('.wf-add').click(); window.scrollTo(0, 300); return 1; })()")
time.sleep(0.35)
shot(OUT + '/02-desktop-added.png', full=False)
time.sleep(2.2)

# add Duo Lock Pair, open drawer, fill forms
cdp.js(t, "(() => { const c=[...document.querySelectorAll('.wf-card')].find(x=>x.innerText.includes('Duo Lock Pair')); c.querySelector('.wf-add').click(); window.scrollTo(0, 0); return 1; })()")
time.sleep(1.0)
cdp.js(t, "document.querySelector('.wf-cartbtn').click()")
time.sleep(1.2)
cdp.js(t, FILL)
time.sleep(0.8)
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=1500, deviceScaleFactor=2, mobile=False)
time.sleep(1.2)
shot(OUT + '/03-desktop-cart-drawer.png', full=False)

# 04 order placed
cdp.js(t, "document.querySelector('.wf-place').click()")
time.sleep(1.2)
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=2, mobile=False)
time.sleep(1.0)
shot(OUT + '/04-desktop-order-placed.png', full=False)

# ---------- MOBILE ----------
t.send('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2, mobile=True)
cdp.goto(t, PREVIEW, wait=6)
time.sleep(2)
cdp.js(t, "(() => { localStorage.removeItem('wf_cart_v1'); return 1; })()")
cdp.goto(t, PREVIEW, wait=6)
time.sleep(3)
cdp.js(t, HIDE_PBAR)
cdp.js(t, "(() => { const s=document.createElement('style'); s.id='wf-hide-bar'; s.textContent='.wf-bar{display:none!important}'; document.head.appendChild(s); return 1; })()")
time.sleep(0.5)
shot(OUT + '/05-mobile-home.png', full=True)

# 06 mobile sticky bar after scroll
cdp.js(t, "(() => { const s=document.getElementById('wf-hide-bar'); if(s) s.remove(); window.scrollTo(0, 420); return 1; })()")
time.sleep(1.0)
shot(OUT + '/06-mobile-sticky-bar.png', full=False)

# 07 mobile drawer
cdp.js(t, "(() => { document.querySelectorAll('.wf-card').forEach(c => { if (c.innerText.includes('Onyx Anchor') || c.innerText.includes('Duo Lock Pair')) c.querySelector('.wf-add').click(); }); window.scrollTo(0,0); return 1; })()")
time.sleep(1.0)
cdp.js(t, "document.querySelector('.wf-cartbtn').click()")
time.sleep(1.2)
cdp.js(t, FILL)
time.sleep(0.6)
shot(OUT + '/07-mobile-cart-drawer.png', full=False)

# 08 mobile drawer scrolled to payment/summary
cdp.js(t, "(() => { const d=document.querySelector('.wf-dbody'); d.scrollTop = d.scrollHeight; return 1; })()")
time.sleep(0.8)
shot(OUT + '/08-mobile-cart-payment.png', full=False)

print('done')
