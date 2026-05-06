import sqlite3

def upgrade_database():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    try:
        # Add the new mobile column to the pending_partners table
        cursor.execute('ALTER TABLE pending_partners ADD COLUMN mobile TEXT')
        print("Success! Mobile column added to your database.")
    except sqlite3.OperationalError:
        print("The column might already exist or there was an error.")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    upgrade_database()
