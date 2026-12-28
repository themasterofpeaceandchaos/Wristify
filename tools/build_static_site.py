#!/usr/bin/env python3
"""Build the static Wristify storefront for GitHub Pages.

Reads nothing at runtime: writes index.html, assets/wristify.css, assets/wristify.js,
images/<handle>.jpg into the repo root, plus .nojekyll.
"""
import os, shutil, html, json

ROOT = '/home/scatiux/Projs/Wristify'
API_BASE = 'https://5fd6525065e76cbb-87-106-179-44.serveousercontent.com/wristify/'
THEME = ROOT + '/theme/wristify'
IMGS = ROOT + '/products/img'

PRODUCTS = [
    dict(id=1, handle='onyx-anchor', title='Onyx Anchor', price=249900, compare=0, cat='solo', meta='Solo · Boys',
         detail='Black onyx, 8mm, steel accent bead.', badge=('NEW', 'is-sage'), offer=''),
    dict(id=2, handle='carbon-weave', title='Carbon Weave', price=189900, compare=0, cat='solo', meta='Solo · Boys',
         detail='Braided leather cord, adjustable.', badge=('', ''), offer='Buy 2, save 15%'),
    dict(id=3, handle='luna-chain', title='Luna Chain', price=219900, compare=0, cat='solo', meta='Solo · Girls',
         detail='Slim gold-tone chain, 18cm.', badge=('', ''), offer=''),
    dict(id=4, handle='petal-pearl', title='Petal Pearl', price=289900, compare=0, cat='solo', meta='Solo · Girls',
         detail='Freshwater pearl accents on a soft cord.', badge=('NEW', 'is-sage'), offer=''),
    dict(id=5, handle='duo-lock-pair', title='Duo Lock Pair', price=449900, compare=560000, cat='couples', meta='Couples',
         detail='Matching pair, magnetic clasp.', badge=('−20%', ''), offer='pair'),
    dict(id=6, handle='twin-thread-pair', title='Twin Thread Pair', price=389900, compare=0, cat='couples', meta='Couples',
         detail='Two woven cords, his and hers.', badge=('', ''), offer=''),
    dict(id=7, handle='crew-pack-3', title='Crew Pack · 3', price=529900, compare=0, cat='friends', meta='Friends',
         detail='Three beaded bracelets, mixed colours.', badge=('PACK OF 3', 'is-sage'), offer=''),
    dict(id=8, handle='squad-set-5', title='Squad Set · 5', price=779900, compare=0, cat='friends', meta='Friends',
         detail='Five woven bands, one for each.', badge=('PACK OF 5', 'is-sage'), offer=''),
]
# fix price for Squad Set: Rs 7,999
PRODUCTS[7]['price'] = 799900

CONFIG = {
    "freeShip": 500000, "shipCost": 25000, "promo": "COUPLES20", "ctaAdded": "Added ✓",
    "emptyTitle": "Your wrist stack is empty.", "emptyText": "Pick a bracelet or two to get started.",
    "browse": "Browse bracelets", "loadEnd": "That's all {count} for now", "orderPrefix": "WR-2026-",
}

BEAD = '<svg viewBox="0 0 24 16" fill="currentColor" aria-hidden="true"><circle cx="4" cy="8" r="2.6"/><circle cx="12" cy="8" r="3"/><circle cx="20" cy="8" r="2.6"/></svg>'
SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>'
USER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4.5 20c1.6-3.4 4.2-5 7.5-5s5.9 1.6 7.5 5"/></svg>'
BAG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 7.5h12l1 12.5H5L6 7.5Z"/><path d="M9 7.5V5.5a3 3 0 0 1 6 0v2"/></svg>'
HEART = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-9.4A3.9 3.9 0 0 1 12 7.4a3.9 3.9 0 0 1 7 3.2C19 15.6 12 20 12 20Z"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13"/><path d="m12 5 7 7-7 7"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'


