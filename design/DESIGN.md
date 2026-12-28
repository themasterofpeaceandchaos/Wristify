# Wristify — DESIGN.md

## 1. Brand

**Wristify** — a bracelet business for everyone who wears a wrist stacked with meaning.
Three lines, one store:

- **Solo** — single bracelets for boys and girls who wear one piece and mean it.
- **Couples** — matching pairs, sold as a set.
- **Friends** — packs of 2, 3 or 5 in mixed colours, one for each person.

**Product:** bracelets (beaded, woven cord, leather, chain, pearl accents).
**Market:** Pakistan, university presentation demo (frontend only). Currency: PKR, written `Rs 2,499`.
**Audience:** 16–28, style-aware, buying for themselves or as a gift for a partner / friend group.

**Tone of voice:** warm, plain-spoken, a little playful. Short sentences. No corporate filler, no hype, no emoji.
Examples: "One wrist. One story." · "Made for two." · "Good for the whole group chat."

## 2. Visual direction

**Craft-editorial, not tech.** Think a small studio's lookbook: warm paper, espresso ink, one terracotta accent, generous serif headlines, honest product photography. Explicitly avoid: blue/violet gradients, glassmorphism, neon, generic SaaS cards, icon rows.

**Surfaces**
- Home = **Explore / catalog** surface. The product grid IS the landing page: a compact brand strip at the top, category tabs, offer bar, then the listing. No giant centred hero, no three-feature-card row.
- Cart = **Configure** surface (right-hand drawer over the listing). Shipping details + payment block, low decoration, clear validation states.

## 3. Colour tokens

| Token | Value | Use |
|---|---|---|
| `bg` | `#FAF6F0` | page background, warm ivory paper |
| `surface` | `#FFFFFF` | product cards, drawer, inputs |
| `ink` | `#1B1614` | headlines, primary buttons, body |
| `muted` | `#6E625B` | secondary text, captions, meta |
| `border` | `#E7DED3` | hairline borders, dividers |
| `accent` | `#A4552A` | price emphasis, sale tags, links, active tab underline |
| `accent-soft` | `#F7E7DA` | offer bar background, badge backgrounds |
| `secondary` | `#4A6B5D` | "Friends" pack tag, in-stock dot |
| `brass` | `#C9A227` | tiny details only: rating stars, free-shipping icon |
| `success` | `#3F6B4F` | "Added to cart", in-stock, confirmed states |
| `danger` | `#B3261E` | out of stock, form errors |

Rules: one accent colour only (`#A4552A`). Primary CTA = `ink` background with ivory text. Never put accent text on accent-soft below 16px. No gradients.

## 4. Typography

| Role | Family | Notes |
|---|---|---|
| Headline / display | **Playfair Display** | 600 weight, tight leading. Real editorial weight for the brand name, product names, drawer title. |
| Body / UI / labels | **Manrope** | 400–700. Prices `600`, labels `700` uppercase tracked +0.06em, 12px. |

Scale: display 44/48, h2 28/34, product title 17/24, price 16, body 15/24, label 12, caption 13.

## 5. Shape, spacing, elevation

- Roundness: 8px on buttons, inputs, chips; 12px on product cards and drawer panels; circles for avatars/icons only.
- Spacing: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64. Grid: 12 columns desktop, 24px gutters, 8px side gutters on mobile.
- Borders: 1px `border` on cards and inputs; shadow only on the drawer (`0 24px 64px rgba(27,22,20,.18)`) and sticky top bar (`0 1px 0 border`).
- Hit targets ≥ 44px. Focus ring: 2px `accent` offset 2px.

## 6. Header (sticky, 72px desktop / 60px mobile)

- Left: wordmark **Wristify** in Playfair Display 24px, with a small bead-chain glyph before it.
- Centre (desktop): tabs **All · Solo · Couples · Friends · Gifts**.
- Right: search icon, account icon, **Cart (n)** button — the cart count badge is a small `ink` circle with ivory number; it pulses once when incremented.

## 7. Offer bar

Full-width strip under the header, `accent-soft` background, ink text, 36px tall:
"Buy 2, save 15% · Free shipping over Rs 5,000 · Gift wrap included on couples sets".
On mobile it becomes a single swipeable line, truncated with ellipsis after the first offer.

## 8. Listing (the landing page body)

