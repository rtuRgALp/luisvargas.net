"""Build a portable, dependency-free static site for GitHub Pages."""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
PRODUCTS = json.loads((ROOT / 'src/products.json').read_text())
CATEGORIES = list(dict.fromkeys(p['category'] for p in PRODUCTS))
REGISTRY = 'https://my.babylist.com/ogeeda-vargas'
esc = html.escape


def shell(title, description, path, body, catalog=False):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}">
<link rel="canonical" href="https://luisvargas.net{path}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="https://luisvargas.net{path}">
<meta name="theme-color" content="#193f36"><link rel="icon" href="{'../' if catalog else ''}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{'../' if catalog else ''}assets/style.css">
{'<script src="../assets/catalog.js" defer></script>' if catalog else ''}</head>
<body><a class="skip" href="#main">Skip to content</a><div class="masthead"><header><a class="brand" href="{'../' if catalog else './'}" aria-label="Luis Vargas home"><span class="brand-mark" aria-hidden="true">lv.</span><span>Luis Vargas<span class="brand-sub">CATALOGS &amp; SHOPPING GUIDES</span></span></a><nav aria-label="Main navigation"><a href="{'./' if catalog else 'baby/'}" {'aria-current="page"' if catalog else ''}>Baby essentials</a><a class="nav-registry" href="{REGISTRY}">Visit our registry</a></nav></header></div>
{body}
<footer><div><a class="footer-brand" href="{'../' if catalog else './'}">luisvargas.net</a><p>Thoughtful finds. Practical guides.</p></div><div><p>As an Amazon Associate I earn from qualifying purchases.</p><p>Retailer links may earn a commission. Prices and availability can change.</p></div></footer></body></html>'''


def home():
    return shell('Luis Vargas | Curated catalogs & shopping guides', 'Curated product catalogs and practical shopping guides to help you discover and compare products. Starting with baby and parenting essentials.', '/', f'''
<main id="main"><section class="hero"><div class="hero-copy"><p class="eyebrow">A LITTLE LESS SEARCHING. A LITTLE MORE CLARITY.</p><h1>Thoughtful finds<br>for everyday life.</h1><p class="intro">Curated product catalogs and practical shopping guides to help you discover, compare, and choose with a little more confidence.</p><a class="button" href="baby/">Explore baby essentials</a><p class="hero-note">Starting with the things that welcome a little one.</p></div><div class="hero-art" aria-hidden="true"><div class="art-orbit"></div><div class="art-card"><span class="tiny-label">THE FIRST COLLECTION</span><svg viewBox="0 0 300 210" fill="none"><path d="M72 102h156l-17 66H90z" fill="#d5b790" stroke="#193f36" stroke-width="3"/><path d="M77 102c0-45 29-74 73-74v74" fill="#e9dcc9" stroke="#193f36" stroke-width="3"/><path d="M150 28c44 0 73 29 73 74M150 28c-23 13-35 37-35 74m35-74c23 13 35 37 35 74M100 168l-8 18m110-18 8 18M75 188h150" stroke="#193f36" stroke-width="3" stroke-linecap="round"/><path d="M92 123h116m-120 16h116m-111 16h107" stroke="#a88761" stroke-width="2"/></svg><span class="art-title">Small beginnings.<br>Considered essentials.</span><span class="art-caption">BABY &amp; PARENTING</span></div><div class="art-leaf leaf-one"></div><div class="art-leaf leaf-two"></div></div></section>
<section class="collections" aria-labelledby="collections-title"><div class="section-heading"><div><p class="eyebrow">THE COLLECTIONS</p><h2 id="collections-title">A useful place to begin.</h2></div><p>Organized by category.<br>Made for real-life decisions.</p></div><a class="collection-card" href="baby/"><div class="collection-icon" aria-hidden="true">b.</div><div><span class="eyebrow">BABY &amp; PARENTING</span><h3>Baby essentials</h3><p>From sleep setups to getting out the door: explore {len(PRODUCTS)} products across {len(CATEGORIES)} everyday categories.</p><span class="text-link">Browse the collection</span></div><span class="collection-badge">THE FIRST COLLECTION</span></a><p class="future-note">More collections, same thoughtful approach. Other product categories are on the way.</p></section>
<section class="about"><div><p class="eyebrow">THE IDEA BEHIND THE SITE</p><h2>Good research should<br>be easy to use.</h2></div><div><p>I create curated product catalogs and practical shopping guides that help readers discover and compare products.</p><p>Here you’ll find category-based collections, product descriptions, and direct retailer links, along with downloadable guides to keep close at hand. My initial focus is baby and parenting essentials, with more product categories to come.</p></div></section>
<section class="registry-banner"><div><p class="eyebrow">FOR FAMILY &amp; FRIENDS</p><h2>Looking for our baby registry?</h2><p>Our existing Babylist registry is still active. Visit it for gifting and the latest registry status.</p></div><a class="button light" href="{REGISTRY}">Visit our Babylist registry</a></section></main>''')


def baby():
    sections = []
    for i, category in enumerate(CATEGORIES):
        items = [p for p in PRODUCTS if p['category'] == category]
        cards = ''.join(f'''<article class="product" id="{p['id']}" data-search="{esc((p['name']+' '+p['description']+' '+category).lower(), quote=True)}"><p class="product-category">{esc(category)}</p><h3>{esc(p['name'])}</h3><p class="description">{esc(p['description'])}</p><a class="shop-link" href="{esc(p['url'], quote=True)}" rel="sponsored noopener">View on {esc(p['retailer'])}<span class="sr-only">: {esc(p['name'])}</span></a><span class="price-note">See retailer for current price</span></article>''' for p in items)
        sections.append(f'<section class="category-section" id="category-{i+1}" data-category="{esc(category, quote=True)}"><div class="category-heading"><h2>{esc(category)}</h2><span>{len(items)} products</span></div><div class="product-grid">{cards}</div></section>')
    options = ''.join(f'<option value="{esc(c, quote=True)}">{esc(c)}</option>' for c in CATEGORIES)
    return shell('Baby essentials catalog | Luis Vargas', 'Browse 113 baby and parenting essentials across 12 categories, with product descriptions, retailer links, and a downloadable catalog.', '/baby/', f'''
