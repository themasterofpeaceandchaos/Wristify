import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

can = [x for x in cdp.targets() if x['type'] == 'page' and 'zpgfzi-sd.myshopify.com' in x['url']]
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])

print('items', cdp.js(t, "document.querySelectorAll('.wf-item').length"))
cdp.js(t, "document.querySelector('.wf-place').click()")
time.sleep(0.5)
print('errors after empty submit:', cdp.js(t, "document.querySelectorAll('.wf-field.is-err').length"))

vals = {'wf-f-name': 'Ayesha Khan', 'wf-f-phone': '+92 300 1234567', 'wf-f-email': 'ayesha@example.com',
        'wf-f-city': 'Lahore', 'wf-f-addr': 'House 12, Street 5, Gulberg', 'wf-f-postal': '54000'}
cdp.js(t, "(() => { const v=" + json.dumps(vals) + "; for (const k in v) { const el=document.getElementById(k); const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; setter.call(el, v[k]); el.dispatchEvent(new Event('input',{bubbles:true})); } return 1; })()")
time.sleep(0.5)
cdp.js(t, "(() => { const pays=[...document.querySelectorAll('.wf-pay')]; pays[1].querySelector('.wf-payhead').click(); return 1; })()")
time.sleep(0.4)
print('pay selected:', cdp.js(t, "[...document.querySelectorAll('.wf-pay')].map(p=>p.classList.contains('is-on')).join(',')"))

cdp.js(t, "document.querySelector('.wf-place').click()")
time.sleep(0.8)
print('done state:', cdp.js(t, "document.querySelector('.wf-drawer').classList.contains('is-done')"),
      '|', cdp.js(t, "document.getElementById('wf-oid').textContent + ' || ' + document.getElementById('wf-oconf').textContent"))
print('count after:', cdp.js(t, "document.querySelector('.wf-count').textContent"))

cdp.js(t, "document.querySelector('.wf-done .wf-keep').click()")
time.sleep(0.8)
print('drawer open after keep:', cdp.js(t, "document.querySelector('.wf-drawer').classList.contains('is-on')"),
      '| done cls:', cdp.js(t, "document.querySelector('.wf-drawer').classList.contains('is-done')"))
print('empty-state text:', cdp.js(t, "document.querySelector('.wf-items').innerText.replace(/\\n/g,' / ')")[:120])