1. **Intro strip** (not a hero): left — h1 "Wristify" in Playfair 44px and one line "Bracelets for solo, couples and crews." Right — a small filter/sort row: `Sort: Featured` select, `Under Rs 3,000` chip, `In stock` chip.
2. **Category tabs**: All 24 · Solo 9 · Couples 6 · Friends 9. Active tab has an `accent` underline 2px.
3. **Product grid**: desktop 4 columns, tablet 3, mobile 2. 24px gap desktop, 12px mobile.
4. **Product card** (white surface, 1px border, 12px radius, image 4:5 on `#F1E8DD` neutral backdrop):
   - image top-left badge: `−20%` in accent on white, or `NEW` in secondary.
   - wishlist heart top-right (ghost icon).
   - title (Playfair 17px), category tag in muted 12px ("Solo · Boys"), one-line detail ("Black onyx, 8mm, steel accent bead").
   - price row: `Rs 2,499` ink 600, struck `Rs 3,100` muted 13px if discounted; `Rs 4,499 for the pair` on sets.
   - offer line in accent 13px where relevant ("Buy 2, save 15%").
   - **Add to cart** button: full-width, 44px, ink bg, ivory text; on hover `#2E2420`; after click it flips to `Added ✓` success for 1.5s and the card button is replaced until one more click is allowed.
   - Clicking the card body (not the button) opens a quick-view; the Add to cart button only adds.
5. **Load more** ghost button centred under the grid; footer with 4 columns of plain links + "© 2026 Wristify".
6. **Empty state** (when a filter returns nothing): Playfair line "Nothing on this wrist yet." + reset link.

## 9. Cart drawer (the Configure surface)

Right-side sheet, 440px wide desktop, full-width mobile; overlay `rgba(27,22,20,.45)`; 24px padding; title "Your wrist stack" in Playfair 26px + close X; cart count in the header stays visible and increments live.

Order:
1. **Line items** — 72px thumbnail, title, variant ("Solo · Boys · 8mm"), qty stepper (− 1 +), line price, remove link. Free-shipping progress bar under items: "Rs 1,200 away from free shipping".
2. **Offer chip** applied: "COUPLE20 −20%" with a remove x, or an input `Promo code`.
3. **Shipping details** — h3 "Shipping details"; fields: Full name, Phone, Email (half width on desktop), Address, City + Postal code (half), Country select (default Pakistan). 44px inputs, 1px border, 8px radius, labelled above, inline error in `danger`.
4. **Payment method** — h3 "Payment"; segmented radio cards: **Card** (default, expanded: Card number, Name on card, Expiry MM/YY, CVV in a 2-col row), **Cash on delivery**, **Mobile wallet**. Selected card has ink 2px border and a filled radio dot.
5. **Summary** — Subtotal, Shipping (Free / Rs 250), Discount, Total in ink 20px 700. Sticky footer with **Place order** ink button 52px and a small "Secure checkout · demo only" caption.
6. **Confirmation** state: drawer swaps to a centred success panel — check glyph in `success`, "Order placed" Playfair 28px, order id `WR-2026-0417`, "A receipt is on its way to your email." and a "Keep browsing" button.

## 10. Locale / copy snippets (use these exactly)

- Products: Onyx Anchor (Rs 2,499, Solo · Boys), Carbon Weave (Rs 1,899, Solo · Boys), Luna Chain (Rs 2,199, Solo · Girls), Petal Pearl (Rs 2,899, Solo · Girls), Duo Lock Pair (Rs 4,499 was Rs 5,600, −20%, Couples), Twin Thread Pair (Rs 3,899, Couples), Crew Pack · 3 (Rs 5,299, Friends), Squad Set · 5 (Rs 7,999, Friends).
- Buttons: Add to cart · Load more · Apply · Place order · Keep browsing.
- Empty cart: "Your wrist stack is empty." + "Browse bracelets".

## 11. Imagery

Product photography on warm neutral `#F1E8DD` backdrops, natural light, close crops of wrists and hands, no heavy filters. Placeholders are acceptable for the demo but must keep the warm neutral backdrop so the grid stays calm.

## 12. Accessibility & responsive

- Contrast: ink on bg 14:1, muted on bg 5.1:1, accent on white 4.9:1.
- Mobile: 2-column grid, sticky bottom "Cart (n) · Rs 0" bar appears once the header scrolls away; drawer becomes a full-height sheet with the summary pinned to the bottom.
- All inputs have visible labels (no placeholder-as-label). Focus styles everywhere.
