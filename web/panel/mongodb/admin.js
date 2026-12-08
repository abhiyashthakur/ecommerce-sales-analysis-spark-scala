const api = '/panel/api/mongodb/admin';
const status = document.querySelector('#status');
const recordsTitle = document.querySelector('#records-title');
const records = document.querySelector('#records');

async function request(path, options = {}) {
  const headers = { 'X-Panel-Request': '1', ...(options.headers || {}) };
  if (options.body) headers['Content-Type'] = 'application/json';
  const response = await fetch(`${api}${path}`, {
    cache: 'no-store',
    credentials: 'same-origin',
    ...options,
    headers
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(result.error || `Request failed (${response.status})`);
  return result;
}

function showStatus(message, failed = false) {
  status.textContent = message;
  status.classList.toggle('error', failed);
}

function showRecords(title, data) {
  recordsTitle.textContent = title;
  const pre = document.createElement('pre');
  pre.textContent = JSON.stringify(data, null, 2);
  records.replaceChildren(pre);
}

async function refreshSummary() {
  const report = await request('/report');
  document.querySelector('#metric-products').textContent = String(report.total_products);
  document.querySelector('#metric-customers').textContent = String(report.total_customers);
  document.querySelector('#metric-orders').textContent = String(report.total_orders);
  const lines = [
    `Total revenue: $${report.total_revenue}`,
    `Top-selling product: ${report.top_selling_product ? `${report.top_selling_product.name} (${report.top_selling_product.units_sold} units)` : 'No sales yet'}`,
    '',
    'Revenue by category:',
    ...report.revenue_by_category.map((row) => `  ${row.category}: $${row.revenue}`),
    '',
    'Monthly sales:',
    ...report.monthly_sales.map((row) => `  ${row.month}: ${row.orders} orders, $${row.revenue}`),
    '',
    'Customer order statistics:',
    ...report.customer_order_statistics.map((row) => `  ${row.name}: ${row.order_count} orders, $${row.total_spent}`)
  ];
  const pre = document.createElement('pre');
  pre.textContent = lines.join('\n');
  document.querySelector('#report').replaceChildren(pre);
  showStatus('Connected to live MongoDB Atlas. Write operations require this authenticated panel.');
}

function formValues(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function submitForm(formId, endpoint, method = 'POST', collection = '') {
  document.querySelector(formId).addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      const result = await request(endpoint(formValues(form)), {
        method,
        body: JSON.stringify(formValues(form))
      });
      showStatus(result.message || 'Saved.');
      form.reset();
      await refreshSummary();
      if (collection) await viewRecords(collection);
    } catch (error) {
      showStatus(error.message, true);
    }
  });
}

async function viewRecords(collection) {
  const result = await request(`/${collection}`);
  showRecords(`${collection} (${result.data.length})`, result.data);
}

submitForm('#add-product-form', () => '/products', 'POST', 'products');
submitForm('#add-customer-form', () => '/customers', 'POST', 'customers');
submitForm('#add-order-form', () => '/orders', 'POST', 'orders');
submitForm('#update-product-form', (values) => `/products/${encodeURIComponent(values.product_id)}`, 'PUT', 'products');

document.querySelector('#delete-product').addEventListener('click', async () => {
  const id = document.querySelector('#update-product-form [name="product_id"]').value.trim();
  if (!id || !window.confirm(`Delete product ${id}? Existing order snapshots will remain.`)) return;
  try {
    const result = await request(`/products/${encodeURIComponent(id)}`, { method: 'DELETE' });
    showStatus(result.message);
    await refreshSummary();
    await viewRecords('products');
  } catch (error) {
    showStatus(error.message, true);
  }
});

document.querySelectorAll('[data-view]').forEach((button) => {
  button.addEventListener('click', async () => {
    try {
      await viewRecords(button.dataset.view);
      showStatus(`Loaded ${button.dataset.view}.`);
    } catch (error) {
      showStatus(error.message, true);
    }
  });
});

document.querySelectorAll('[data-query]').forEach((button) => {
  button.addEventListener('click', async () => {
    const queryForm = document.querySelector('#query-form');
    const values = formValues(queryForm);
    const type = button.dataset.query;
    const parameter = {
      'orders-above': `?amount=${encodeURIComponent(values.amount || '')}`,
      'orders-by-customer': `?customer_id=${encodeURIComponent(values.customer_id || '')}`,
      'products-by-category': `?category=${encodeURIComponent(values.category || '')}`,
      'repeat-customers': ''
    }[type];
    try {
      const result = await request(`/query/${type}${parameter}`);
      showRecords(`${type} (${result.data.length})`, result.data);
      showStatus(`Query completed: ${type}.`);
    } catch (error) {
      showStatus(error.message, true);
    }
  });
});

refreshSummary().catch((error) => showStatus(error.message, true));