<main id="main"><section class="catalog-intro"><p class="eyebrow"><a href="../">THE COLLECTIONS</a> / BABY &amp; PARENTING</p><h1>A little one.<br>A lot to consider.</h1><p class="intro">A practical starting point for baby essentials. Browse by category, compare the details, and follow the retailer links when you’re ready.</p><div class="catalog-actions"><a class="button" href="../downloads/baby-registry-catalog.pdf" download>Download the catalog (PDF)</a><a class="text-link" href="{REGISTRY}">Shopping for us? Visit our registry</a></div><p class="disclosure">As an Amazon Associate I earn from qualifying purchases. This collection includes affiliate links. Retailer prices and availability may change.</p></section>
<div class="catalog-layout"><aside class="category-nav" aria-label="Catalog categories"><p class="eyebrow">IN THIS COLLECTION</p>{''.join(f'<a href="#category-{i+1}">{esc(c)}</a>' for i,c in enumerate(CATEGORIES))}<a class="back-top" href="#main">Back to top</a></aside><div class="catalog-content"><form class="filters" role="search" hidden><div><label for="search">Find an essential</label><input id="search" type="search" placeholder="Search products or keywords…" autocomplete="off"></div><div><label for="category">Category</label><select id="category"><option value="">All categories</option>{options}</select></div><button type="reset" class="reset">Clear filters</button></form><p class="results" role="status" aria-live="polite">{len(PRODUCTS)} products · {len(CATEGORIES)} categories</p><p class="empty" hidden>No products match your search. Try another keyword or clear the filters.</p>{''.join(sections)}</div></div>
<section class="catalog-note"><h2>A starting point for your own list.</h2><p>This collection grew from our baby registry. It includes alternatives to some original registry items. Use Babylist for gift selections and purchased status. Product details come from the catalog; always confirm current specifications with the retailer.</p></section></main>''', True)


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / 'baby').mkdir(parents=True)
    shutil.copytree(ROOT / 'src/assets', DIST / 'assets')
    shutil.copytree(ROOT / 'src/downloads', DIST / 'downloads')
    (DIST / 'index.html').write_text(home())
    (DIST / 'baby/index.html').write_text(baby())
    (DIST / '.nojekyll').touch()
    (DIST / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://luisvargas.net/sitemap.xml\n')
    (DIST / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://luisvargas.net/</loc></url><url><loc>https://luisvargas.net/baby/</loc></url></urlset>')
    (DIST / '404.html').write_text(shell('Page not found | Luis Vargas', 'Find curated catalogs and shopping guides.', '/404.html', '<main id="main" class="catalog-intro"><p class="eyebrow">PAGE NOT FOUND</p><h1>Let’s find your way.</h1><p>This page may have moved.</p><a class="button" href="/">Visit the homepage</a></main>').replace('href="assets/', 'href="/assets/').replace('href="./"', 'href="/"').replace('href="baby/"', 'href="/baby/"'))
    print(f'Built {len(PRODUCTS)} products in {len(CATEGORIES)} categories at {DIST}')

if __name__ == '__main__':
    build()
