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
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                raise AssertionError('Duplicate anchor: ' + attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])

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
    def test_homepage_and_catalog_keep_registry_active(self):
        for path in ['index.html', 'baby/index.html']:
            self.assertIn(build.REGISTRY, Document((build.DIST / path).read_text()).links)
    def test_no_captured_private_source_is_published(self):
        allowed = {'.html', '.css', '.js', '.svg', '.pdf', '.xml', '.txt'}
        for path in build.DIST.rglob('*'):
            if path.is_file() and path.name != '.nojekyll':
                self.assertIn(path.suffix, allowed)

if __name__ == '__main__':
    unittest.main()