def card(p):
    e = html.escape
    badge_html = ''
    if p['badge'][0]:
        cls = ('wf-badge ' + p['badge'][1]).strip()
        badge_html = f'<span class="{cls}">{p["badge"][0]}</span>'
    was = ''
    if p['compare'] > p['price']:
        was = f'<s class="wf-was" data-money="{p["compare"]}"></s>'
    if p['offer'] == 'pair':
        offer = f'<span data-pair data-money="{p["price"]}"></span>'
    elif p['offer']:
        offer = p['offer']
    else:
        offer = ''
    gift = '1' if p['cat'] in ('couples', 'friends') else '0'
    return f'''        <div class="wf-card" data-id="{p['id']}" data-cat="{p['cat']}" data-gift="{gift}" data-price="{p['price']}" data-new="{'1' if 'NEW' in p['badge'][0] else '0'}" data-order="{p['id']}" data-avail="1">
          <div class="wf-media">
            <img src="images/{p['handle']}.jpg" width="500" height="625" alt="{e(p['title'])} bracelet" loading="lazy">
            {badge_html}
            <button type="button" class="wf-heart" aria-label="Save {e(p['title'])}" aria-pressed="false">{HEART}</button>
          </div>
          <div class="wf-body">
            <h3 class="wf-title">{e(p['title'])}</h3>
            <div class="wf-cat">{e(p['meta'])}</div>
            <p class="wf-detail">{e(p['detail'])}</p>
            <div class="wf-prices">
              <span class="wf-price" data-money="{p['price']}"></span>
              {was}
            </div>
            <div class="wf-offerline">{offer}</div>
            <button type="button" class="wf-add" aria-label="Add {e(p['title'])} to cart">Add to cart</button>
          </div>
        </div>'''


cards = '\n'.join(card(p) for p in PRODUCTS)
js_products = [
    {k: p[k] for k in ('id', 'title', 'price', 'compare', 'cat', 'meta')} | {'img': f"images/{p['handle']}.jpg"}
    for p in PRODUCTS
]

HTML = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Wristify — bracelets for solo, couples and friends</title>
  <meta name="description" content="Wristify — a bracelet store: solo bracelets, couples pairs and friends packs. Demo storefront (university project).">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231B1614'/%3E%3Ccircle cx='9' cy='16' r='3' fill='%23FAF6F0'/%3E%3Ccircle cx='16' cy='16' r='3.6' fill='%23A4552A'/%3E%3Ccircle cx='23' cy='16' r='3' fill='%23FAF6F0'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="assets/wristify.css">
  <style>body {{ margin: 0; }}</style>
