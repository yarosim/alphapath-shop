# v9 QA (ALEX standard) 2026-12-16
Scope: digital-only storefront (Simon, Dec 16: only products that can be delivered autonomously with $0 new spend). Physical Printify items hidden (archived, not deleted). 10 already-built money/business products migrated from the closing Shopify store (V7-SHIP, gated Dec 8, publish approved by Simon pt268u) onto Stripe + the alphapath-delivery Worker.

## Catalog
- Listed: 21 digital products (11 existing + 10 new), 8 categories (new: Money, Tax & Budget). 21/21 Buy buttons carry a unique live Stripe link; 21/21 links return HTTP 200.
- Hidden: 67 physical items -> data/archived-physical.json (handle, title, Stripe links, Printify id). Undo: DIGITAL_ONLY = False in build.py and rebuild. Old product URLs (67) and 13 old collection URLs now show a noindex "no longer available" page with a link to the downloads, so old links and pins do not 404.
- New products' delivery: 10 zips uploaded to Worker KV, SHA-256 of each read-back matches the box file (10/10). Worker catalog now 21 prices -> 21 skus; unit tests 23/23 pass on the new code; deployed bindings unchanged (FILES, REQUIRE_LIVE, RL, SIGNING_KEY, STRIPE_API_KEY); /health 200.

## Checks (headless Chrome, 390 px and 1440 px)
- Pages tested: home, 2 categories, 3 product pages (1 new money, 1 existing faith, 1 new tools), FAQ, Delivery, Privacy, Terms, Thanks, 1 archived product stub, 1 old collection stub: 26 loads, all 200, 0 console errors or CSP violations, 0 broken images (cover SVGs included), 0 horizontal overflow.
- Static link check: 116 HTML files, 0 broken local links (the only 2 flagged are /alphapath-shop/ absolute anchors on 404.html, valid on GitHub Pages).
- CSP meta on 116/116 HTML pages (same policy as v8, no unsafe-inline).
- Filters: fixed a pre-existing bug (v8 too) where category/search filters set hidden but cards stayed visible (.card display:flex beat [hidden]). Now: Money filter shows 8, search "prayer" shows 1, empty-state message shows on no match.
- Sitemap: 34 URLs (home, FAQ, Delivery, Privacy, Terms, 8 categories, 21 products); stubs are noindex and not in the sitemap.

## Scores
Links 9.5 | Buy buttons 10 | Images 9 (new covers are SVG wrappers around WebP because the GitHub connector writes text only; social og:image for those 10 is SVG, which some networks do not preview) | Mobile 9.5 | Console 10 | Delivery 9 (paid live download path still untested; needs the approved $7 test) | Content 9 (disclaimers present; new files say "made by PNS Global LLC" while billing reads YARO SECURITY)
Overall 9.3

## Open (need Simon)
- Security-gate item 4: automatic tax still OFF on the 11 older digital links (ON for the 10 new ones); live paid download path untested until the approved $7 test runs.
- Seller name: new files credit PNS Global LLC; checkout/billing shows YARO SECURITY.
- Physical Stripe payment links are still active in Stripe (only hidden from the shop). Deactivating them is a Stripe change: Simon's call.
