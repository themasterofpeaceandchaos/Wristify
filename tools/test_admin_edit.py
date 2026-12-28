import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

can = [x for x in cdp.targets() if x['type'] == 'page']
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Runtime.enable')
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)


def js(x):
    return cdp.js(t, x)


# we may already be on admin (token in localStorage) — open admin fresh
cdp.goto(t, 'http://127.0.0.1:8765/admin/', wait=5)
time.sleep(4)
if js("!document.querySelector('#login').classList.contains('hidden')"):
    js("document.querySelector('#login-pass').value='wristify2026'; document.querySelector('#login-btn').click(); 1")
    time.sleep(4)
print('rows:', js("document.querySelectorAll('#product-rows tr').length"))

# 1. edit product 1 price -> 2699 via modal
js("document.querySelector('[data-edit=\"1\"]').click(); 1")
time.sleep(0.6)
print('modal open:', js("!document.querySelector('#modal').classList.contains('hidden')"), '| title field:', js("document.querySelector('#p-title').value"), '| price field:', js("document.querySelector('#p-price').value"))
js("document.querySelector('#p-price').value='2699'; document.querySelector('#p-save').click(); 1")
time.sleep(5)
print('flash after save:', js("document.querySelector('#flash').textContent"))
print('row1 price cell:', js("[...document.querySelectorAll('#product-rows tr')[0].children].map(td=>td.textContent.trim())[3]"))

# 2. settings: change offer text
js("document.querySelector('.tab[data-tab=\"settings\"]').click(); 1")
time.sleep(0.4)
print('offer field:', js("document.querySelector('#settings-form [data-set=offer_text]').value.slice(0,30)"))
js("document.querySelector('#settings-form [data-set=offer_text]').value='Live from the admin — free gift wrap this week'; document.querySelector('#save-settings').click(); 1")
time.sleep(5)
print('flash:', js("document.querySelector('#flash').textContent"))

# 3. storefront check
cdp.goto(t, 'http://127.0.0.1:8765/', wait=6)
time.sleep(4)
print('store offer:', js("document.querySelector('.wf-offer').textContent"))
print('store price of card 1:', js("document.querySelector('.wf-card .wf-price').textContent"))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/store_after_edit.png', full=False))

# 4. revert via API (from page context, using token)
tok = js("localStorage.getItem('wf_admin_token')")
api = 'https://5fd6525065e76cbb-87-106-179-44.serveousercontent.com/wristify/api.php'
js("""(async () => {
  const api = %s, tok = %s;
  await fetch(api + '?r=admin/settings', {method:'POST', headers:{'Content-Type':'application/json','X-Token':tok}, body: JSON.stringify({settings:{offer_text: 'Buy 2, save 15%% · Free shipping over Rs 5,000 · Gift wrap included on couples sets'}})});
  const d = await (await fetch(api + '?r=admin/data', {headers:{'X-Token':tok}})).json();
  const p = d.products.find(x => x.id === 1);
  const r = await fetch(api + '?r=admin/product', {method:'POST', headers:{'Content-Type':'application/json','X-Token':tok}, body: JSON.stringify(Object.assign({}, p, {price: 249900}))});
  return 'reverted ' + (await r.text());
})()""" % (json.dumps(api), json.dumps(tok)))
time.sleep(3)
print('revert:', js("'done'"))
