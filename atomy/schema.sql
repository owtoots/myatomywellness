-- Users Table (Handles both regular customers and admins)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'customer', -- 'admin', 'customer', or 'partner'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Partners Table (Linked to users, specifically for tracking affiliate metrics)
CREATE TABLE IF NOT EXISTS partners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    referral_code TEXT UNIQUE NOT NULL,
    commission_rate REAL DEFAULT 0.15, -- e.g., 15% platform/partner split
    total_earnings REAL DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    stock INTEGER DEFAULT 0,
    image_url TEXT
);

-- Orders Table (Includes fields for the BPI QR manual verification)
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    partner_id INTEGER, -- Nullable. Only filled if a partner referred the sale
    total_amount REAL NOT NULL,
    status TEXT DEFAULT 'Pending Verification', -- Moves to 'Confirmed' after admin checks BPI
    payment_receipt_path TEXT, -- File path to the uploaded BPI screenshot
    delivery_address TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (partner_id) REFERENCES partners (id)
);

-- Order Items Table (To track exactly which products are in which order)
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    price_at_time REAL NOT NULL, -- Locks in the price in case it changes later
    FOREIGN KEY (order_id) REFERENCES orders (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);