const statusMessage = document.querySelector('#dashboard-status');

function currency(value) {
  const amount = Number(value);
  return Number.isFinite(amount)
    ? new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
    : '$0.00';
}

function addRow(parent, values) {
  const row = document.createElement('tr');
  values.forEach((value) => {
    const cell = document.createElement('td');
    cell.textContent = String(value);
    row.append(cell);
  });
  parent.append(row);
}

function renderTopProducts(products) {
  const container = document.querySelector('#top-product-rows');
  container.replaceChildren();
  products.forEach((product) => {
    const row = document.createElement('div');
    row.className = 'product';
    const details = document.createElement('div');
    const name = document.createElement('strong');
    name.textContent = product.name;
    const category = document.createElement('span');
    category.textContent = product.category;
    details.append(name, category);
    const units = document.createElement('b');
    units.textContent = `${product.units_sold} units`;
    row.append(details, units);
    container.append(row);
  });
}

async function loadLiveDashboard() {
  const response = await fetch('/api/mongodb/dashboard', { cache: 'no-store' });
  if (!response.ok) throw new Error(`Dashboard API returned HTTP ${response.status}`);
  const report = await response.json();

  document.querySelector('#metric-products').textContent = String(report.total_products);
  document.querySelector('#metric-customers').textContent = String(report.total_customers);
  document.querySelector('#metric-orders').textContent = String(report.total_orders);
  document.querySelector('#metric-revenue').textContent = currency(report.total_revenue);

  const top = report.top_selling_product;
  document.querySelector('#metric-top-product').textContent = top ? `${top.units_sold} units` : 'No sales';
  document.querySelector('#metric-top-product-label').textContent =
    top ? `Top-selling product · ${top.name}` : 'Top-selling product';

  const categoryRows = document.querySelector('#category-rows');
  categoryRows.replaceChildren();
  report.revenue_by_category.forEach((category) =>
    addRow(categoryRows, [category.category, currency(category.revenue)])
  );

  const monthlyRows = document.querySelector('#monthly-rows');
  monthlyRows.replaceChildren();
  report.monthly_sales.forEach((month) =>
    addRow(monthlyRows, [month.month, month.orders, currency(month.revenue)])
  );

  renderTopProducts(report.top_selling_products);
  document.querySelector('#repeat-customer-count').textContent =
    String(report.customer_activity.repeat_customers);
  document.querySelector('#average-customer-orders').textContent =
    String(report.customer_activity.average_orders_per_customer);
  statusMessage.textContent = `Live from MongoDB Atlas · refreshed ${new Date().toLocaleString()}`;
}

loadLiveDashboard().catch((error) => {
  console.error('Could not load live MongoDB dashboard:', error);
  statusMessage.textContent =
    'Live Atlas dashboard is unavailable; showing the included sample-data snapshot.';
});
