import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

VP = None
can = [x for x in cdp.targets() if x['type'] == 'page']
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Runtime.enable'); t.send('Log.enable')
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)

# ---- storefront
cdp.goto(t, 'http://127.0.0.1:8765/', wait=6)
time.sleep(4)
errs = [e.get('params') for e in t.events if e.get('method') == 'Runtime.exceptionThrown']
print('store title:', cdp.js(t, 'document.title'))
print('api base:', cdp.js(t, 'window.WF_API_BASE || ""'))
print('cards:', cdp.js(t, "document.querySelectorAll('.wf-card').length"), 'prices sample:', cdp.js(t, "JSON.stringify([...document.querySelectorAll('.wf-price')].slice(0,3).map(e=>e.textContent))"))
print('offer:', cdp.js(t, "document.querySelector('.wf-offer').textContent.slice(0,40)"))
print('errors:', len(errs), str(errs[:1])[:200])

# ---- admin
cdp.goto(t, 'http://127.0.0.1:8765/admin/', wait=5)
time.sleep(2)
print('admin login visible:', cdp.js(t, "!document.querySelector('#login').classList.contains('hidden')"))
cdp.js(t, "document.querySelector('#login-pass').value='wristify2026'; document.querySelector('#login-btn').click(); 1")
time.sleep(6)
print('app visible:', cdp.js(t, "!document.querySelector('#app').classList.contains('hidden')"))
print('product rows:', cdp.js(t, "document.querySelectorAll('#product-rows tr').length"))
print('settings fields:', cdp.js(t, "document.querySelectorAll('#settings-form [data-set]').length"))
print('orders rows:', cdp.js(t, "document.querySelectorAll('#order-rows tr').length"))
print('flash:', cdp.js(t, "document.querySelector('#flash').textContent"))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/admin_products.png', full=False))
