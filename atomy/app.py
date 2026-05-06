from flask import Flask, render_template, request, session, redirect
from flask_mail import Mail, Message
import sqlite3
import os

# 1. INITIALIZE THE APP
app = Flask(__name__)
app.secret_key = 'maw' 

# 2. CONFIGURATION
app.config['MAIL_SERVER'] = 'smtp.mail.yahoo.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USE_SSL'] = True 
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USERNAME'] = 'lindaalbao828@yahoo.com'
app.config['MAIL_PASSWORD'] = 'xxxx xxxx xxxx xxxx' # INSERT YOUR 16-DIGIT APP PASSWORD HERE
mail = Mail(app)

# 3. FOLDER SETUP
os.makedirs('static/receipts', exist_ok=True)
os.makedirs('static/ids', exist_ok=True)
os.makedirs('static/images', exist_ok=True)

# 4. DATABASE HELPERS
def get_db_connection():
    conn = sqlite3.connect('ecommerce.db')
    conn.row_factory = sqlite3.Row 
    return conn

# 5. FILTER FOR MONEY FORMATTING (CRASH-PROOF)
@app.template_filter('currency')
def format_currency(value):
    try:
        return "{:,.2f}".format(float(value))
    except (ValueError, TypeError):
        return "0.00"

# --- AUTO-CREATE TABLES ON STARTUP ---
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS pending_partners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT,
            email TEXT,
            mobile TEXT,
            username TEXT,
            id_image_url TEXT
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            customer_email TEXT,
            address TEXT,
            total_price REAL,
            receipt_url TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Run the check immediately!
init_db()

# --- ROUTES ---

@app.route('/')
def home():
    return redirect('/products')

@app.route('/products')
def display_products():
    db = get_db_connection()
    products_raw = db.execute('SELECT * FROM products').fetchall()
    db.close()
    
    categorized_products = {}
    for product in products_raw:
        cat = product['category']
        if cat not in categorized_products:
            categorized_products[cat] = []
        categorized_products[cat].append(product)
    
    return render_template('products.html', categorized_products=categorized_products)

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        if request.form.get('password') == 'inday828':
            session['is_admin'] = True
        else:
            return "<h3>Incorrect Password!</h3><a href='/admin'>Try again</a>"
            
    admin_products = []
    pending_partners = []
    
    if session.get('is_admin'):
        db = get_db_connection()
        admin_products = db.execute('SELECT * FROM products').fetchall()
        pending_partners = db.execute('SELECT * FROM pending_partners').fetchall() 
        db.close()
            
    return render_template('admin.html', products=admin_products, pending_partners=pending_partners)

@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return redirect('/products')

@app.route('/add_product', methods=['POST'])
def add_product():
    if not session.get('is_admin'): return "Unauthorized", 403
    name, category, price = request.form.get('name'), request.form.get('category'), request.form.get('price')
    image_file = request.files.get('product_image')
    image_filename = image_file.filename if image_file else ""
    if image_file: image_file.save(os.path.join('static/images', image_filename))
    
    db = get_db_connection()
    db.execute('INSERT INTO products (name, category, price, image_url) VALUES (?, ?, ?, ?)', 
               (name, category, price, image_filename))
    db.commit()
    db.close()
    return redirect('/admin')

@app.route('/delete_product', methods=['POST'])
def delete_product():
    if not session.get('is_admin'): return "Unauthorized Access!", 403
    product_id = request.form.get('product_id')
    db = get_db_connection()
    db.execute('DELETE FROM products WHERE id = ?', (product_id,))
    db.commit()
    db.close()
    return redirect('/admin')

@app.route('/update_stock', methods=['POST'])
def update_stock():
    # Safeguard for accidental clicks
    if not session.get('is_admin'): return redirect('/cart')
    return redirect('/admin')

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    product_id = request.form.get('product_id')
    if 'cart' not in session: session['cart'] = {}
    session['cart'][product_id] = session['cart'].get(product_id, 0) + 1
    session.modified = True 
    return redirect('/cart')

# This is the view_cart function that was missing!
@app.route('/cart')
def view_cart():
    db = get_db_connection()
    cart_items = []
    total_price = 0
    
    if 'cart' in session:
        for pid, qty in session['cart'].items():
            product = db.execute('SELECT * FROM products WHERE id = ?', (pid,)).fetchone()
            if product:
                item_total = product['price'] * qty
                total_price += item_total
                # Note: 'id' is safely included here now
                cart_items.append({
                    'id': product['id'],
                    'name': product['name'], 
                    'price': product['price'], 
                    'quantity': qty, 
                    'total': item_total
                })
    db.close()
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@app.route('/update_cart', methods=['POST'])
def update_cart():
    product_id = request.form.get('product_id')
    action = request.form.get('action')
    
    if 'cart' in session and product_id in session['cart']:
        if action == 'increase':
            session['cart'][product_id] += 1
        elif action == 'decrease':
            session['cart'][product_id] -= 1
            if session['cart'][product_id] <= 0:
                del session['cart'][product_id]
                
        session.modified = True 
        
    return redirect('/cart')

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        db = get_db_connection()
        total_price = 0
        for pid, qty in session.get('cart', {}).items():
            p = db.execute('SELECT price FROM products WHERE id = ?', (pid,)).fetchone()
            if p: total_price += (p['price'] * qty)
        
        receipt_file = request.files.get('receipt')
        if receipt_file:
            receipt_file.save(os.path.join('static/receipts', receipt_file.filename))
            db.execute('''INSERT INTO orders (customer_name, customer_email, address, total_price, receipt_url)
                          VALUES (?, ?, ?, ?, ?)''', 
                       (request.form.get('customer_name'), request.form.get('customer_email'), 
                        request.form.get('address'), total_price, receipt_file.filename))
            db.commit()
        db.close()
        session.pop('cart', None)
        
        # --- THIS IS THE NEW LINE ---
        return redirect('/products')
        
    return render_template('checkout.html')

@app.route('/register_partner', methods=['POST'])
def register_partner():
    f = request.files.get('valid_id')
    if f: f.save(os.path.join('static/ids', f.filename))
    db = get_db_connection()
    db.execute('INSERT INTO pending_partners (fullname, email, mobile, username, id_image_url) VALUES (?, ?, ?, ?, ?)',
               (request.form.get('fullname'), request.form.get('email'), request.form.get('mobile'), 
                request.form.get('username'), f.filename))
    db.commit()
    db.close()
    return "<h3>Application Submitted!</h3>"

if __name__ == '__main__':
    app.run(debug=True)
