let products = [
  { id: 'mug', name: 'Sunday Ceramic Mug', category: 'Home', price: 24, icon: '☕', color: '#eee1ce', badge: 'Sample item' },
  { id: 'tote', name: 'Market Day Canvas Tote', category: 'Accessories', price: 28, icon: '👜', color: '#e8d9bd', badge: 'Demo product' },
  { id: 'vase', name: 'Little Sunshine Vase', category: 'Home', price: 36, icon: '🏺', color: '#e8d7ce', badge: 'Sample item' },
  { id: 'plant', name: 'Happy Place Plant Pot', category: 'Home', price: 32, icon: '🪴', color: '#d9e2d4', badge: '' },
  { id: 'notebook', name: 'A Fresh Start Notebook', category: 'Stationery', price: 18, icon: '📔', color: '#e4dfeb', badge: '' },
  { id: 'candle', name: 'Slow Morning Candle', category: 'Home', price: 30, icon: '🕯️', color: '#f0e1c7', badge: 'Demo product' },
  { id: 'scarf', name: 'Sunday Stroll Scarf', category: 'Accessories', price: 42, icon: '🧣', color: '#e9d8d1', badge: '' },
  { id: 'bowl', name: 'Little Joy Serving Bowl', category: 'Home', price: 34, icon: '🥣', color: '#dce4e4', badge: 'Small batch' }
];

let categories = ['Everything', ...new Set(products.map((product) => product.category))];
const productGrid = document.querySelector('#product-grid');
const filters = document.querySelector('#category-filters');
const searchInput = document.querySelector('#product-search');
const sortSelect = document.querySelector('#sort-products');
const resultCount = document.querySelector('#result-count');
const catalogStatus = document.querySelector('#catalog-status');
const emptyState = document.querySelector('#empty-state');
const cartDrawer = document.querySelector('#cart-drawer');
const cartOverlay = document.querySelector('#cart-overlay');
const cartItems = document.querySelector('#cart-items');
const cartEmpty = document.querySelector('#cart-empty');
const drawerFooter = document.querySelector('#drawer-footer');
const toast = document.querySelector('#toast');

let activeCategory = 'Everything';
let cart = loadCart();
let toastTimer;

function loadCart() {
  try {
    const saved = JSON.parse(localStorage.getItem('market-day-cart') || '{}');
    if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return {};
    return Object.fromEntries(
      Object.entries(saved).filter(([id, quantity]) =>
        products.some((product) => product.id === id) &&
        Number.isInteger(quantity) &&
        quantity > 0 &&
        quantity <= 99
      )
    );
  } catch {
    return {};
  }
}

function saveCart() {
  try {
    localStorage.setItem('market-day-cart', JSON.stringify(cart));
  } catch {
    showToast('Your browser could not save the bag between visits.');
  }
}

function formatPrice(price) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(price);
}

function renderFilters() {
  filters.replaceChildren();
  categories.forEach((category) => {
    const button = document.createElement('button');
    button.className = `filter-button${category === activeCategory ? ' active' : ''}`;
    button.type = 'button';
    button.textContent = category;
    button.setAttribute('aria-pressed', String(category === activeCategory));
    button.addEventListener('click', () => {
      activeCategory = category;
      renderFilters();
      renderProducts();
    });
    filters.append(button);
  });
}

async function loadMongoCatalog() {
  try {
    const response = await fetch('/api/mongodb/products', { cache: 'no-store' });
    if (!response.ok) throw new Error(`Catalog API returned HTTP ${response.status}`);
    const payload = await response.json();
    if (!Array.isArray(payload.data)) throw new Error('Catalog response has no product list.');

    const colors = ['#eee1ce', '#e8d9bd', '#e8d7ce', '#d9e2d4', '#e4dfeb'];
    const icons = ['✳', '👜', '☕', '🏺', '🪴', '📔'];
    products = payload.data.map((product, index) => ({
      id: product.product_id,
      name: product.name,
      category: product.category,
      price: Number(product.price),
      icon: icons[index % icons.length],
      color: colors[index % colors.length],
      badge: 'Atlas catalog'
    })).filter((product) =>
      typeof product.id === 'string' &&
      typeof product.name === 'string' &&
      typeof product.category === 'string' &&
      Number.isFinite(product.price) &&
      product.price >= 0
    );
    categories = ['Everything', ...new Set(products.map((product) => product.category))];
    cart = loadCart();
    catalogStatus.textContent = `Live MongoDB Atlas catalogue · ${products.length} products`;
    renderFilters();
    renderProducts();
    renderCart();
  } catch (error) {
    console.error('Could not load live MongoDB catalog:', error);
    catalogStatus.textContent = 'MongoDB catalogue unavailable · showing sample products.';
  }
}

function renderProducts() {
  const query = searchInput.value.trim().toLowerCase();
  let visibleProducts = products.filter((product) =>
    (activeCategory === 'Everything' || product.category === activeCategory) &&
    `${product.name} ${product.category}`.toLowerCase().includes(query)
  );

  switch (sortSelect.value) {
    case 'price-low':
      visibleProducts = [...visibleProducts].sort((a, b) => a.price - b.price);
      break;
    case 'price-high':
      visibleProducts = [...visibleProducts].sort((a, b) => b.price - a.price);
      break;
    case 'name':
      visibleProducts = [...visibleProducts].sort((a, b) => a.name.localeCompare(b.name));
      break;
  }

  resultCount.textContent = `${visibleProducts.length} lovely ${visibleProducts.length === 1 ? 'find' : 'finds'}`;
  emptyState.hidden = visibleProducts.length > 0;
  productGrid.hidden = visibleProducts.length === 0;
  productGrid.replaceChildren(...visibleProducts.map(createProductCard));
}

