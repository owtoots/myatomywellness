import sqlite3

db = sqlite3.connect('ecommerce.db')

# This builds the missing table
db.execute('''
    CREATE TABLE IF NOT EXISTS pending_partners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        email TEXT,
        mobile TEXT,
        username TEXT,
        id_image_url TEXT
    )
''')

db.commit()
db.close()
print("Success! The pending_partners table has been created.")
