# Go-live status

Updated December 16, 2026, after Simon approved go-live and created the remaining Stripe payment links. This file does not merge the pull request. Simon merges it.

The public site at https://yarosim.github.io/alphapath-shop/ stays the old shop until this pull request is merged into the branch GitHub Pages publishes.

## Done

### Niche, name, and prices

Approved by the go-live decision.

- Niche: naturalization interview study tools. Not the TemplatesOnStore small-business templates.
- Name: **AlphaPath**. Tagline: “Study tools for the naturalization interview.”
- Colors: paper `#f4efe6`, navy `#1e3a5f`, gold `#8a5a16`.
- Prices on the live payment links: checklist $0, civics kit $12, interview binder $9, reading and writing drill $8, 65/20 pack $7, bundle $29.

### Payment links on the buy buttons

Every paid button is an `https://buy.stripe.com/` link. There is no `data-checkout="TODO"` button.

| Product | Price | Payment link |
| --- | --- | --- |
| 2025 Civics Study Kit | $12 | https://buy.stripe.com/eVqaEXc2w0OMdrYbzC2Jk0U |
| N-400 Interview Day Binder | $9 | https://buy.stripe.com/3cI28raYs696afMavy2Jk0S |
| Reading and Writing Drill | $8 | https://buy.stripe.com/4gM7sLfeIapm5Zwavy2Jk1g |
| 65/20 Civics Study Pack | $7 | https://buy.stripe.com/9B68wP2rWcxudrY0UY2Jk1h |
| Pathway Bundle | $29 | https://buy.stripe.com/dRmaEX5E81SQ5ZwfPS2Jk1i |

HTTP HEAD on December 16, 2026 returned 200 for all five.

The $8, $7, and $29 links use Stripe’s hosted confirmation. They do not send the buyer back to this website. The file is still released the same way as the $12 kit and the $9 binder: the shop confirms the payment with Stripe, then the download page gives the buyer the file. Each link is short-lived. The page works for 30 days. Stripe also emails a receipt. The product pages, delivery page, FAQ, and terms say this.

The $12 and $9 links open that download page from Stripe, which is how those two already worked.

### Old payment links

Simon deactivated the payment links for the products this branch removes (1099, landlord, wedding, home daycare, faith, homestead, blue-team, family journal, boundaries, snow pricers, GovCon, and CleanBid). The list that was here is no longer a to-do.

### Email

Kit is not connected, on purpose for this launch. The homepage has no email form. The free checklist is a button, “Download the free checklist,” linking to `products/interview-morning-checklist.pdf`. There is no `data-signup="TODO"` form.

### Seller line

Unchanged, and still what the pages say:

- These study tools are sold by **PNS Global LLC**.
- Checkout and the card statement show **YARO SECURITY**.
- Contact: **yarosimpro@gmail.com**.

## Still true after merge

GitHub Pages will serve these files to anyone who knows the path:

- `/products/pathway-bundle-contents.pdf`

The two paid PDFs (`reading-writing-drill.pdf`, `sixty-five-twenty-study-pack.pdf`) were removed from this folder on December 28, 2026, so they can no longer be downloaded without paying. Build them locally with `tools/build_pdfs.py`; `.gitignore` keeps them out of the site.

`robots.txt` asks crawlers not to index them. That does not block a direct download. Buyers are pointed at Stripe, and the copy they should use is the one the download page releases after payment. The free checklist is meant to stay public.

`pathway-bundle-contents.pdf` is a packing list, not the four study files. The $29 link has to be the one that delivers those four files.

The 65/20 PDF transcribes USCIS form M-1778 (09/25) as fetched on December 16, 2026. Current officials are blank. If USCIS changes the list, regenerate `products/sixty-five-twenty-study-pack.pdf` and replace the file on the download page.

## Not done, and not part of this launch

- No Kit form, and no email has been sent.
- No analytics, Search Console, Pinterest, X, or YouTube post.
- This pull request is not merged. Simon merges it when the new shop should replace the live one.
