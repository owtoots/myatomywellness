import sqlite3

def setup_database():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    # 1. Create the products table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER DEFAULT 0,
            image_url TEXT
        )
    ''')

    # 2. Check if we already have data to avoid duplicates
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ('Pure Organic Barley Powder', 'Supplements', 1950.00),
            ('Vegan Plant Protein Shake', 'Supplements', 1200.00),
            ('Vitamin C (Plant-based Capsules)', 'Supplements', 850.00),
            ('Premium Charcoal & Aloe Soap', 'Personal Care', 350.00),
            ('Organic Sunscreen SPF 50', 'Personal Care', 550.00),
            ('Branded Shaker Bottle', 'Merchandise', 250.00)
        ]
        
        # 3. Insert the products
        cursor.executemany('''
            INSERT INTO products (name, category, price) 
            VALUES (?, ?, ?)
        ''', sample_products)
        print("Success! Table created and products added.")
    else:
        print("Products already exist in the database.")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    setup_database()
