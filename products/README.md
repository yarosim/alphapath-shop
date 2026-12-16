# Product files

These PDFs were built for the citizenship storefront.

| File | Role |
| --- | --- |
| `interview-morning-checklist.pdf` | Free lead magnet. Linked from the home page. |
| `reading-writing-drill.pdf` | Paid file for the reading and writing drill. Checkout is not connected. |
| `sixty-five-twenty-study-pack.pdf` | Paid file for the 65/20 pack. Checkout is not connected. |
| `pathway-bundle-contents.pdf` | Packing list for a future bundle payment link. Not the study files themselves. |

The $12 civics kit and the $9 interview binder are delivered by the Stripe links already on their product pages. Those binaries are not in this folder.

GitHub Pages publishes every file in the branch it serves. Before this shop goes live, take the two paid PDFs and the bundle packing list off the published branch, or accept that anyone who knows the URL can download them. `robots.txt` asks crawlers not to index those three paths. It does not block a direct download.

Rebuild with `python3 tools/build_pdfs.py` (needs `reportlab`).
