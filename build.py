#!/usr/bin/env python3
"""RETIRED generator for the old multi-category AlphaPath storefront.

The live pages are the citizenship storefront (see README.md). Running this
file would overwrite those pages with the old catalog. It exits unless
ALPHAPATH_ALLOW_LEGACY_BUILD=1 is set.
"""
import os, sys
if os.environ.get("ALPHAPATH_ALLOW_LEGACY_BUILD") != "1":
    sys.exit(
        "build.py is retired. The shop is the citizenship storefront described in README.md. "
        "Set ALPHAPATH_ALLOW_LEGACY_BUILD=1 only if you mean to regenerate the old multi-category site."
    )
"""AlphaPath Shop static site generator (v8: privacy/terms pages + CSP).
Reads ../data/shopify-products.json + shopify-media.json (read-only exports of Shopify AlphaPath Digital),
writes a static GitHub Pages site into this folder. Optional data/stripe-links.json maps Shopify variant GID -> Stripe Payment Link URL.
"""
import json, re, html, datetime
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
BASE_URL = 'https://yarosim.github.io/alphapath-shop/'
SITE = 'AlphaPath Shop'
FALLBACK_TO_SHOPIFY = False   # until Stripe links exist, Buy opens the same product on Shopify

prods = json.load(open(os.path.join(DATA, 'shopify-products.json')))
media = {m['id']: m for m in json.load(open(os.path.join(DATA, 'shopify-media.json')))}
links_path = os.path.join(HERE, 'data', 'stripe-links.json')
stripe_links = json.load(open(links_path)) if os.path.exists(links_path) else {}

BRANDS = {
 'gracedaily': ('GraceDaily', 'Scripture for every morning', '#e8a33d', 'faith'),
 'stories-that-heal': ('Stories That Heal', 'Comfort for the brokenhearted', '#c9707a', 'faith'),
 'cyber-security-101': ('Cyber Security 101', 'Think before you click', '#3fa7d6', 'learn'),
 'mypathwayusa': ('MyPathwayUSA', 'Your citizenship journey', '#4f7cff', 'learn'),
 'family-table-farms': ('Family Table Farms', 'Grown on the farm, shared at the table', '#7aa35a', 'home'),
 'the-steady-room': ('The Steady Room', 'Calm is a boundary too', '#8b8fd6', 'home'),
 'okafor-family-stories': ('Okafor Family Stories', 'Ask them while you can', '#d98b4a', 'home'),
 'operatorforge': ('OperatorForge', 'AI operator templates & kits', '#9b6bff', 'work'),
 'yaro-security': ('YaRo Security & GovCon', 'Compliance and federal-bid toolkits', '#2ec4a6', 'work'),
 'felix-x': ('Felix-X Trading Tools', 'Risk-first trading education', '#f25f5c', 'work'),
 'world-foods': ('World Foods Series', 'Printable food infographics', '#f2b134', 'home'),
 'clementine-moss': ('Clementine & Moss', 'Cozy printables for kids', '#6cc3a0', 'home'),
 'alphapath-essentials': ('AlphaPath Essentials', 'Planners, workbooks & gifts', '#b0b7c3', 'work'),
}
CHANNEL_VENDORS = {v[0]: k for k, v in BRANDS.items()}

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def brand_of(p):
    if p['vendor'] in CHANNEL_VENDORS: return CHANNEL_VENDORS[p['vendor']]
    cols = [c['handle'] for c in p['collections']['nodes']]
    for h in ['gracedaily', 'stories-that-heal', 'cyber-security-101', 'mypathwayusa', 'family-table-farms', 'the-steady-room', 'okafor-family-stories']:
        if h in cols: return h
    v, t = p['vendor'], p['title']
    if v == 'OperatorForge Templates': return 'operatorforge'
    if v == 'Felix-X System': return 'felix-x'
    if v == 'World Foods Series': return 'world-foods'
    if v == 'PNS Global LLC' or 'clementine-moss' in cols: return 'clementine-moss'
    if re.search(r'YaRo Security|GovConTrack|PromiseGuard', t): return 'yaro-security'
    if 'operator-essentials' in cols: return 'operatorforge'
    return 'alphapath-essentials'

DIGITAL_TYPES = {'digital download', 'bundle', 'membership', 'digital download bundle', ''}
def category_of(p):
    pt = (p['productType'] or '').lower(); t = p['title'].lower()
    if pt in DIGITAL_TYPES: return 'digital'
    if pt in ('t-shirt', 'hoodie'): return 'apparel'
    if pt == 'hats': return 'hats'
    if pt == 'mug' or 'tumbler' in t: return 'drinkware'
    if pt == 'bags': return 'bags'
    if pt == 'poster': return 'wall-art'
    if 'sticker' in t: return 'stickers'
    if 'journal' in t: return 'journals'
    return 'home'
CATS = {'apparel': 'Apparel', 'hats': 'Hats', 'drinkware': 'Drinkware', 'bags': 'Totes', 'wall-art': 'Wall art',
        'stickers': 'Stickers', 'journals': 'Journals', 'home': 'Home & gifts', 'digital': 'Digital downloads'}

