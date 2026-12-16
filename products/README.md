# Product files

These PDFs were built for the citizenship storefront.

| File | Role |
| --- | --- |
| `interview-morning-checklist.pdf` | Free lead magnet. Linked from the home page. |
| `reading-writing-drill.pdf` | Source PDF for the $8 drill. Buyers get the file from the Stripe download page, not from this folder. |
| `sixty-five-twenty-study-pack.pdf` | Source PDF for the $7 pack. Buyers get the file from the Stripe download page, not from this folder. |
| `pathway-bundle-contents.pdf` | Packing list only. The $29 bundle link must deliver the four study files, not this sheet. |

The $12 civics kit and the $9 interview binder are delivered by the Stripe links already on their product pages. Those binaries are not in this folder.

GitHub Pages publishes every file in the branch it serves. The two paid PDFs and the packing list are still at public paths. `robots.txt` asks crawlers not to index those three paths. It does not block a direct download. Buyers are sent to Stripe, and the file they should receive is the one the download page releases after payment.

Rebuild with `python3 tools/build_pdfs.py` (needs `reportlab`).
