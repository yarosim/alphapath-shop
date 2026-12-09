# QA, ALEX standard (v1, then v2)
v1 7.8/10: white-on-white hero tees, mobile hero image-first (text pushed below fold), nav clipped on mobile, raw myshopify URLs in descriptions, invalid size/color combos not handled, "Printed in USA*" unexplained.
v2 9.1/10 (all v1 issues fixed): 117 product pages + 13 brand pages + FAQ (FAQPage JSON-LD) + Shipping/Returns + Thanks + 404 + sitemap (133 URLs) + robots. Product JSON-LD, OG tags, canonical.
Checks passed: 0 broken images across 141 home images; 0 JS errors (desktop/mobile/product); no horizontal overflow at 390px; category filter, search, brand and sort work; variant price updates ($24.99 to $28.99 at 3XL); invalid combos auto-disable; skip link, focus rings, labels, alt text, reduced motion.
Remaining gaps: color selection doesn't swap the image (Shopify variant media isn't assigned); Stripe links are placeholders (falling back to Shopify); no Lighthouse run; uses Shopify CDN images (hot-linked).
