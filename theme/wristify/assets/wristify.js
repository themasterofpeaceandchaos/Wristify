/* Wristify storefront behaviour — front-end demo cart (no backend). */
(function () {
  'use strict';
  var dataEl = document.getElementById('wf-products');
  if (!dataEl) return;
  var PRODUCTS = [];
  try { PRODUCTS = JSON.parse(dataEl.textContent); } catch (e) { return; }
  var P = {};
  PRODUCTS.forEach(function (p) { P[String(p.id)] = p; });

  var CFG = {
    freeShip: 500000, shipCost: 25000, promo: 'COUPLES20', ctaAdded: 'Added \u2713',
    emptyTitle: 'Your wrist stack is empty.', emptyText: 'Pick a bracelet or two to get started.',
    browse: 'Browse bracelets', loadEnd: "That's all {count} for now", orderPrefix: 'WR-2026-'
  };
  try {
    var cfgEl = document.getElementById('wf-config');
    if (cfgEl) {
      var rawCfg = JSON.parse(cfgEl.textContent);
      for (var ck in rawCfg) {
        if (rawCfg[ck] !== null && rawCfg[ck] !== undefined) CFG[ck] = rawCfg[ck];
      }
    }
  } catch (e) {}
  var _fs = parseInt(CFG.freeShip, 10), _sc = parseInt(CFG.shipCost, 10);
  var FREE_SHIP = isNaN(_fs) ? 500000 : _fs;
  var SHIP_COST = isNaN(_sc) ? 25000 : _sc;
  var PROMO_CODE = CFG.promo || 'COUPLES20', PROMO_RATE = 0.2;
  var ORDER_PREFIX = CFG.orderPrefix || 'WR-2026-';
  /* all amounts are in paisa (cents) */
  var STORE_KEY = 'wf_cart_v1';

  var state = { items: {} };
  try { state = JSON.parse(localStorage.getItem(STORE_KEY)) || { items: {} }; } catch (e) {}
  if (!state || typeof state !== 'object') state = { items: {} };
  if (!state.items) state.items = {};

  function save() { try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) {} }
  function money(cents) { return 'Rs ' + Math.round((cents || 0) / 100).toLocaleString('en-US'); }
  function $(s, r) { return (r || document).querySelector(s); }
  function $all(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var el = {
    drawer: $('.wf-drawer'),
    overlay: $('.wf-overlay'),
    items: $('.wf-items'),
    count: $('.wf-count'),
    bar: $('.wf-bar'),
    barCount: $('.wf-bar .wf-barcount'),
    barTotal: $('.wf-bar .wf-bartotal b'),
    sumSub: $('[data-sum="sub"]'),
    sumShip: $('[data-sum="ship"]'),
    sumDisc: $('[data-sum="disc"]'),
    sumTotal: $('[data-sum="total"]'),
    sumDiscRow: $('[data-sum="disc-row"]'),
    progressBar: $('.wf-progress b'),
    progressText: $('.wf-ptext'),
    promo: $('.wf-promo'),
    place: $('.wf-place')
  };

  function lines() {
    var arr = [];
    Object.keys(state.items).forEach(function (id) {
      var q = parseInt(state.items[id], 10) || 0;
      var p = P[id];
      if (!p || q <= 0) return;
      arr.push({ p: p, qty: q, total: p.price * q });
    });
    return arr;
  }

  function totals() {
    var ls = lines(), count = 0, subtotal = 0, couples = 0;
    ls.forEach(function (l) {
      count += l.qty;
      subtotal += l.total;
      if (l.p.cat === 'couples') couples += l.total;
    });
    var discount = Math.round(couples * PROMO_RATE);
    var shipping = (subtotal === 0 || subtotal >= FREE_SHIP) ? 0 : SHIP_COST;
    return { ls: ls, count: count, subtotal: subtotal, discount: discount, shipping: shipping, total: Math.max(0, subtotal - discount + shipping) };
  }

  function pulse() {
    if (!el.count) return;
    el.count.classList.remove('is-pulse');
    void el.count.offsetWidth;
    el.count.classList.add('is-pulse');
  }

  function renderItems(t) {
    if (!el.items) return;
    if (!t.ls.length) {
      el.items.innerHTML = '<div class="wf-dempty"><p>' + esc(CFG.emptyTitle) + '</p>' +
        '<small>' + esc(CFG.emptyText) + '</small>' +
        '<button type="button" class="wf-keep" data-act="browse">' + esc(CFG.browse) + '</button></div>';
      return;
    }
    var html = t.ls.map(function (l) {
      return '<div class="wf-item" data-id="' + esc(l.p.id) + '">' +
        '<img src="' + esc(l.p.img) + '" alt="' + esc(l.p.title) + '" loading="lazy">' +
        '<div class="wf-iinfo">' +
          '<h4>' + esc(l.p.title) + '</h4>' +
          '<div class="wf-imeta">' + esc(l.p.meta) + '</div>' +
          '<div class="wf-iprice">' + money(l.total) + '</div>' +
        '</div>' +
        '<div class="wf-step">' +
          '<button type="button" data-act="dec" aria-label="Decrease quantity of ' + esc(l.p.title) + '">&minus;</button>' +
          '<span>' + l.qty + '</span>' +
          '<button type="button" data-act="inc" aria-label="Increase quantity of ' + esc(l.p.title) + '">+</button>' +
        '</div>' +
        '<button type="button" class="wf-remove" data-act="rm" aria-label="Remove ' + esc(l.p.title) + '">Remove</button>' +
      '</div>';
    }).join('');
    el.items.innerHTML = html;
  }

  function fillPrices() {
    $all('[data-money]').forEach(function (node) {
      var cents = parseInt(node.getAttribute('data-money'), 10) || 0;
      node.textContent = money(cents) + (node.hasAttribute('data-pair') ? ' for the pair' : '');
    });
  }

  function render() {
    var t = totals();

    if (el.count) el.count.textContent = String(t.count);
    if (el.barCount) el.barCount.textContent = 'Cart (' + t.count + ')';
    if (el.barTotal) el.barTotal.textContent = money(t.total);

    renderItems(t);

    // progress
    var pct = Math.min(100, Math.round((t.subtotal / FREE_SHIP) * 100));
    if (el.progressBar) el.progressBar.style.width = Math.max(t.subtotal > 0 ? 4 : 0, pct) + '%';
    if (el.progressText) {
      var left = Math.max(0, FREE_SHIP - t.subtotal);
      if (t.subtotal >= FREE_SHIP) {
        el.progressText.textContent = 'Free shipping unlocked · over ' + money(FREE_SHIP);
        el.progressText.classList.remove('is-short');
      } else {
        el.progressText.textContent = money(left) + ' away from free shipping';
        el.progressText.classList.add('is-short');
      }
    }

    // promo
    if (el.promo) {
      if (t.discount > 0) { el.promo.hidden = false; }
      else { el.promo.hidden = true; }
    }
    if (el.sumDiscRow) el.sumDiscRow.hidden = !(t.discount > 0);
    if (el.sumSub) el.sumSub.textContent = money(t.subtotal);
    if (el.sumShip) el.sumShip.textContent = t.shipping === 0 ? 'Free' : money(t.shipping);
    if (el.sumDisc) el.sumDisc.textContent = '\u2212' + money(t.discount);
    if (el.sumTotal) el.sumTotal.textContent = money(t.total);

    if (el.place) {
      el.place.disabled = t.count === 0;
      el.place.style.opacity = t.count === 0 ? '.55' : '1';
    }
  }

  function add(id) {
    var p = P[String(id)];
    if (!p) return;
    state.items[id] = (parseInt(state.items[id], 10) || 0) + 1;
    save();
    render();
    pulse();
  }

  function step(id, delta) {
    var q = (parseInt(state.items[id], 10) || 0) + delta;
    if (q <= 0) delete state.items[id]; else state.items[id] = q;
    save(); render();
  }

  function remove(id) { delete state.items[id]; save(); render(); }

  function openDrawer() {
    el.drawer.classList.add('is-on');
    el.drawer.classList.remove('is-done');
    el.overlay.classList.add('is-on');
    el.drawer.setAttribute('aria-hidden', 'false');
    document.documentElement.style.overflow = 'hidden';
  }
  function closeDrawer() {
    el.drawer.classList.remove('is-on');
    el.overlay.classList.remove('is-on');
    el.drawer.setAttribute('aria-hidden', 'true');
    document.documentElement.style.overflow = '';
  }

  /* ---------------- events ---------------- */
  document.addEventListener('click', function (ev) {
    var t = ev.target;

    // add to cart (card click, button click)
    var card = t.closest && t.closest('.wf-card');
    if (card) {
      if (t.closest('.wf-heart')) {
        t.closest('.wf-heart').classList.toggle('is-on');
        return;
      }
      add(card.getAttribute('data-id'));
      var btn = card.querySelector('.wf-add');
      if (btn) {
        if (!btn.dataset.label) btn.dataset.label = btn.innerHTML;
        btn.classList.add('is-added');
        btn.textContent = CFG.ctaAdded;
        clearTimeout(btn._t);
        btn._t = setTimeout(function () { btn.classList.remove('is-added'); btn.innerHTML = btn.dataset.label; }, 1500);
      }
      return;
    }

    // open cart
    if (t.closest('.wf-cartbtn') || t.closest('.wf-bar')) { openDrawer(); return; }
    // close cart
    if (t.closest('.wf-close') || t.closest('.wf-overlay')) { closeDrawer(); return; }

    // drawer actions
    var actEl = t.closest('[data-act]');
    if (actEl) {
      var act = actEl.getAttribute('data-act');
      var item = actEl.closest('.wf-item');
      var id = item ? item.getAttribute('data-id') : null;
      if (act === 'inc' && id) { step(id, 1); return; }
      if (act === 'dec' && id) { step(id, -1); return; }
      if (act === 'rm' && id) { remove(id); return; }
      if (act === 'browse') { closeDrawer(); return; }
      if (act === 'promo-x') { return; }
    }

    // payment method switch
    var payHead = t.closest('.wf-payhead');
    if (payHead) {
      var pay = payHead.closest('.wf-pay');
      $all('.wf-pay', el.drawer).forEach(function (p) {
        var on = p === pay;
        p.classList.toggle('is-on', on);
        var r = p.querySelector('.wf-payhead');
        if (r) r.setAttribute('aria-checked', on ? 'true' : 'false');
      });
      return;
    }

    // place order
    if (t.closest('.wf-place')) {
      var t2 = totals();
      if (!t2.count) return;
      if (!validate()) return;
      var email = ($('#wf-f-email') && $('#wf-f-email').value.trim()) || '';
      var num = Math.floor(1 + Math.random() * 9998);
      var oid = $('#wf-oid'); if (oid) oid.textContent = 'Order ' + ORDER_PREFIX + ('0000' + num).slice(-4);
      var oe = $('#wf-oconf'); if (oe) oe.textContent = email ? ('A receipt is on its way to ' + email + '.') : 'A receipt is on its way to your inbox.';
      el.drawer.classList.add('is-done');
      state.items = {}; save(); render();
      return;
    }

    // keep browsing after order
    if (t.closest('.wf-done .wf-keep')) { closeDrawer(); return; }

    // filters: tabs + nav + chips
    var fbtn = t.closest('[data-filter]');
    if (fbtn) { applyFilter(fbtn.getAttribute('data-filter')); return; }

    // sort select handled below; chips toggle
    var chip = t.closest('.wf-chip');
    if (chip) { chip.classList.toggle('is-on'); applyFilter(currentFilter()); return; }

    // load more
    if (t.closest('.wf-load')) {
      var lm = t.closest('.wf-load');
      lm.textContent = String(CFG.loadEnd).replace('{count}', PRODUCTS.length);
      lm.disabled = true;
      lm.style.opacity = '.6';
      lm.style.cursor = 'default';
      return;
    }
  });

  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') closeDrawer();
  });

  var sortSel = $('.wf-sort select');
  if (sortSel) {
    sortSel.addEventListener('change', function () {
      var grid = $('.wf-grid');
      var cards = $all('.wf-card', grid);
      var v = sortSel.value;
      cards.sort(function (a, b) {
        var pa = parseInt(a.getAttribute('data-price'), 10) || 0;
        var pb = parseInt(b.getAttribute('data-price'), 10) || 0;
        if (v === 'price-asc') return pa - pb;
        if (v === 'price-desc') return pb - pa;
        if (v === 'new') { return (b.getAttribute('data-new') === '1' ? 1 : 0) - (a.getAttribute('data-new') === '1' ? 1 : 0); }
        return (parseInt(a.getAttribute('data-order'), 10) || 0) - (parseInt(b.getAttribute('data-order'), 10) || 0);
      });
      cards.forEach(function (c) { grid.appendChild(c); });
    });
  }

  function currentFilter() {
    var on = $('.wf-tab.is-on');
    return on ? on.getAttribute('data-filter') : 'all';
  }

  function applyFilter(f) {
    var chip3k = $('.wf-chip[data-chip="under3k"]');
    var chipStock = $('.wf-chip[data-chip="instock"]');
    var onlyUnder = chip3k && chip3k.classList.contains('is-on');
    var onlyStock = chipStock && chipStock.classList.contains('is-on');
    $all('.wf-card').forEach(function (c) {
      var show;
      if (f === 'all' || !f) show = true;
      else if (f === 'gift') show = c.getAttribute('data-gift') === '1';
      else show = c.getAttribute('data-cat') === f;
      if (onlyUnder && (parseInt(c.getAttribute('data-price'), 10) || 0) > 300000) show = false;
      if (onlyStock && c.getAttribute('data-avail') !== '1') show = false;
      c.hidden = !show;
    });
    $all('[data-filter]').forEach(function (b) {
      if (b.classList.contains('wf-tab') || b.classList.contains('wf-navbtn')) {
        b.classList.toggle('is-on', b.getAttribute('data-filter') === f);
      }
    });
    var visible = $all('.wf-card').filter(function (c) { return !c.hidden; }).length;
    var empty = $('.wf-empty');
    if (empty) empty.classList.toggle('is-on', visible === 0);
    var grid = $('.wf-grid'); if (grid) grid.style.display = visible === 0 ? 'none' : '';
  }

  function validate() {
    var ok = true;
    ['wf-f-name', 'wf-f-phone', 'wf-f-email', 'wf-f-addr', 'wf-f-city'].forEach(function (id) {
      var input = document.getElementById(id);
      if (!input) return;
      var field = input.closest('.wf-field');
      var empty = !input.value.trim();
      var bad = empty;
      if (id === 'wf-f-email' && !empty) bad = !/^\S+@\S+\.\S+$/.test(input.value.trim());
      if (field) field.classList.toggle('is-err', bad);
      if (bad) { ok = false; if (field) { var msg = field.querySelector('.wf-err'); if (msg) msg.textContent = empty ? 'Required' : 'Enter a valid email'; } }
    });
    if (!ok) {
      var first = $('.wf-field.is-err input');
      if (first) first.focus();
    }
    return ok;
  }

  // scroll bar
  var lastY = -1;
  function onScroll() {
    var y = window.pageYOffset || document.documentElement.scrollTop;
    if (y === lastY) return;
    lastY = y;
    if (el.bar) el.bar.classList.toggle('is-on', y > 240);
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  // initial paint
  fillPrices();
  render();
  onScroll();
  var hash = (location.hash || '').replace('#', '');
  if (hash && ['solo', 'couples', 'friends', 'gift', 'all'].indexOf(hash) > -1) applyFilter(hash);
})();
