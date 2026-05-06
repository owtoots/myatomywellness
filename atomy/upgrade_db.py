import sqlite3

def upgrade_database():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    print("Upgrading database...")

    # Create a new table specifically for Partner Applications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pending_partners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT NOT NULL,
            username TEXT NOT NULL,
            id_image_url TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Also, prepare a simple messages table for future chatting!
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            receiver TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("Success! Database upgraded for applications and chat.")

if __name__ == '__main__':
    upgrade_database()