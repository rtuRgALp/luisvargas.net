# Luis Vargas catalogs & shopping guides

Static site for **https://luisvargas.net**, hosted on GitHub Pages.

- `/`: introduction, collection directory, and active Babylist registry CTA.
- `/baby/` (also reachable at `/baby`): all 113 products in 12 categories, keyword and category filters, retailer links, affiliate disclosure, and downloadable catalog.
- `/downloads/baby-registry-catalog.pdf`: 20-page catalog with 113 interactive selection boxes. Product links return to the matching HTML entry, where the affiliate retailer link lives. The PDF's existing “Check price on Amazon” labels route through these entries.

## Requirements and commands

Python 3.10+ builds and tests the site with the standard library. Node.js 22+ and npm install the pinned formatter. No runtime services or credentials are needed.

```sh
npm ci
npm run dev          # http://127.0.0.1:4173
npm run build        # generated static files in dist/
npm test            # all publishing checks
python3 -m unittest discover -s tests -p test_site.py -k test_local_links_and_anchors_resolve
npm run lint        # formatting check
npm run format      # apply formatting
```

Commit `package-lock.json` with dependency changes. `dist/` is generated and ignored. The Pages workflow runs formatting checks, tests, and the build before deployment on every push to `main`.

## Source layout

- `scripts/build.py`: page templates and static generation.
- `src/products.json`: public product names, descriptions, categories, retailer links, and stable IDs.
- `src/assets/`: stylesheet, progressive-enhancement filters, favicon.
- `src/downloads/`: reviewed distribution PDF.
- `tests/`: product completeness, link integrity, registry CTA, publishing boundary checks.
- `.github/workflows/pages.yml`: automated GitHub Pages publishing.

The build is intentionally dependency-free. All catalog content is pre-rendered, so it works without JavaScript; JavaScript adds filters. Browser forms, analytics, and remote fonts are not used. New category collections can be added as additional static routes and linked from the homepage. Preserve product IDs so downloaded guide links keep working.

To regenerate the distribution PDF from a revised original, install `pypdf` in a Python virtual environment, then run:

```sh
python scripts/prepare_download.py /absolute/path/to/baby-registry-catalog.pdf
```

The original catalog is kept outside this public repository. The script changes its 113 retailer link destinations to website product anchors and preserves the document fields. Recheck the PDF visually after regeneration. Build/test do not require `pypdf`.

## Custom domain

The repository's GitHub Pages custom domain is `luisvargas.net`. Squarespace remains the registrar and DNS provider. Replace the old domain-level Babylist forwarding rule with the following web records while preserving email and verification records:

| Type | Host | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | rturgalp.github.io |

Enable **Enforce HTTPS** in Pages when GitHub's certificate is ready. The existing Babylist registry remains live at https://my.babylist.com/ogeeda-vargas and is linked prominently on both pages. The previous blanket redirect must be removed for the homepage and `/baby/` to load.

Reference: https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site

## Publishing safety

Only this website directory belongs in the public repository. Registry captures, original exports, account data, local evidence, and credentials in the parent workspace must not be committed. Product details reflect the supplied catalog rather than real-time retailer inventory. Prices and availability are checked at the retailer.
