const form = document.querySelector('.filters');
const search = document.querySelector('#search');
const category = document.querySelector('#category');
const products = [...document.querySelectorAll('.product')];
const sections = [...document.querySelectorAll('.category-section')];
const status = document.querySelector('.results');
form.hidden = false;
function normalizeSearch(value) {
  return value
    .normalize('NFKD')
    .replace(/\p{M}/gu, '')
    .toLocaleLowerCase()
    .replace(/\bwi[\s-]*fi\b/g, 'wifi')
    .replace(/\bbreast[\s-]*milk\b/g, 'breastmilk')
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim();
}
const searchableText = new Map(
  products.map((product) => [
    product,
    normalizeSearch(product.dataset.search).split(/\s+/),
  ]),
);
function filterProducts() {
  const words = normalizeSearch(search.value).split(/\s+/).filter(Boolean);
  let count = 0;
  let groups = 0;
  for (const section of sections) {
    let visible = 0;
    for (const product of section.querySelectorAll('.product')) {
      const matches =
        (!category.value || category.value === section.dataset.category) &&
        words.every((word) =>
          searchableText
            .get(product)
            .some((token) =>
              word.length <= 2 || /^\d/.test(word)
                ? token === word
                : token.startsWith(word),
            ),
        );
      product.hidden = !matches;
      if (matches) visible++;
    }
    section.hidden = visible === 0;
    section.querySelector('.category-heading span').textContent =
      `${visible} ${visible === 1 ? 'product' : 'products'}`;
    if (visible) groups++;
    count += visible;
  }
  status.textContent = `${count} ${count === 1 ? 'product' : 'products'} · ${groups} ${groups === 1 ? 'category' : 'categories'}`;
  document.querySelector('.empty').hidden = count !== 0;
}
form.addEventListener('submit', (event) => event.preventDefault());
form.addEventListener('input', filterProducts);
form.addEventListener('change', filterProducts);
form.addEventListener('reset', () => requestAnimationFrame(filterProducts));
for (const link of document.querySelectorAll(
  '.category-nav a[href^="#category-"]',
)) {
  link.addEventListener('click', () => {
    form.reset();
    search.value = '';
    category.value = '';
    filterProducts();
  });
}
// PDF links to individual products remain useful even after a search.
function revealLinkedProduct() {
  if (location.hash.startsWith('#item-')) {
    form.reset();
    search.value = '';
    category.value = '';
    filterProducts();
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }
}
window.addEventListener('hashchange', revealLinkedProduct);
revealLinkedProduct();
