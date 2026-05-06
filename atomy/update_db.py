import sqlite3

conn = sqlite3.connect('ecommerce.db')
cursor = conn.cursor()

try:
    # This adds the column to your existing table
    cursor.execute('ALTER TABLE orders ADD COLUMN customer_email TEXT')
    print("Column 'customer_email' added successfully!")
except sqlite3.OperationalError:
    print("Column already exists. No changes made.")

conn.commit()
conn.close()
