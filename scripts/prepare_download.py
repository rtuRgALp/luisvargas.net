"""Prepare the existing catalog for website distribution; requires pypdf.

Run: python scripts/prepare_download.py /path/to/original-catalog.pdf
Product links return to their HTML catalog entries. The original stays intact.
"""
import json
import sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import TextStringObject, NameObject

root = Path(__file__).resolve().parents[1]
products = json.loads((root / 'src/products.json').read_text())
lookup = {p['url']: f"https://luisvargas.net/baby/#{p['id']}" for p in products}
reader = PdfReader(sys.argv[1])
writer = PdfWriter()
writer.clone_document_from_reader(reader)
count = 0
for page in writer.pages:
    for ref in page.get('/Annots', []):
        annotation = ref.get_object()
        action = annotation.get('/A', {})
        uri = action.get('/URI')
        if uri in lookup:
            action[NameObject('/URI')] = TextStringObject(lookup[uri])
            count += 1
assert count == len(products), (count, len(products))
output = root / 'src/downloads/baby-registry-catalog.pdf'
with output.open('wb') as stream:
    writer.write(stream)
check = PdfReader(output)
assert len(check.get_fields()) == 113
print(f'Prepared {count} product links; preserved {len(check.pages)} pages and 113 selection fields.')