class Clean(HTMLParser):
    OK = {'p', 'br', 'ul', 'ol', 'li', 'strong', 'b', 'em', 'i', 'h2', 'h3', 'h4'}
    def __init__(self): super().__init__(); self.out = []; self.skip = 0
    def handle_starttag(self, tag, a):
        if tag in ('script', 'style', 'iframe'): self.skip += 1
        elif tag in self.OK and not self.skip: self.out.append('<%s>' % ('h3' if tag in ('h2',) else tag))
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'iframe'): self.skip = max(0, self.skip - 1)
        elif tag in self.OK and not self.skip and tag != 'br': self.out.append('</%s>' % ('h3' if tag in ('h2',) else tag))
    def handle_data(self, d):
        if not self.skip: self.out.append(html.escape(d))
def clean(h):
    c = Clean(); c.feed(h or ''); s = ''.join(c.out).strip()
    return s or '<p>Details coming soon.</p>'

IMG_MAP = json.load(open(os.path.join(HERE, 'data', 'image-map.json')))  # v7: cdn.shopify.com URL (no query) -> assets/img/<name>.webp
IMG_REL = ''  # set per page: '' at site root, '../' inside p/ and c/
SITE_ABS = 'https://yarosim.github.io/alphapath-shop/'
def img(url, w):
    if not url: return ''
    local = IMG_MAP.get(url.split('?')[0])
    if not local and 'assets/img/' in url: local = 'assets/img/' + url.split('assets/img/', 1)[1].split('?')[0]
    if local: return IMG_REL + local
    if 'cdn.shopify.com' in url: raise SystemExit('v7: image not mirrored locally: ' + url)
    return url + ('&' if '?' in url else '?') + 'width=%d' % w
def img_abs(url, w):
    r = img(url, w)
    i = r.find('assets/img/')
    return SITE_ABS + r[i:] if i >= 0 else r

def money(x): return '$%.2f' % float(x)
def short_title(t): return re.split(r' [—–-] |: | \(', t)[0].strip() if len(t) > 60 else t

catalog = []
for p in prods:
    if p['status'] != 'ACTIVE': continue
    m = media.get(p['id'], {})
    imgs = [n['image'] for n in m.get('media', {}).get('nodes', []) if n.get('image')]
    if not imgs and p.get('featuredMedia'):
        u = p['featuredMedia']['preview']['image']['url']; imgs = [{'url': u, 'altText': p['title']}]
    for _n in m.get('media', {}).get('nodes', []):
        if _n.get('image') and _n['image'].get('url'):
            _l = IMG_MAP.get(_n['image']['url'].split('?')[0])
            if _l: _n['image']['url'] = _l
    if p.get('featuredMedia') and (p['featuredMedia'].get('preview') or {}).get('image'):
        _fi = p['featuredMedia']['preview']['image']
        _l = IMG_MAP.get(_fi['url'].split('?')[0])
        if _l: _fi['url'] = _l
    vimg = {v['id']: (v['media']['nodes'][0]['image']['url'] if v.get('media', {}).get('nodes') and v['media']['nodes'][0].get('image') else None) for v in m.get('variants', {}).get('nodes', [])}
    cat = category_of(p)
    variants = [{'id': v['id'], 'title': v['title'], 'sku': v['sku'], 'price': float(v['price']),
                 'options': {o['name']: o['value'] for o in v['selectedOptions']}, 'image': vimg.get(v['id']),
                 'stripe_link': stripe_links.get(v['id'], '')} for v in p['variants']['nodes']]
    opts = [o for o in p['options'] if not (len(o['values']) == 1 and o['values'][0] == 'Default Title')]
    prices = [v['price'] for v in variants]
    catalog.append({'shopify_id': p['id'], 'handle': p['handle'], 'title': p['title'], 'short': short_title(p['title']),
        'brand': brand_of(p), 'category': cat, 'physical': cat != 'digital', 'product_type': p['productType'], 'tags': p['tags'],
        'vendor': p['vendor'], 'description_html': clean(p['descriptionHtml']), 'images': imgs, 'options': opts,
        'variants': variants, 'min_price': min(prices), 'max_price': max(prices), 'shopify_url': p.get('onlineStoreUrl'),
        'seo': m.get('seo') or {}})
    b_ = catalog[-1]['brand']
    catalog[-1]['description_html'] = re.sub(r'(?:https?://)?vb3mfp-qd.myshopify.com/collections/([a-z0-9-]+)/?', lambda mm: '<a href="../c/%s.html">%s shop</a>' % ((mm.group(1) if mm.group(1) in BRANDS else b_), html.escape(BRANDS[mm.group(1) if mm.group(1) in BRANDS else b_][0])), catalog[-1]['description_html'])
    catalog[-1]['description_html'] = re.sub(r'(?:https?://)?vb3mfp-qd.myshopify.com/products/([a-z0-9-]+)/?', lambda mm: '<a href="../p/%s.html">this product</a>' % mm.group(1), catalog[-1]['description_html'])
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
for _c in catalog:
    for _im in _c['images']:
        _l = IMG_MAP.get(_im['url'].split('?')[0])
        if _l: _im['url'] = _l
json.dump(catalog, open(os.path.join(HERE, 'data', 'catalog.json'), 'w'), indent=1)
# Simon 2026-12-08 11:01 PM: only list products we can create AND deliver automatically.
excluded = [{'handle': c['handle'], 'title': c['title'], 'reason': 'digital: file exists but no automatic secure delivery wired yet (paygate not extended)' if not c['physical'] else ''} for c in catalog if not c['physical']]
json.dump(excluded, open(os.path.join(HERE, 'data', 'excluded.json'), 'w'), indent=1)
DIGITAL_LIVE = json.load(open(os.path.join(HERE, 'data', 'digital-live.json')))
SHIP = json.load(open(os.path.join(HERE, 'data', 'shipping-by-handle.json')))  # flat US shipping in cents, read from the live Stripe payment-link line items 2026-12-15
def no_cart(h):
    h = re.sub(r'Add it to your cart today and make it a gift', 'Buy it today and make it a gift', h)
    h = re.sub(r'Add it to your cart today', 'Buy it today', h)
    h = re.sub(r'Add (the \w+) to your cart, then', r'Buy \1 now, then', h)
    return h
