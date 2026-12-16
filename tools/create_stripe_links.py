#!/usr/bin/env python3
"""RETIRED. Do not create Stripe links from the old catalog.

Payment links for the citizenship rebrand are listed in GO-LIVE.md.
This script used to create a link for every variant in data/catalog.json.
"""
import sys
sys.exit("create_stripe_links.py is retired. Read GO-LIVE.md before creating any Stripe payment link. Do not run this against the old catalog.")

"""Create Stripe Products, Prices and Payment Links for every paid variant in data/catalog.json.
DRY RUN BY DEFAULT. Nothing is created unless you pass --live AND set STRIPE_SECRET_KEY.
Needs Simon's approval before any live run (creates objects in his Stripe account).

  python3 tools/create_stripe_links.py                 # dry run: prints the plan + counts
  STRIPE_SECRET_KEY=rk_live_... python3 tools/create_stripe_links.py --live [--limit 5]
Optional: STRIPE_SHIPPING_RATES=shr_123,shr_456  (shipping rate IDs to offer on physical items)
Writes data/stripe-links.json {shopify_variant_gid: payment_link_url}; rerun build.py afterwards.
Re-runnable: variants already in stripe-links.json are skipped; idempotency keys prevent duplicates.
"""
import json, os, sys, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SITE = 'https://yarosim.github.io/alphapath-shop/'
LIVE = '--live' in sys.argv
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
cat = json.load(open(os.path.join(ROOT, 'data', 'catalog.json')))
out_path = os.path.join(ROOT, 'data', 'stripe-links.json')
done = json.load(open(out_path)) if os.path.exists(out_path) else {}
pmap_path = os.path.join(ROOT, 'data', 'printify-map.json')
pmap = json.load(open(pmap_path)) if os.path.exists(pmap_path) else {}
KEY = os.environ.get('STRIPE_SECRET_KEY', '')
RATES = [r for r in os.environ.get('STRIPE_SHIPPING_RATES', '').split(',') if r]

def flat(d, prefix=''):
    items = []
    for k, v in d.items():
        key = f'{prefix}[{k}]' if prefix else k
        if isinstance(v, dict): items += flat(v, key)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                if isinstance(x, dict): items += flat(x, f'{key}[{i}]')
                else: items.append((f'{key}[{i}]', x))
        else: items.append((key, v))
    return items

def api(path, data, idem):
    req = urllib.request.Request('https://api.stripe.com/v1/' + path, data=urllib.parse.urlencode(flat(data)).encode(),
        headers={'Authorization': 'Bearer ' + KEY, 'Idempotency-Key': idem})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)

plan = [(c, v) for c in cat for v in c['variants'] if v['price'] > 0]
todo = [(c, v) for c, v in plan if v['id'] not in done]
print('catalog products: %d | paid variants: %d | already linked: %d | to create: %d' % (len(cat), len(plan), len(plan) - len(todo), len(todo)))
print('physical links: %d (US shipping address collected) | digital links: %d | stripe products: %d' % (
    sum(1 for c, v in plan if c['physical']), sum(1 for c, v in plan if not c['physical']), len({c['shopify_id'] for c, v in plan})))
if not LIVE:
    for c, v in todo[:6]: print('  DRY %-50s | %-24s | $%.2f' % (c['short'][:50], v['title'][:24], v['price']))
    print('Dry run only. Nothing was created.'); sys.exit(0)
if not KEY.startswith(('sk_', 'rk_')): sys.exit('Set STRIPE_SECRET_KEY (restricted key: Products, Prices, Payment Links write) to run live.')
prod_ids = {}
for n, (c, v) in enumerate(todo[:LIMIT] if LIMIT else todo):
    pid = prod_ids.get(c['shopify_id'])
    if not pid:
        pr = api('products', {'name': c['title'][:250], 'images': [i['url'] for i in c['images'][:8]],
                 'url': SITE + 'p/' + c['handle'] + '.html', 'shippable': 'true' if c['physical'] else 'false',
                 'metadata': {'shopify_product_id': c['shopify_id'], 'handle': c['handle'], 'brand': c['brand']}}, 'prod-' + c['shopify_id'])
        pid = prod_ids[c['shopify_id']] = pr['id']
    price = api('prices', {'product': pid, 'currency': 'usd', 'unit_amount': int(round(v['price'] * 100)), 'nickname': v['title'][:100],
                'metadata': {'shopify_variant_id': v['id'], 'sku': v['sku'] or ''}}, 'price-' + v['id'])
    meta = {'shopify_variant_id': v['id'], 'sku': v['sku'] or '', 'handle': c['handle'], 'variant': v['title'][:200]}
    meta.update({k: str(x) for k, x in pmap.get(v['id'], {}).items()})
    link = {'line_items': [{'price': price['id'], 'quantity': 1, 'adjustable_quantity': {'enabled': 'true', 'minimum': 1, 'maximum': 10}}],
            'after_completion': {'type': 'redirect', 'redirect': {'url': SITE + 'thanks.html'}}, 'metadata': meta}
    if c['physical']:
        link['shipping_address_collection'] = {'allowed_countries': ['US']}
        if RATES: link['shipping_options'] = [{'shipping_rate': r} for r in RATES]
    pl = api('payment_links', link, 'plink-' + v['id'])
    done[v['id']] = pl['url']
    json.dump(done, open(out_path, 'w'), indent=1)
    print('%d: %s / %s -> %s' % (n + 1, c['short'][:40], v['title'][:20], pl['url'])); time.sleep(0.15)
print('Done. Now run: python3 build.py')