</head>
<body>
<div class="wf">
  <header class="wf-header">
    <div class="wf-header-in">
      <a class="wf-brand" href="#" aria-label="Wristify home">
        {BEAD}
        Wristify
      </a>
      <nav class="wf-nav" aria-label="Categories">
        <button type="button" class="wf-navbtn is-on" data-filter="all">Shop All</button>
        <button type="button" class="wf-navbtn" data-filter="solo">Solo</button>
        <button type="button" class="wf-navbtn" data-filter="couples">Couples</button>
        <button type="button" class="wf-navbtn" data-filter="friends">Friends</button>
        <button type="button" class="wf-navbtn" data-filter="gift">Gifting</button>
      </nav>
      <div class="wf-tools">
        <span class="wf-icon" aria-hidden="true">{SEARCH}</span>
        <span class="wf-icon" aria-hidden="true">{USER}</span>
        <button type="button" class="wf-cartbtn" aria-label="Open cart">
          {BAG}
          <span class="wf-carttxt">Cart</span>
          <span class="wf-count" aria-live="polite">0</span>
        </button>
      </div>
    </div>
  </header>

  <div class="wf-offer">Buy 2, save 15% &nbsp;·&nbsp; Free shipping over Rs 5,000 &nbsp;·&nbsp; Gift wrap included on couples sets</div>

  <main class="wf-main" id="MainContent">
    <section class="wf-intro">
      <div>
        <h1>Wristify</h1>
        <p>Bracelets for solo, couples and crews.</p>
      </div>
      <div class="wf-controls">
        <div class="wf-sort">
          <label class="wf-sr" for="wf-sort">Sort products</label>
          <select id="wf-sort">
            <option value="featured">Sort: Featured</option>
            <option value="price-asc">Price: Low to high</option>
            <option value="price-desc">Price: High to low</option>
            <option value="new">Newest</option>
          </select>
        </div>
        <button type="button" class="wf-chip" data-chip="under3k">Under Rs 3,000</button>
        <button type="button" class="wf-chip" data-chip="instock">In stock</button>
      </div>
    </section>

    <div class="wf-tabs" role="tablist" aria-label="Filter by category">
      <button type="button" class="wf-tab is-on" role="tab" data-filter="all">All <span>8</span></button>
      <button type="button" class="wf-tab" role="tab" data-filter="solo">Solo <span>4</span></button>
      <button type="button" class="wf-tab" role="tab" data-filter="couples">Couples <span>2</span></button>
      <button type="button" class="wf-tab" role="tab" data-filter="friends">Friends <span>2</span></button>
    </div>

    <div class="wf-grid">
{cards}
    </div>

    <div class="wf-empty">
      <h2>Nothing on this wrist yet.</h2>
      <p>Try another category or clear the filters.</p>
      <button type="button" class="wf-keep" data-filter="all">Show all bracelets</button>
    </div>

    <button type="button" class="wf-load">Load more</button>
  </main>

  <footer class="wf-footer">
    <div class="wf-footer-in">
      <div>
        <a class="wf-brand" href="#">
          {BEAD}
          Wristify
        </a>
        <p>Bracelets for solo, couples and crews. Made to be worn, gifted and shared.</p>
      </div>
      <div>
        <h3>Shop</h3>
        <ul>
          <li><a href="#solo" data-filter="solo">Solo</a></li>
          <li><a href="#couples" data-filter="couples">Couples</a></li>
          <li><a href="#friends" data-filter="friends">Friends</a></li>
          <li><a href="#gift" data-filter="gift">Gifting</a></li>
        </ul>
      </div>
      <div>
        <h3>Help</h3>
        <ul>
          <li><a href="#shipping">Shipping</a></li>
          <li><a href="#returns">Returns</a></li>
          <li><a href="#care">Care guide</a></li>
          <li><a href="#contact">Contact</a></li>
        </ul>
      </div>
      <div>
        <h3>About</h3>
        <ul>
          <li><a href="#story">Our story</a></li>
          <li><a href="#sizing">Sizing</a></li>
          <li><a href="#faq">FAQ</a></li>
        </ul>
      </div>
    </div>
    <div class="wf-copy">© 2026 Wristify. Demo storefront for a university project.</div>
  </footer>

  <div class="wf-bar" aria-hidden="true">
    <b class="wf-barcount">Cart (0)</b>
    <span class="wf-bartotal"><b>Rs 0</b>
      {ARROW}
    </span>
  </div>

  <div class="wf-overlay" aria-hidden="true"></div>

  <aside class="wf-drawer" role="dialog" aria-modal="true" aria-label="Your wrist stack" aria-hidden="true">
    <div class="wf-dhead">
      <h2>Your wrist stack</h2>
      <button type="button" class="wf-close" aria-label="Close cart">{CLOSE}</button>
    </div>

    <div class="wf-dbody">
      <div class="wf-items"></div>

      <div class="wf-progress">
        <i><b style="width:0%"></b></i>
        <div class="wf-ptext">Free shipping over Rs 5000</div>
      </div>

      <div class="wf-promo" hidden>
        COUPLES20 · −20%
        <button type="button" data-act="promo-x" aria-label="Promo applied">×</button>
      </div>

      <h3 class="wf-label">Shipping details</h3>
      <div class="wf-form">
        <div class="wf-field">
          <label for="wf-f-name">Full name</label>
          <input id="wf-f-name" type="text" placeholder="Ayesha Khan" autocomplete="name">
          <span class="wf-err">Required</span>
        </div>
        <div class="wf-field">
          <label for="wf-f-phone">Phone</label>
          <input id="wf-f-phone" type="tel" placeholder="+92 300 1234567" autocomplete="tel">
          <span class="wf-err">Required</span>
        </div>
        <div class="wf-field">
          <label for="wf-f-email">Email</label>
          <input id="wf-f-email" type="email" placeholder="ayesha@example.com" autocomplete="email">
          <span class="wf-err">Required</span>
        </div>
        <div class="wf-field">
          <label for="wf-f-city">City</label>
          <input id="wf-f-city" type="text" placeholder="Lahore" autocomplete="address-level2">
          <span class="wf-err">Required</span>
        </div>
        <div class="wf-field full">
          <label for="wf-f-addr">Address</label>
          <input id="wf-f-addr" type="text" placeholder="House 12, Street 5, Gulberg" autocomplete="street-address">
          <span class="wf-err">Required</span>
        </div>
        <div class="wf-field">
          <label for="wf-f-postal">Postal code</label>
          <input id="wf-f-postal" type="text" placeholder="54000" autocomplete="postal-code">
        </div>
        <div class="wf-field">
          <label for="wf-f-country">Country</label>
          <select id="wf-f-country">
            <option>Pakistan</option>
            <option>United Arab Emirates</option>
            <option>United Kingdom</option>
            <option>United States</option>
          </select>
        </div>
      </div>

      <h3 class="wf-label">Payment</h3>
      <div class="wf-pays">
        <div class="wf-pay is-on">
          <div class="wf-payhead" role="radio" aria-checked="true" tabindex="0">
            <span class="wf-radio" aria-hidden="true"></span>
            <b>Card</b>
            <small>Visa · Mastercard</small>
          </div>
          <div class="wf-paybody">
            <div class="wf-form">
              <div class="wf-field full">
                <label for="wf-p-num">Card number</label>
                <input id="wf-p-num" inputmode="numeric" placeholder="4242 4242 4242 4242" autocomplete="cc-number">
              </div>
              <div class="wf-field full">
                <label for="wf-p-name">Name on card</label>
                <input id="wf-p-name" placeholder="AYESHA KHAN" autocomplete="cc-name">
              </div>
              <div class="wf-field">
                <label for="wf-p-exp">Expiry</label>
                <input id="wf-p-exp" placeholder="08/28" autocomplete="cc-exp">
              </div>
              <div class="wf-field">
                <label for="wf-p-cvv">CVV</label>
                <input id="wf-p-cvv" inputmode="numeric" placeholder="•••" autocomplete="cc-csc">
              </div>
            </div>
          </div>
        </div>

        <div class="wf-pay">
          <div class="wf-payhead" role="radio" aria-checked="false" tabindex="0">
            <span class="wf-radio" aria-hidden="true"></span>
            <b>Cash on delivery</b>
            <small>Pay the rider when it arrives</small>
          </div>
        </div>

        <div class="wf-pay">
          <div class="wf-payhead" role="radio" aria-checked="false" tabindex="0">
            <span class="wf-radio" aria-hidden="true"></span>
            <b>Mobile wallet</b>
            <small>JazzCash · EasyPaisa</small>
          </div>
        </div>
      </div>

      <div class="wf-summary">
        <div class="wf-srow"><span>Subtotal</span><span data-sum="sub">Rs 0</span></div>
        <div class="wf-srow"><span>Shipping</span><span data-sum="ship">Free</span></div>
        <div class="wf-srow is-off" data-sum="disc-row" hidden><span>Discount (COUPLES20)</span><span data-sum="disc">−Rs 0</span></div>
        <div class="wf-srow is-total"><span>Total</span><span data-sum="total">Rs 0</span></div>
      </div>
    </div>

    <div class="wf-dfoot">
      <button type="button" class="wf-place">Place order</button>
      <p class="wf-dnote">Secure checkout · demo only</p>
    </div>

    <div class="wf-done">
      <div class="wf-check" aria-hidden="true">
        {CHECK}
      </div>
      <h2>Order placed</h2>
      <div class="wf-oid" id="wf-oid">Order WR-2026-0417</div>
      <p id="wf-oconf">A receipt is on its way to your email.</p>
      <button type="button" class="wf-keep">Keep browsing</button>
    </div>
  </aside>
</div>

<script type="application/json" id="wf-config">{json.dumps(CONFIG, ensure_ascii=False)}</script>
<script type="application/json" id="wf-products">{json.dumps(js_products, ensure_ascii=False)}</script>
<script src="assets/api.js"></script>
<script src="assets/wristify.js" defer></script>
</body>
</html>
'''

os.makedirs(ROOT + '/assets', exist_ok=True)
os.makedirs(ROOT + '/images', exist_ok=True)
open(ROOT + '/index.html', 'w', encoding='utf-8').write(HTML)
shutil.copy(THEME + '/assets/wristify.css', ROOT + '/assets/wristify.css')
open(ROOT + '/assets/api.js', 'w').write('window.WF_API_BASE = ' + json.dumps(API_BASE) + ';\n')
for p in PRODUCTS:
    src = f"{IMGS}/{p['handle']}.jpg"
    if not os.path.exists(src):
        raise SystemExit('missing ' + src)
    shutil.copy(src, f"{ROOT}/images/{p['handle']}.jpg")
open(ROOT + '/.nojekyll', 'w').write('')
print('site written:', len(HTML), 'bytes html,', len(PRODUCTS), 'products')