for c in catalog:
    c['description_html'] = no_cart(c['description_html'])
    d = DIGITAL_LIVE.get(c['handle'])
    if d and not c['physical']:
        for v in c['variants']: v['stripe_link'] = d['url']
        c['description_html'] = c['description_html'].replace('Instant digital download after checkout; the link is also emailed to you.', 'Instant digital download: your download page appears right after payment.')
        c['digital_sku'] = d['sku']
excluded = [e for e in excluded if e['handle'] not in DIGITAL_LIVE]
for e in excluded: e['reason'] = 'digital: no deliverable file on the box for this exact product, or not a one-time file (subscription/free)'
json.dump(excluded, open(os.path.join(HERE, 'data', 'excluded.json'), 'w'), indent=1)
for c in catalog:
    if c['handle'] in ('30-day-morning-prayer-journal-kjv-gracedaily', 'homestead-livestock-record-book-printable-farm-logs-family-table-farms', 'family-story-interview-journal-60-questions-for-parents-grandparents-okafor-family-stories') and len(c['images']) > 1:
        c['images'][0], c['images'][1] = c['images'][1], c['images'][0]
catalog = [c for c in catalog if (c['physical'] or c['handle'] in DIGITAL_LIVE) and all(v['stripe_link'] for v in c['variants'] if v['price'] > 0)]

# ---------- v4: self-made products + research-led categories (research/niches-2026-12-09.md) ----------
pod_links = json.load(open(os.path.join(HERE, '..', 'pod-v4', 'stripe-v4.json')))
for o in json.load(open(os.path.join(HERE, '..', 'pod-v4', 'pod-v4.json'))):
    vs = []
    for v in o['variants']:
        if not v.get('available', True): continue
        key = 'pf-%s-%s' % (o['printify_id'], v['id'])
        size = v['title'].split(' / ')[0]
        vs.append({'id': key, 'title': v['title'], 'sku': v['sku'], 'price': v['price'] / 100.0,
                   'options': ({'Size': size} if len(o['variants']) > 1 else {}), 'image': None, 'stripe_link': pod_links.get(key, {}).get('url', '')})
    if not vs or not all(v['stripe_link'] for v in vs): continue
    opts = [{'name': 'Size', 'values': [v['options']['Size'] for v in vs]}] if len(vs) > 1 else []
    ps = [v['price'] for v in vs]
    catalog.insert(0, {'shopify_id': None, 'printify_id': o['printify_id'], 'handle': o['key'], 'title': o['title'], 'short': short_title(o['title']),
        'brand': 'family-table-farms' if 'chicken' in o['key'] else 'gracedaily',
        'category': 'drinkware' if o['key'].endswith('mug') else 'stickers', 'physical': True,
        'product_type': 'Mug' if o['key'].endswith('mug') else 'Sticker', 'tags': o['tags'], 'vendor': 'AlphaPath',
        'description_html': '<p>%s</p>' % html.escape(o['desc']), 'images': [{'url': u, 'altText': o['title']} for u in (sorted(o['images'][:6], key=lambda u: 'context' not in u) if o['key'].endswith('mug') else o['images'][:6])],
        'options': opts, 'variants': vs, 'min_price': min(ps), 'max_price': max(ps), 'shopify_url': None, 'seo': {}, 'new': True, 'self_made': True})
# ---------- v9 (2026-12-16): digital-only storefront (Simon pt49u: only products we can deliver autonomously at $0) ----------
DIGITAL_ONLY = True  # set False and rebuild to bring the archived physical items back (undo switch)
EXTRA = json.load(open(os.path.join(HERE, 'data', 'extra-digital.json')))
ST9 = json.load(open(os.path.join(HERE, '..', 'delivery', 'stripe-digital-v9.json')))
for e in EXTRA:
    lk = ST9[e['sku']]['url']
    DIGITAL_LIVE[e['handle']] = {'sku': e['sku'], 'url': lk, 'cat': e['cat']}
    pr = e['price'] / 100.0
    catalog.append({'shopify_id': None, 'handle': e['handle'], 'title': e['title'], 'short': short_title(e['title']), 'brand': 'alphapath-essentials',
        'category': 'digital', 'physical': False, 'product_type': 'Digital download', 'tags': [], 'vendor': 'AlphaPath', 'description_html': e['desc_html'],
        'images': [{'url': e['image'], 'altText': e['title'].split(' — ')[0] + ' cover'}], 'options': [],
        'variants': [{'id': 'v9-' + e['sku'], 'title': 'Default Title', 'sku': e['sku'], 'price': pr, 'options': {}, 'image': None, 'stripe_link': lk}],
        'min_price': pr, 'max_price': pr, 'shopify_url': None, 'seo': {'title': e['title'].split(' — ')[0], 'description': e['seo']}, 'digital_sku': e['sku']})
