# v9.1 QA (ALEX standard) 2026-12-16
Scope: Simon approvals Dec 16 5:58 AM ET ("test purchse without money, auto tax all, turn off hidden payment links, use according to product line yaro security is for security related products and pns is all other") and 5:59 AM ET ("delete leftowvers on github and privacy and terms pages are good").

Stripe (live acct_1RgFh9EJtdifHfsd), verified by re-listing all 588 payment links:
- Automatic tax ON for 21/21 active AlphaPath digital links (11 older ones switched on).
- 372 active physical-item links deactivated (active=false, none deleted); list in ops/deactivated-physical-links-2026-12-16.json. 0 active links still collect a shipping address. One archived item's link (Harper cutting board) was already inactive. Other stores' links (InvoiceChaser, Yaro Security site, Exodus Music, Family Table Farms, Steady Room, etc.) untouched.
- Statement descriptor "PNS GLOBAL" set on payment_intent_data.statement_descriptor of the 20 non-security digital links. Card payments cannot use a full per-payment descriptor (Stripe docs: cards accept only a suffix, shown after the account prefix "YARO SECUR"), so card statements still read YARO SECURITY. Account settings unchanged.

Site:
- Product pages: security product (First Blue-Team Home Lab) says "Security product, sold by Yaro Security... billed as YARO SECURITY"; the other 20 say "Sold by PNS Global LLC. Payments are processed through our Stripe account, so checkout and your card statement currently read YARO SECURITY."
- FAQ billing answer updated the same way.
- privacy.html and terms.html: approved by Simon; no draft markers existed on the pages. Only factual edits: seller by product line, digital-only wording (physical/Printify/shipping-address text removed), "Shipping & returns" link text -> "Delivery & refunds", earlier printed orders kept covered. Last updated Dec 16, 2026.
- Blue-team PDF: "(c) 2026 PNS Global LLC" -> "(c) 2026 Yaro Security" (one line, text diff shows only that line); uploaded to Worker KV, read-back SHA-256 e1353b6f... matches. Contact email pnsgloballlc@gmail.com left as is.
- The 10 V7-SHIP products already say PNS Global LLC (correct). Other older files carry no seller name.
- .github removed locally so it does not come back.

Checks (headless Chrome 390 px and 1440 px, 13 pages x 2): all 200, 0 console/CSP errors, 0 broken images, 0 horizontal overflow. 116 HTML files, 0 broken local links (2 flagged are absolute anchors on 404.html, valid live). CSP meta on 116/116. 21/21 Buy links.
Scores: Links 9.5 | Buy 10 | Images 9 | Mobile 9.5 | Console 10 | Content 9 | Delivery 9 (live paid/$0 download still untested until the free test runs). Overall 9.3.
