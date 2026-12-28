# Security Policy

This repository publishes the AlphaPath shop (https://yarosim.github.io/alphapath-shop/). It is a static GitHub Pages site. Paid study files are delivered by Stripe, not stored at public paths.

## Reporting a vulnerability
Please use GitHub's private vulnerability reporting: **Security tab > Report a vulnerability**. You can also email pnsgloballlc@gmail.com with the subject "Security report". Please don't open a public issue.
We aim to acknowledge reports within 7 days and to fix confirmed issues on the live site within 14 days.

## Controls
- No secrets in this repository. Checkout uses Stripe Payment Link URLs, which are public by design.
- Dependabot updates GitHub Actions.
- CodeQL analyzes the site JavaScript.
- Content-Security-Policy is set with a meta tag, because GitHub Pages cannot set response headers.