ARCHIVED = [c for c in catalog if c['physical']]
json.dump([{'handle': c['handle'], 'title': c['title'], 'brand': c['brand'], 'category': c['category'], 'printify_id': c.get('printify_id'), 'shopify_id': c['shopify_id'],
            'links': [v['stripe_link'] for v in c['variants']]} for c in ARCHIVED], open(os.path.join(HERE, 'data', 'archived-physical.json'), 'w'), indent=1)
if DIGITAL_ONLY: catalog = [c for c in catalog if not c['physical']]
CATEGORIES = {
 'money': ('Money, Tax & Budget', 'Spreadsheets for 1099 taxes, rentals, weddings and home daycare', '#f2b134', 'work'),
 'faith': ('Faith & Scripture', 'Guided KJV prayer and scripture journals', '#e8a33d', 'faith'),
 'homestead': ('Homestead Records', 'Printable farm and livestock record books', '#7aa35a', 'home'),
 'cyber': ('Cyber Security Skills', 'Hands-on blue-team workbooks', '#3fa7d6', 'work'),
 'heritage': ('Family Heritage', 'Ask them while you can: story interview journals', '#d98b4a', 'home'),
 'calm': ('Calm & Boundaries', 'Workbooks for calmer, steadier days', '#8b8fd6', 'home'),
 'tools': ('Planners & Business Tools', 'Instant-download kits, checklists and calculators', '#2ec4a6', 'work'),
 'citizenship': ('Citizenship Prep', 'Civics study kits and interview-day binders', '#4f7cff', 'learn'),
}
BRAND2CAT = {'gracedaily': 'faith', 'stories-that-heal': 'faith', 'family-table-farms': 'homestead', 'cyber-security-101': 'cyber',
             'okafor-family-stories': 'heritage', 'the-steady-room': 'calm', 'mypathwayusa': 'citizenship'}
ovp = os.path.join(HERE, 'data', 'overrides.json')
OV = json.load(open(ovp)) if os.path.exists(ovp) else {'retire': [], 'new': [], 'bestseller': []}
salesp = os.path.join(HERE, 'data', 'sales.json')
SALES = json.load(open(salesp)) if os.path.exists(salesp) else {}
dropped = []
for c in catalog:
    c['label'] = BRANDS[c['brand']][0]
    c['brand'] = (DIGITAL_LIVE.get(c['handle']) or {}).get('cat') or BRAND2CAT.get(c['brand'])
    if c['handle'] in OV.get('new', []) or c['handle'] in DIGITAL_LIVE: c['new'] = True
    c['units_sold'] = SALES.get(c['handle'], 0)
    if not c['brand']: dropped.append({'handle': c['handle'], 'title': c['title'], 'reason': 'no research-backed category'})
    elif c['handle'] in OV.get('retire', []): dropped.append({'handle': c['handle'], 'title': c['title'], 'reason': 'retired by lifecycle'})
json.dump(dropped, open(os.path.join(HERE, 'data', 'dropped.json'), 'w'), indent=1)
catalog = [c for c in catalog if c['brand'] and c['handle'] not in OV.get('retire', [])]
catorder = list(CATEGORIES)
catalog.sort(key=lambda c: (not c.get('new'), catorder.index(c['brand'])))
BRANDS = CATEGORIES
json.dump([{'handle': c['handle'], 'title': c['title'], 'category': c['brand'], 'type': c['category'], 'digital': not c['physical'], 'new': bool(c.get('new')),
            'bestseller': c['handle'] in OV.get('bestseller', []) or c['units_sold'] > 0, 'retire': False, 'units_sold': c['units_sold'],
            'self_made': bool(c.get('self_made')), 'min_price': c['min_price'], 'printify_id': c.get('printify_id'), 'shopify_id': c['shopify_id'],
            'links': [v['stripe_link'] for v in c['variants']]} for c in catalog], open(os.path.join(HERE, 'data', 'live-catalog.json'), 'w'), indent=1)

def price_label(c):
    if c['max_price'] == 0: return 'Free'
    return money(c['min_price']) if c['min_price'] == c['max_price'] else 'From ' + money(c['min_price'])

def head(title, desc, rel, canon, og=None, extra=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://images-api.printify.com; font-src 'self'; connect-src 'self'; form-action 'self' https://buy.stripe.com; frame-src 'none'; object-src 'none'; base-uri 'self'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc[:158])}">
<link rel="canonical" href="{BASE_URL}{canon}"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc[:158])}"><meta property="og:type" content="website">
{f'<meta property="og:image" content="{html.escape(og)}">' if og else ''}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d0f14"><link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/style.css">{extra}</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="wrap navin"><a class="logo" href="{rel}index.html" aria-label="{SITE} home"><span class="mark" aria-hidden="true">α</span> AlphaPath <b>Shop</b></a>
<nav aria-label="Main"><a href="{rel}index.html#brands">Categories</a><a href="{rel}index.html#shop">Shop all</a><a href="{rel}faq.html">FAQ</a><a href="{rel}shipping.html">Delivery</a></nav></div></header>
<main id="main">'''

def foot(rel):
    y = datetime.date.today().year
    return f'''</main><footer class="foot"><div class="wrap fgrid"><div><a class="logo" href="{rel}index.html"><span class="mark" aria-hidden="true">α</span> AlphaPath <b>Shop</b></a>