function createProductCard(product) {
  const card = document.createElement('article');
  card.className = 'product-card';

  const art = document.createElement('div');
  art.className = 'product-art';
  art.style.setProperty('--product-bg', product.color);

  if (product.badge) {
    const badge = document.createElement('span');
    badge.className = 'product-badge';
    badge.textContent = product.badge;
    art.append(badge);
  }

  const icon = document.createElement('span');
  icon.className = 'product-icon';
  icon.setAttribute('aria-hidden', 'true');
  icon.textContent = product.icon;
  art.append(icon);

  const addButton = document.createElement('button');
  addButton.className = 'quick-add';
  addButton.type = 'button';
  addButton.textContent = '+';
  addButton.setAttribute('aria-label', `Add ${product.name} to bag`);
  addButton.addEventListener('click', () => changeQuantity(product.id, 1));
  art.append(addButton);

  const info = document.createElement('div');
  info.className = 'product-info';
  const details = document.createElement('div');
  const name = document.createElement('h3');
  name.textContent = product.name;
  const category = document.createElement('p');
  category.className = 'product-category';
  category.textContent = product.category;
  details.append(name, category);

  const price = document.createElement('span');
  price.className = 'product-price';
  price.textContent = formatPrice(product.price);
  info.append(details, price);
  card.append(art, info);
  return card;
}

function changeQuantity(id, amount) {
  const nextQuantity = (cart[id] || 0) + amount;
  if (nextQuantity > 99) {
    showToast('That’s quite a few! The demo bag limit is 99 per item.');
    return;
  }
  if (nextQuantity <= 0) delete cart[id];
  else cart[id] = nextQuantity;
  saveCart();
  renderCart();
  if (amount > 0) showToast(`${products.find((product) => product.id === id).name} added to your demo bag.`);
}

function renderCart() {
  const entries = products.filter((product) => cart[product.id]);
  const itemCount = entries.reduce((total, product) => total + cart[product.id], 0);
  const subtotal = entries.reduce((total, product) => total + product.price * cart[product.id], 0);

  document.querySelector('#cart-count').textContent = String(itemCount);
  document.querySelector('#drawer-count').textContent = `(${itemCount})`;
  document.querySelector('#cart-subtotal').textContent = formatPrice(subtotal);
  cartItems.replaceChildren(...entries.map(createCartRow));
  cartEmpty.hidden = itemCount > 0;
  drawerFooter.hidden = itemCount === 0;
}

function createCartRow(product) {
  const row = document.createElement('div');
  row.className = 'cart-row';
  const thumb = document.createElement('div');
  thumb.className = 'cart-thumb';
  thumb.style.setProperty('--product-bg', product.color);
  thumb.textContent = product.icon;
  thumb.setAttribute('aria-hidden', 'true');

  const details = document.createElement('div');
  const name = document.createElement('h3');
  name.textContent = product.name;
  const price = document.createElement('p');
  price.className = 'cart-row-price';
  price.textContent = formatPrice(product.price * cart[product.id]);
  const quantity = document.createElement('div');
  quantity.className = 'quantity-control';

  const decrease = document.createElement('button');
  decrease.type = 'button';
  decrease.textContent = '−';
  decrease.setAttribute('aria-label', `Remove one ${product.name}`);
  decrease.addEventListener('click', () => changeQuantity(product.id, -1));
  const count = document.createElement('span');
  count.textContent = String(cart[product.id]);
  const increase = document.createElement('button');
  increase.type = 'button';
  increase.textContent = '+';
  increase.setAttribute('aria-label', `Add one ${product.name}`);
  increase.addEventListener('click', () => changeQuantity(product.id, 1));
  quantity.append(decrease, count, increase);
  details.append(name, price, quantity);

  const remove = document.createElement('button');
  remove.className = 'remove-item';
  remove.type = 'button';
  remove.textContent = 'Remove';
  remove.setAttribute('aria-label', `Remove ${product.name} from bag`);
  remove.addEventListener('click', () => {
    delete cart[product.id];
    saveCart();
    renderCart();
  });

  row.append(thumb, details, remove);
  return row;
}

function setCartOpen(open) {
  cartDrawer.classList.toggle('open', open);
  cartDrawer.setAttribute('aria-hidden', String(!open));
  document.body.classList.toggle('drawer-open', open);
  if (open) {
    cartOverlay.hidden = false;
    requestAnimationFrame(() => cartOverlay.classList.add('visible'));
    document.querySelector('#close-cart').focus();
  } else {
    cartOverlay.classList.remove('visible');
    window.setTimeout(() => {
      if (!cartOverlay.classList.contains('visible')) cartOverlay.hidden = true;
    }, 250);
    document.querySelector('#open-cart').focus();
  }
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('visible');
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove('visible'), 2600);
}

searchInput.addEventListener('input', renderProducts);
sortSelect.addEventListener('change', renderProducts);
document.querySelector('#open-cart').addEventListener('click', () => setCartOpen(true));
document.querySelector('#close-cart').addEventListener('click', () => setCartOpen(false));
document.querySelector('#keep-shopping').addEventListener('click', () => setCartOpen(false));
cartOverlay.addEventListener('click', () => setCartOpen(false));
document.querySelector('#checkout-button').addEventListener('click', () => {
  showToast('Coursework demo only — checkout and payment are not enabled.');
});
document.querySelectorAll('[data-nav-category]').forEach((link) => {
  link.addEventListener('click', () => {
    activeCategory = link.dataset.navCategory;
    renderFilters();
    renderProducts();
  });
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && cartDrawer.classList.contains('open')) setCartOpen(false);
});
document.querySelector('#year').textContent = String(new Date().getFullYear());

renderFilters();
renderProducts();
renderCart();
loadMongoCatalog();
