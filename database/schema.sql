
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone_number TEXT NOT NULL UNIQUE,
    preferred_language TEXT DEFAULT 'English',
    call_consent INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medicines (
    medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_name TEXT NOT NULL,
    category TEXT,
    requires_prescription INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS purchase_history (
    purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    purchase_date TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(medicine_id) REFERENCES medicines(medicine_id)
);

CREATE TABLE IF NOT EXISTS recurring_medicines (
    recurring_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    refill_interval_days INTEGER NOT NULL,
    next_estimated_refill TEXT NOT NULL,
    active INTEGER DEFAULT 1,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(medicine_id) REFERENCES medicines(medicine_id)
);

CREATE TABLE IF NOT EXISTS call_logs (
    call_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    call_date TEXT DEFAULT CURRENT_TIMESTAMP,
    call_status TEXT,
    customer_response TEXT,
    transcript TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS refill_orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    order_status TEXT DEFAULT 'pending_pharmacy_review',
    customer_confirmed INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(medicine_id) REFERENCES medicines(medicine_id)
);