<p class="muted">Instant-download workbooks, journals and tools from the AlphaPath family of channels. Files download right after your payment is verified.</p></div>
<div><h2 class="fh">Shop</h2><a href="{rel}index.html#shop">All products</a><a href="{rel}index.html#brands">Categories</a><a href="{rel}c/money.html">Money, Tax &amp; Budget</a><a href="{rel}c/faith.html">Faith &amp; Scripture</a><a href="{rel}c/tools.html">Business tools</a></div>
<div><h2 class="fh">Help</h2><a href="{rel}shipping.html">Delivery &amp; refunds</a><a href="{rel}faq.html">FAQ</a><a href="{rel}privacy.html">Privacy Policy</a><a href="{rel}terms.html">Terms &amp; Refunds</a><a href="mailto:yarosimpro@gmail.com">Contact</a></div></div>
<div class="wrap legal muted">© {y} AlphaPath Digital · Secure checkout by Stripe · Prices in USD</div></footer>
<script src="{rel}assets/app.js" defer></script></body></html>'''

def card(c, rel):
    b = BRANDS[c['brand']]
    im = c['images'][0] if c['images'] else {'url': '', 'altText': ''}
    alt = html.escape(im.get('altText') or c['title'])
    return f'''<article class="card" data-brand="{c['brand']}" data-cat="{c['category']}" data-price="{c['min_price']}" data-title="{html.escape(c['title'].lower())}">
<a href="{rel}p/{c['handle']}.html" class="cimg"><img src="{img(im['url'], 600)}" alt="{alt}" loading="lazy" decoding="async" width="600" height="600"></a>
<div class="cbody">{'<span class="badge">New</span>' if c.get('new') else ''}<span class="chip" data-a="{b[2].lstrip('#')}">{html.escape(b[0])}</span>
<h3><a href="{rel}p/{c['handle']}.html">{html.escape(c['short'])}</a></h3>
<p class="price">{price_label(c)}</p></div></article>'''

def write(path, s):
    full = os.path.join(HERE, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(s)

# ---------- home ----------
by_brand = {}
for c in catalog: by_brand.setdefault(c['brand'], []).append(c)
order = [k for k in BRANDS if k in by_brand]
HERO_PICKS = [('psalm-147-3-kjv-he-healeth-the-broken-in-heart-hoodie-stories-that-heal', 1), ('proverbs-3-5-kjv-trust-in-the-lord-poster-gracedaily', 1), ('1-thessalonians-5-16-18-kjv-pray-without-ceasing-tumbler-gracedaily', 1), ('verify-the-sender-then-click-hoodie-cyber-security-101', 2)]
byh = {c['handle']: c for c in catalog}
hero_imgs = []
for h, i in HERO_PICKS:
    c = byh.get(h)
    if c and c['images']: hero_imgs.append({'images': [c['images'][min(i, len(c['images']) - 1)]], 'handle': h})
for c in catalog:
    if len(hero_imgs) >= 4: break
    if c['images'] and c['brand'] not in [byh.get(x['handle'], {}).get('brand') for x in hero_imgs] and c['handle'] not in [x['handle'] for x in hero_imgs]: hero_imgs.append(c)
featured = list(catalog)
seen = set(); feat = []
for c in featured:
    if c['brand'] not in seen: feat.append(c); seen.add(c['brand'])
def tile_img(k):
    items = by_brand[k]
    phys = [c for c in items if c['physical'] and c['images']]
    pick = (phys or [c for c in items if c['images']] or [None])[0]
    if not pick: return ''
    ims = pick['images']
    return ims[1]['url'] if (len(ims) > 1 and pick['physical']) else ims[0]['url']
newc = [c for c in catalog if c.get('new')]
sold = sorted([c for c in catalog if c['units_sold'] > 0], key=lambda c: -c['units_sold'])
if sold: best, best_title, best_sub = sold, 'Bestsellers', 'Ranked by real orders.'
else:
    best = [c for c in catalog if c['handle'] in OV.get('bestseller', [])] or [c for c in feat if not c.get('new')]
    best_title, best_sub = 'Editor\'s picks', 'One standout per category while sales data builds.'
brand_tiles = ''.join(f'''<a class="btile" href="c/{k}.html" data-a="{BRANDS[k][2].lstrip('#')}">
<img src="{img(tile_img(k), 400)}" alt="" loading="lazy" width="400" height="400">
<span class="bt"><b>{html.escape(BRANDS[k][0])}</b><small>{html.escape(BRANDS[k][1])} · {len(by_brand[k])} items</small></span></a>''' for k in order)
chips_cat = ''.join(f'<button class="f" data-cat="{k}" aria-pressed="false">{v}</button>' for k, v in CATS.items() if any(c['category'] == k for c in catalog))
brand_opts = ''.join(f'<option value="{k}">{html.escape(BRANDS[k][0])}</option>' for k in order)
IMG_REL = ''
home = head(f'{SITE} · Instant-download workbooks, journals & business kits',
            'Instant-download spreadsheets, workbooks and journals: 1099 taxes, rental ledgers, budgets, prayer journals, civics prep and bid kits. Payment-verified delivery through Stripe.', '', '',
            img_abs(hero_imgs[0]['images'][0]['url'], 1200) if hero_imgs else None)
home += f'''<section class="hero"><div class="wrap hgrid"><div class="htext">
<p class="eyebrow">{len(catalog)} products · {len(order)} categories</p>
<h1>Tools you can use today.<br><span class="grad">Instant downloads, made by us.</span></h1>
<p class="lede">Spreadsheets for 1099 taxes and rental income, budget and planning workbooks, guided scripture journals, citizenship study kits and small-business bid tools. Pay once, download right away.</p>
<div class="cta"><a class="btn" href="#shop">Shop all products</a><a class="btn ghost" href="#brands">Browse categories</a></div>
<ul class="trust" aria-label="Why shop here"><li>Secure Stripe checkout</li><li>Instant downloads, payment-verified</li><li>No shipping, no waiting</li><li>Broken file? We fix it or refund you</li></ul></div>
<div class="hmosaic" aria-hidden="true">{''.join(f'<img src="{img(c["images"][0]["url"], 500)}" alt="" width="500" height="500">' for c in hero_imgs)}</div></div></section>
<section id="brands" class="wrap sec"><div class="sh"><h2>Shop by category</h2><p class="muted">Categories chosen from 2026 search and marketplace demand.</p></div><div class="bgrid">{brand_tiles}</div></section>
<section id="new" class="wrap sec"><div class="sh"><h2>New arrivals</h2><p class="muted">Instant downloads for the niches shoppers search most.</p></div><div class="grid">{''.join(card(c, '') for c in newc[:12])}</div></section>
<section id="best" class="wrap sec"><div class="sh"><h2>{best_title}</h2><p class="muted">{best_sub}</p></div><div class="grid">{''.join(card(c, '') for c in best[:8])}</div></section>
<section id="shop" class="wrap sec"><div class="sh"><h2>Shop all</h2><p class="muted"><span id="count">{len(catalog)}</span> products</p></div>
<div class="filters" role="group" aria-label="Filter products"><button class="f on" data-cat="all" aria-pressed="true">All</button>{chips_cat}</div>
<div class="tools"><label class="sr" for="q">Search products</label><input id="q" type="search" placeholder="Search 1099, prayer, civics…">
<label class="sr" for="brand">Category</label><select id="brand"><option value="all">All categories</option>{brand_opts}</select>
<label class="sr" for="sort">Sort</label><select id="sort"><option value="featured">Featured</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select></div>
<div class="grid" id="grid">{''.join(card(c, '') for c in catalog)}</div><p id="empty" class="muted" hidden>No products match. Try another filter.</p></section>
<section class="wrap sec band"><div class="feat3"><div><h3>Instant delivery</h3><p>Stripe confirms your payment, then your download page opens right away. No shipping and no waiting.</p></div>
<div><h3>Secure checkout</h3><p>Pay with card, Apple Pay or Google Pay through Stripe. We never see your card details.</p></div>
<div><h3>File promise</h3><p>If a file is damaged or will not open, email us and we fix it or refund you.</p></div></div></section>'''
home += foot('')
write('index.html', home)

# ---------- brand pages ----------
IMG_REL = '../'
for k in order:
    b = BRANDS[k]; items = by_brand[k]
    s = head(f'{b[0]} shop · {SITE}', f'{b[0]}: {b[1]}. Shop {len(items)} products, printed on demand with secure Stripe checkout.', '../', f'c/{k}.html',
             img_abs(items[0]['images'][0]['url'], 1200) if items[0]['images'] else None)
    s += f'''<section class="bhero" data-a="{b[2].lstrip('#')}"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <span>{html.escape(b[0])}</span></nav>
