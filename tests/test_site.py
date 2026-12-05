"""Check publishing invariants rather than the page's implementation details."""
import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = set()
        self.links = []
        self.product_images = {}
        self.product_id = None
        self.product_text = {}
        self.product_labels = {}
        self.structured_data = []
        self.json_script = False
        self.script_text = ''
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                raise AssertionError('Duplicate anchor: ' + attrs['id'])
            self.ids.add(attrs['id'])
        if tag == 'article' and attrs.get('class') == 'product':
            self.product_id = attrs['id']
            self.product_images[self.product_id] = []
            self.product_text[self.product_id] = []
            self.product_labels[self.product_id] = attrs.get('aria-labelledby')
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.json_script = True
            self.script_text = ''
        if tag == 'img' and self.product_id:
            self.product_images[self.product_id].append(attrs)
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_endtag(self, tag):
        if tag == 'article':
            self.product_id = None
        if tag == 'script' and self.json_script:
            self.structured_data.append(json.loads(self.script_text))
            self.json_script = False

    def handle_data(self, text):
        if self.json_script:
            self.script_text += text
        if self.product_id:
            self.product_text[self.product_id].append(text)

class PublishingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
    def test_every_source_product_has_a_unique_shop_link_and_anchor(self):
        products = json.loads((ROOT / 'src/products.json').read_text())
        doc = Document((build.DIST / 'baby/index.html').read_text())
        self.assertEqual(len(products), 113)
        self.assertEqual(len({p['url'] for p in products}), 113)
        for p in products:
            self.assertIn(p['id'], doc.ids)
            self.assertIn(p['url'], doc.links)
        self.assertEqual(len({p['category'] for p in products}), 12)
    def test_every_product_has_a_local_thumbnail(self):
        products = json.loads((ROOT / 'src/products.json').read_text())
        doc = Document((build.DIST / 'baby/index.html').read_text())
        self.assertEqual(set(doc.product_images), {p['id'] for p in products})
        for p in products:
            with self.subTest(product=p['id']):
                images = doc.product_images[p['id']]
                self.assertEqual(len(images), 1)
                image = images[0]
                self.assertEqual(image['src'], '../' + p['image'])
                self.assertEqual(image['alt'], p['name'])
                self.assertEqual((image['width'], image['height']), ('480', '480'))
                self.assertEqual(image['loading'], 'lazy')
                self.assertEqual(p['image'], f"assets/products/{p['id']}.webp")
                data = (build.DIST / p['image']).read_bytes()
                self.assertEqual(data[:4], b'RIFF')
                self.assertEqual(data[8:12], b'WEBP')
                self.assertGreater(len(data), 500)
                self.assertLess(len(data), 100_000)
                self.assertEqual(urlsplit(p['image_source']).scheme, 'https')
                self.assertIn(urlsplit(p['image_source']).hostname, {'m.media-amazon.com', 'www.drewandjonathan.com'})

    def test_local_links_and_anchors_resolve(self):
        for page in build.DIST.rglob('*.html'):
            doc = Document(page.read_text())
            for link in doc.links:
                parts = urlsplit(link)
                if parts.scheme or parts.netloc:
                    continue
                target = ((build.DIST if parts.path.startswith('/') else page.parent) / unquote(parts.path.lstrip('/'))).resolve() if parts.path else page
                if target.is_dir():
                    target /= 'index.html'
                self.assertTrue(target.exists(), f'{page}: missing {link}')
                if parts.fragment and target.suffix == '.html':
                    self.assertIn(parts.fragment, Document(target.read_text()).ids)
    def test_catalog_metadata_matches_visible_products(self):
        products = json.loads((ROOT / 'src/products.json').read_text())
        doc = Document((build.DIST / 'baby/index.html').read_text())
        self.assertEqual(len(doc.structured_data), 1)
        data = doc.structured_data[0]
        self.assertEqual(data['@type'], 'CollectionPage')
        self.assertEqual(data['url'], build.SITE + '/baby/')
        self.assertEqual(data['breadcrumb']['@type'], 'BreadcrumbList')
        listing = data['mainEntity']
        self.assertEqual(listing['@type'], 'ItemList')
        self.assertEqual(listing['numberOfItems'], len(products))
        self.assertEqual(len(listing['itemListElement']), len(products))
        self.assertEqual({x['name'] for x in data['about']}, set(build.CATEGORIES))
        for position, (p, entry) in enumerate(zip(products, listing['itemListElement']), 1):
            with self.subTest(product=p['id']):
                self.assertEqual(entry['position'], position)
                self.assertEqual(entry['name'], p['name'])
                self.assertEqual(entry['description'], p['description'])
                self.assertEqual(entry['image'], build.SITE + '/' + p['image'])
                self.assertEqual(entry['url'], build.SITE + '/baby/#' + p['id'])
                visible = ''.join(doc.product_text[p['id']])
                self.assertIn(entry['name'], visible)
                self.assertIn(entry['description'], visible)
                self.assertIn('#' + p['id'], doc.links)
                self.assertIn(doc.product_labels[p['id']], doc.ids)
                self.assertIn('Check price on ' + p['retailer'], visible)
                self.assertIn('sponsored', build.product_card(p))
                self.assertNotIn('offers', entry)
                self.assertNotIn('aggregateRating', entry)

    def test_structured_data_cannot_inject_html(self):
        text = '</script><script>alert("injected")</script>'
        page = build.shell('Test', 'Test', '/', '', structured_data={'description': text})
        self.assertEqual(Document(page).structured_data, [{'description': text}])
        self.assertEqual(page.count('<script'), 1)

    def test_homepage_and_catalog_keep_registry_active(self):
        for path in ['index.html', 'baby/index.html']:
            self.assertIn(build.REGISTRY, Document((build.DIST / path).read_text()).links)
    def test_no_captured_private_source_is_published(self):
        allowed = {'.html', '.css', '.js', '.svg', '.pdf', '.xml', '.txt', '.webp'}
        for path in build.DIST.rglob('*'):
            if path.is_file() and path.name != '.nojekyll':
                self.assertIn(path.suffix, allowed)

if __name__ == '__main__':
    unittest.main()
