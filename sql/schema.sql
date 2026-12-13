CREATE TABLE customers (
  customer_id VARCHAR(20) PRIMARY KEY,
  signup_date DATE NOT NULL,
  channel VARCHAR(40),
  region VARCHAR(30)
);
CREATE TABLE events (
  event_id VARCHAR(20) PRIMARY KEY,
  session_id VARCHAR(20) NOT NULL,
  customer_id VARCHAR(20) REFERENCES customers(customer_id),
  event_time TIMESTAMP NOT NULL,
  event_type VARCHAR(30) NOT NULL,
  device VARCHAR(20)
);
CREATE TABLE orders (
  order_id VARCHAR(20) PRIMARY KEY,
  customer_id VARCHAR(20) REFERENCES customers(customer_id),
  order_date TIMESTAMP NOT NULL,
  order_value NUMERIC(12,2) NOT NULL,
  status VARCHAR(20) NOT NULL,
  session_id VARCHAR(20)
);
CREATE TABLE order_items (
  order_id VARCHAR(20) REFERENCES orders(order_id),
  category VARCHAR(40),
  quantity INTEGER NOT NULL,
  line_value NUMERIC(12,2) NOT NULL
);
CREATE INDEX idx_events_stage_time ON events(event_type, event_time);
CREATE INDEX idx_events_session ON events(session_id);
CREATE INDEX idx_orders_customer_date ON orders(customer_id, order_date);