<h1>{html.escape(b[0])}</h1><p class="lede">{html.escape(b[1])}</p><p class="muted">{len(items)} products</p></div></section>
<section class="wrap sec"><div class="grid">{''.join(card(c, '../') for c in items)}</div></section>'''
    write(f'c/{k}.html', s + foot('../'))

# ---------- product pages ----------
for c in catalog:
    b = BRANDS[c['brand']]
    gal = ''.join(f'<button class="thumb{" on" if i == 0 else ""}" data-src="{img(im["url"], 1000)}" aria-label="Show image {i+1}"><img src="{img(im["url"], 160)}" alt="" width="80" height="80" loading="lazy"></button>' for i, im in enumerate(c['images'][:8]))
    main_im = c['images'][0] if c['images'] else {'url': '', 'altText': ''}
    selects = ''.join(f'''<fieldset class="opt"><legend>{html.escape(o['name'])}</legend><div class="vals">{''.join(f'<label><input type="radio" name="o{j}" value="{html.escape(v)}" data-opt="{html.escape(o["name"])}"{" checked" if i == 0 else ""}><span>{html.escape(v)}</span></label>' for i, v in enumerate(o['values']))}</div></fieldset>''' for j, o in enumerate(c['options']))
    vjson = json.dumps([{'id': v['id'], 'price': v['price'], 'o': v['options'], 'link': v['stripe_link'], 'img': img(v['image'], 1000) if v['image'] else ''} for v in c['variants']]).replace('</', '<\\/')
    shp = (SHIP.get(c['handle']) or [0])[0]
    note = (('Printed on demand. Ships in about 2–7 business days plus transit. US shipping only. A flat US shipping fee of $%.2f is added at checkout (sales tax is calculated there too).' % (shp / 100.0) if shp else 'Printed on demand. Ships in about 2–7 business days plus transit. US shipping only. Shipping and sales tax are shown at checkout.') if c['physical'] else 'Instant digital download. Your download page appears right after payment is verified. No physical item ships, so there is no shipping fee.')
    dflt = {o['name']: o['values'][0] for o in c['options']}
    dv = next((v for v in c['variants'] if all(v['options'].get(k) == x for k, x in dflt.items())), None)
    if dv and dv['stripe_link'] and dv['price'] > 0:
        buy_href, buy_txt, buy_note, price_txt = dv['stripe_link'], 'Buy now · ' + money(dv['price']), 'Secure checkout by Stripe.', money(dv['price'])
    else:
        buy_href, buy_txt, buy_note, price_txt = '#', 'Buy now', '', (price_label(c) if len(c['variants']) > 1 else money(c['min_price']))
    billing = ('<p class="small muted" id="billing">Security product, sold by <b>Yaro Security</b>. Payments are billed as <b>YARO SECURITY</b>, which appears at checkout and on your card statement. Questions: <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a>.</p>' if c['brand'] == 'cyber'
               else '<p class="small muted" id="billing">Sold by <b>PNS Global LLC</b>. Payments are processed through our Stripe account, so checkout and your card statement currently read <b>YARO SECURITY</b>. Questions: <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a>.</p>')
    rel = [x for x in by_brand[c['brand']] if x is not c][:4]
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': c['title'], 'image': [img_abs(x['url'], 1200) for x in c['images'][:3]],
          'brand': {'@type': 'Brand', 'name': b[0]}, 'sku': c['variants'][0]['sku'] or c['handle'],
          'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'USD', 'lowPrice': c['min_price'], 'highPrice': c['max_price'], 'offerCount': len(c['variants']), 'availability': 'https://schema.org/InStock'}}
    desc = (c['seo'].get('description') or re.sub('<[^>]+>', ' ', c['description_html']))
    desc = re.sub(r'\s+', ' ', html.unescape(desc)).strip()
    shop_fb = c['shopify_url'] if FALLBACK_TO_SHOPIFY else ''
    s = head(f"{c['short']} · {b[0]} · {SITE}", desc, '../', f"p/{c['handle']}.html", img_abs(main_im['url'], 1200),
             f'<script type="application/ld+json">{json.dumps(ld).replace("</", "<\\/")}</script>')
    s += f'''<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="../c/{c['brand']}.html">{html.escape(b[0])}</a> / <span>{html.escape(c['short'])}</span></nav></div>
