const marketDay = db.getSiblingDB("market_day");

const products = [
  { product_id: "P100", name: "Little Sunshine Vase", category: "Home", price: Decimal128("36.00"), stock: 15 },
  { product_id: "P101", name: "Market Day Canvas Tote", category: "Accessories", price: Decimal128("28.00"), stock: 20 },
  { product_id: "P102", name: "Sunday Ceramic Mug", category: "Home", price: Decimal128("24.00"), stock: 30 },
  { product_id: "P103", name: "A Fresh Start Notebook", category: "Stationery", price: Decimal128("18.00"), stock: 25 }
];

const customers = [
  { customer_id: "C001", name: "Asha Mehta", email: "asha@example.test", address: { city: "Delhi", country: "India" } },
  { customer_id: "C002", name: "Rohan Kapoor", email: "rohan@example.test", address: { city: "Mumbai", country: "India" } },
  { customer_id: "C003", name: "Maya Singh", email: "maya@example.test", address: { city: "Jaipur", country: "India" } }
];

const orders = [
  { order_id: "O1001", customer_id: "C001", product_id: "P100", quantity: 2, order_date: "2025-01-05T10:00:00Z", total_amount: "72.00" },
  { order_id: "O1002", customer_id: "C002", product_id: "P101", quantity: 1, order_date: "2025-01-12T10:00:00Z", total_amount: "28.00" },
  { order_id: "O1003", customer_id: "C001", product_id: "P102", quantity: 3, order_date: "2025-02-03T10:00:00Z", total_amount: "72.00" },
  { order_id: "O1004", customer_id: "C003", product_id: "P101", quantity: 2, order_date: "2025-02-14T10:00:00Z", total_amount: "56.00" },
  { order_id: "O1005", customer_id: "C002", product_id: "P103", quantity: 4, order_date: "2025-03-02T10:00:00Z", total_amount: "72.00" },
  { order_id: "O1006", customer_id: "C001", product_id: "P101", quantity: 1, order_date: "2025-03-10T10:00:00Z", total_amount: "28.00" },
  { order_id: "O1007", customer_id: "C003", product_id: "P100", quantity: 1, order_date: "2025-03-15T10:00:00Z", total_amount: "36.00" },
  { order_id: "O1008", customer_id: "C001", product_id: "P103", quantity: 2, order_date: "2025-03-20T10:00:00Z", total_amount: "36.00" }
];

products.forEach((product) => {
  marketDay.products.replaceOne(
    { product_id: product.product_id },
    { ...product, attributes: { featured: false }, created_at: new Date(), updated_at: new Date() },
    { upsert: true }
  );
});

customers.forEach((customer) => {
  marketDay.customers.replaceOne(
    { customer_id: customer.customer_id },
    { ...customer, created_at: new Date() },
    { upsert: true }
  );
});

orders.forEach((order) => {
  const customer = customers.find((item) => item.customer_id === order.customer_id);
  const product = products.find((item) => item.product_id === order.product_id);
  marketDay.orders.replaceOne(
    { order_id: order.order_id },
    {
      order_id: order.order_id,
      customer_id: order.customer_id,
      customer_snapshot: { name: customer.name, email: customer.email },
      items: [{
        product_id: product.product_id,
        product_name: product.name,
        category: product.category,
        quantity: order.quantity,
        unit_price: product.price
      }],
      order_date: new Date(order.order_date),
      total_amount: Decimal128(order.total_amount),
      status: "placed"
    },
    { upsert: true }
  );
});

marketDay.products.createIndex({ product_id: 1 }, { unique: true });
marketDay.products.createIndex({ category: 1 });
marketDay.customers.createIndex({ customer_id: 1 }, { unique: true });
marketDay.orders.createIndex({ order_id: 1 }, { unique: true });
marketDay.orders.createIndex({ customer_id: 1 });
marketDay.orders.createIndex({ order_date: 1 });

print(`Seeded ${products.length} products, ${customers.length} customers and ${orders.length} orders in ${marketDay.getName()}.`);
