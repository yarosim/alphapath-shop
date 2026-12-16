# Audit of AlphaPath Shop before this rebrand

Audited December 16, 2026. The live page fetched that day was https://yarosim.github.io/alphapath-shop/index.html. The repository on `main` matched that page. This file describes that shop. The rest of this branch replaces it.

## What it sold

The homepage said “21 products · 8 categories” and described itself as instant downloads: 1099 taxes, rental ledgers, budgets, prayer journals, civics prep, and bid kits.

`data/live-catalog.json` listed the same 21 digital products. Every row had `units_sold` set to `0`. That is the catalog field, not a Stripe sales report. No sales totals were in the repository.

| Category on the homepage | Products and prices |
| --- | --- |
| Money, Tax & Budget | 1099 Tax-Ready Workbook $17; 1099 Tax-Ready Bundle $29; Landlord Ledger $19; Landlord Ledger + Lease-Ready Pack $39; Wedding Budget & Planner Workbook $12; Wedding Planner Bundle $24; Home Daycare Desk Workbook $19; Home Daycare Desk Bundle $34 |
| Faith & Scripture | Near to the Brokenhearted $7; 30-Day Morning Prayer Journal, KJV (GraceDaily) $9 |
| Homestead Records | Homestead Livestock Record Book $9 |
| Cyber Security Skills | First Blue-Team Home Lab: 30-Day Workbook $12 |
| Family Heritage | Family Story Interview Journal $9 |
| Calm & Boundaries | The Steady Room Boundaries Workbook $9 |
| Planners & Business Tools | Snow Contract Pricer 2026-27 Season Pass $39; Snow Contract Pricer Team $99; First Federal Bid Readiness Kit $29; CleanBid Commercial Bid Kit $29; CleanBid Pro $49 |
| Citizenship Prep | N-400 Interview Day Binder $9; 2025 Citizenship Civics Test Study Kit $12 |

The “Editor’s picks” section was an empty grid. The line under it said “One standout per category while sales data builds.”

`README.md` still described a print-on-demand merch shop fulfilled by Printify. The pages themselves said the shop was digital-only. `QA.md` (December 16, 2026) records that physical-item Stripe links were deactivated and that privacy and terms had been rewritten for digital products.

The repo also held 88 HTML files under `p/`. The sitemap listed 21 of them. The other 67 were leftover merch pages (shirts, mugs, posters, and similar) that the homepage no longer linked. `QA.md` says those physical payment links were set inactive and were not deleted.

## Checkout and delivery

Checkout is Stripe Payment Links (`https://buy.stripe.com/...`). There is no Gumroad, PayPal button, or Shopify checkout on the pages. A product with a link used an anchor such as `href="https://buy.stripe.com/3cI28raYs696afMavy2Jk0S"` on the N-400 binder.

On December 16, 2026, HTTP HEAD requests to the binder link and the civics-kit link (`https://buy.stripe.com/eVqaEXc2w0OMdrYbzC2Jk0U`) both returned 200. The other 19 live digital links were not requested one by one during this audit. They are listed in `GO-LIVE.md` because this branch removes those products.

Delivery, from `shipping.html` and `privacy.html`:

- Nothing ships. There is no shipping fee.
- After payment, Stripe redirects to a download page.
- A Cloudflare Worker confirms the payment with Stripe before releasing the file.
- Each download link lasts 10 minutes. The page works for 30 days.
- The shop does not see the card number.

Seller line on the digital pages: security products are sold by Yaro Security; everything else is sold by PNS Global LLC. Payments use the Stripe account, so checkout and the card statement show **YARO SECURITY**. `QA.md` says the account prefix on cards is “YARO SECUR” and a full per-payment descriptor is not available for card charges. Only the blue-team workbook was labeled a security product. The other 20 digital products were labeled PNS Global LLC.

Contact address on the pages: yarosimpro@gmail.com.

## SEO

Present and working as files:

- `robots.txt` allowed all crawlers and pointed at the sitemap.
- `sitemap.xml` listed the homepage, FAQ, delivery, privacy, terms, 8 category pages, and the 21 digital products. It did not list the 67 merch pages or `thanks.html`.
- Product pages had a canonical URL, a meta description, Open Graph title and description, `twitter:card`, and `Product` JSON-LD.
- The homepage had a canonical URL and Open Graph tags.

Problems:

- The homepage meta description was cut off mid-word: “Payment-verified delive”. It was 158 characters and did not finish the sentence. The same cut-off string was the Open Graph description.
- The homepage Open Graph image was the 1099 workbook cover, so a share of the shop looked like a tax product.
- The title and the hero tried to cover eight unrelated categories at once.
- Category pages existed, which split the shop further.
- `thanks.html` was `noindex`. The main shop pages were indexable.
- No analytics script was on the pages. The Content-Security-Policy meta tag limited scripts, styles, and images to the site plus Printify image hosts.

## Mobile

`assets/style.css` had a viewport-aware layout: the hero became one column under 860px, and product grids went to two columns under 480px. Focus outlines and a skip link were present.

At `max-width: 700px` the stylesheet hid main-nav links from the third onward (`.nav nav a:nth-child(n+3){display:none}`) and, in a later rule, from the third onward again. FAQ and Delivery disappeared. There was no menu button to get them back.

## Speed

Measured from the git tree that was live in the repo, not from a Lighthouse run. No lab speed score was collected against the public URL.

- Working tree about 49 MB.
- 435 files under `assets/img/`.
- Largest images were about 444 KB to 471 KB (for example `assets/img/12198091764403687096_2048.webp` at 470,698 bytes).
- `index.html` was 31,555 bytes. `assets/style.css` was 9,653 bytes. `assets/app.js` was 3,956 bytes.
- The homepage also pulled several product images, including WebP photos and SVG covers.

The page weight was the image library, including merch photos the homepage no longer used.

## Links

A local scan of `href` and `src` in the HTML found no missing relative files. Nineteen references were reported missing only because `404.html` uses root-absolute paths such as `/alphapath-shop/assets/style.css`. Those paths are correct on GitHub Pages and are not files relative to the repo root.

Stripe links that were checked responded. Printify image hosts were allowed by the Content-Security-Policy. This audit did not open every historical merch page in a browser.

## What was stale

The shop was eight catalogs in one header. The money, tax, rental, daycare, snow-pricing, and bid-kit products sit on the same buyer as a small-business template shop (bookkeeping, pricing calculators, business planners). The faith, farm, family, boundaries, and cybersecurity workbooks were a second, unrelated set. Citizenship was two products inside that mix. The merch HTML was still in the repo after the shop had stopped selling it. The homepage description was unfinished, and the editor’s-picks row was empty.