<section class="wrap pgrid"><div class="gallery"><div class="main"><img id="mainimg" src="{img(main_im['url'], 1000)}" alt="{html.escape(main_im.get('altText') or c['title'])}" width="1000" height="1000"></div><div class="thumbs">{gal}</div></div>
<div class="pinfo"><a class="chip" data-a="{b[2].lstrip('#')}" href="../c/{c['brand']}.html">{html.escape(b[0])}</a><h1>{html.escape(c['title'])}</h1>
<p class="pprice" id="price" aria-live="polite">{price_txt}</p>
<form id="buyform" data-fallback="{html.escape(shop_fb or '')}">{selects}
<a id="buy" class="btn buy" href="{buy_href}" data-stripe-link="{buy_href if buy_href != '#' else ''}" role="button">{buy_txt}</a>
<p class="small muted" id="buynote">{buy_note}</p></form>
{billing}
<p class="small muted policylinks">By buying you agree to our <a href="../terms.html">Terms &amp; Refunds</a>. See our <a href="../privacy.html">Privacy Policy</a>.</p>
<p class="ship">{note}</p>
<details open><summary>Description</summary><div class="desc">{c['description_html']}</div></details>
<details><summary>Shipping &amp; returns</summary><p>{'Made to order by our print partner. Defective, misprinted or damaged items are reprinted or refunded when reported within 30 days with a photo. Because each item is made for you, we cannot accept returns for size or color changes; check the size chart in the description.' if c['physical'] else 'Digital products download from a secure page that opens right after your payment is verified (bookmark it: it works for 30 days). If a file is damaged or will not open, email us and we will fix it or refund you.'} <a href="../shipping.html">Full policy</a></p></details>
</div></section>
<script type="application/json" id="variants">{vjson}</script>
{f'<section class="wrap sec"><div class="sh"><h2>More from {html.escape(b[0])}</h2></div><div class="grid">' + ''.join(card(x, '../') for x in rel) + '</div></section>' if rel else ''}'''
    write(f"p/{c['handle']}.html", s + foot('../'))

# ---------- info pages ----------
faq = [('How do I pay?', 'Checkout is handled by Stripe. You can pay with major cards, and Apple Pay or Google Pay where your device supports it. We never see or store your card number.'),
 ('Do you sell physical items?', 'Not right now. AlphaPath Shop sells instant digital downloads only: spreadsheets, PDF workbooks, journals and kits. Nothing ships.'),
 ('What format are the files?', 'Each product page lists its format. Spreadsheets are .xlsx files with no macros, tested in LibreOffice; Excel and Google Sheets have not been tested for every product. Journals, workbooks and checklists are PDFs you can print at home. Multi-file products come as one .zip file.'),
 ('How do digital downloads work?', 'After you pay, Stripe sends you straight to our secure download page. We verify the payment with Stripe before any file is released, and each download link works for 10 minutes. Bookmark the page: you can come back to it for 30 days and get fresh links.'),
 ('I paid but did not get my download', 'Open the page Stripe sent you to after payment and refresh it. If that fails, email yarosimpro@gmail.com with your Stripe receipt and we will resend your file.'),
 ('What name will appear on my receipt and card statement?', 'Security products are sold by Yaro Security. All other products are sold by PNS Global LLC. Payments are processed through our Stripe account, so checkout, your Stripe receipt and your card statement currently read YARO SECURITY for every order. If you are unsure about a charge, email yarosimpro@gmail.com.'),
 ('Can I share or resell the files?', 'Files are for your own personal or business use. Please do not resell or redistribute them.'),
 ('Is this tax, legal or financial advice?', 'No. Our tax, rental, budget and bid tools are templates and estimates for education and record keeping. Confirm current rules with a qualified professional before you file or sign anything.'),
 ('Which Bible translation do the faith journals use?', 'Our faith journals quote the King James Version (KJV), which is in the public domain, with the reference printed next to each verse.')]
fq = head(f'FAQ · {SITE}', 'Answers about checkout, instant digital downloads, file formats and refunds at AlphaPath Shop.', '', 'faq.html')
fq += '<section class="wrap sec narrow"><h1>Frequently asked questions</h1>' + ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in faq) + '</section>'
fq = fq.replace('</head>', '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}) + '</script></head>', 1)
write('faq.html', fq + foot(''))
sh = head(f'Delivery & refunds · {SITE}', 'How instant digital delivery works at AlphaPath Shop, and our refund policy for damaged files.', '', 'shipping.html')
sh += '''<section class="wrap sec narrow prose"><h1>Delivery &amp; refunds</h1>
<h2>Instant digital delivery</h2><p>Everything in the shop is a digital download, so nothing ships and there is no shipping fee. Right after payment, Stripe redirects you to a secure download page. We confirm the payment with Stripe first; only then are your files released through short-lived links (10 minutes each). The page works for 30 days, so bookmark it.</p>
<h2>If something goes wrong</h2><p>If a file is damaged, will not open, or the download page does not load, email <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a> with your Stripe receipt and we will fix it or refund you. Refunded orders lose access to the download page.</p>
<h2>Use of files</h2><p>Files are for your own personal or business use and may not be resold or redistributed.</p>
<h2>Orders placed before December 16, 2026</h2><p>If you bought a printed item from us earlier, it is still covered: email a photo of any damaged or misprinted item within 30 days of delivery and we will reprint or refund it.</p></section>'''
write('shipping.html', sh + foot(''))
th = head(f'Thank you · {SITE}', 'Your order is confirmed.', '', 'thanks.html')
th = th.replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"')
th += '<section class="wrap sec narrow center"><h1>Your order is confirmed 🎉</h1><p class="lede">Thank you! Your payment went through and Stripe is emailing your receipt.</p><p><b>Digital downloads</b> open on their own secure download page right after payment (bookmark it: it works for 30 days). If you ended up here and need your file, email <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a> with your Stripe receipt.</p><a class="btn" href="index.html#shop">Keep shopping</a></section>'
write('thanks.html', th + foot(''))
nf = head(f'Page not found · {SITE}', 'This page does not exist.', '/alphapath-shop/', '404.html')
nf += '<section class="wrap sec narrow center"><h1>Page not found</h1><p>That page wandered off.</p><a class="btn" href="/alphapath-shop/index.html">Back to the shop</a></section>'
write('404.html', nf + foot('/alphapath-shop/'))

# ---------- sitemap/robots ----------
today = datetime.date.today().isoformat()
urls = ['', 'faq.html', 'shipping.html', 'privacy.html', 'terms.html'] + [f'c/{k}.html' for k in order] + [f"p/{c['handle']}.html" for c in catalog]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{BASE_URL}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls) + '</urlset>\n')
write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n')
write('.nojekyll', '')
print('products', len(catalog), 'brands', len(order), 'variants', sum(len(c['variants']) for c in catalog),
      'paid variants', sum(1 for c in catalog for v in c['variants'] if v['price'] > 0))

# ---------- v9: retired-page stubs (old physical product URLs and old collection URLs keep working; noindex) ----------
IMG_REL = '../'
live_handles = {c['handle'] for c in catalog}
stub_body = '<section class="wrap sec narrow center"><h1>%s</h1><p class="lede">%s</p><a class="btn" href="../index.html#shop">See instant downloads</a></section>'
n_stub = 0
for a_ in ARCHIVED if DIGITAL_ONLY else []:
    if a_['handle'] in live_handles: continue
    t = head(f"{a_['title']} · {SITE}", 'This item is no longer sold. AlphaPath Shop now sells instant digital downloads.', '../', f"p/{a_['handle']}.html")
    t = t.replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"')
    write(f"p/{a_['handle']}.html", t + stub_body % ('This item is no longer available', html.escape(a_['title']) + ' was a printed item. AlphaPath Shop now sells instant digital downloads only: workbooks, journals, spreadsheets and kits.') + foot('../')); n_stub += 1
OLD_COLLECTIONS = ['alphapath-essentials', 'clementine-moss', 'cyber-security-101', 'family-table-farms', 'felix-x', 'gracedaily', 'mypathwayusa', 'okafor-family-stories', 'operatorforge', 'stories-that-heal', 'the-steady-room', 'world-foods', 'yaro-security']
for k in OLD_COLLECTIONS + [k for k in CATEGORIES if k not in order]:
    if k in order: continue
    t = head(f'Collection moved · {SITE}', 'This collection moved. Browse AlphaPath Shop instant downloads.', '../', f'c/{k}.html')
    t = t.replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"')
    write(f'c/{k}.html', t + stub_body % ('This collection moved', 'Browse all our instant downloads by category.') + foot('../')); n_stub += 1
print('v9 digital-only:', DIGITAL_ONLY, 'archived physical', len(ARCHIVED), 'stubs', n_stub)
