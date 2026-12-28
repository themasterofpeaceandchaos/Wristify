import sys, time, json
sys.path.insert(0, '/home/scatiux/Projs/Wristify/tools')
import cdp

can = [x for x in cdp.targets() if x['type'] == 'page']
t = cdp.Tab(can[0]['webSocketDebuggerUrl'], can[0]['id'])
t.send('Runtime.enable'); t.send('Log.enable')
t.send('Emulation.setDeviceMetricsOverride', width=1440, height=900, deviceScaleFactor=1, mobile=False)


def js(x):
    return cdp.js(t, x)


# live storefront
cdp.goto(t, 'https://themasterofpeaceandchaos.github.io/Wristify/', wait=8)
time.sleep(5)
print('title:', js('document.title'))
print('cards:', js("document.querySelectorAll('.wf-card').length"),
      '| images ok:', js("Array.from(document.querySelectorAll('.wf-card img')).filter(i=>i.complete&&i.naturalWidth>0).length"))
print('offer:', js("document.querySelector('.wf-offer').textContent.slice(0,44)"))
errs = [e.get('params') for e in t.events if e.get('method') == 'Runtime.exceptionThrown']
print('js errors:', len(errs))

# live admin
cdp.goto(t, 'https://themasterofpeaceandchaos.github.io/Wristify/admin/', wait=8)
time.sleep(4)
if js("!document.querySelector('#login').classList.contains('hidden')"):
    js("document.querySelector('#login-pass').value='wristify2026'; document.querySelector('#login-btn').click(); 1")
    time.sleep(6)
print('admin app visible:', js("!document.querySelector('#app').classList.contains('hidden')"),
      '| rows:', js("document.querySelectorAll('#product-rows tr').length"),
      '| settings fields:', js("document.querySelectorAll('#settings-form [data-set]').length"))
print('api label:', js("document.querySelector('#api-label').textContent"))
print('flash:', js("document.querySelector('#flash').textContent"))
print(cdp.shot(t, '/home/scatiux/Projs/Wristify/logs/live_admin.png', full=False))
