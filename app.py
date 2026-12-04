from flask import Flask, request, render_template, session, redirect, abort
import sqlite3
import secrets

app = Flask(__name__)
app.secret_key = 'supersecret123'  # Weak key intentionally used for lab purposes

def get_db():
    conn = sqlite3.connect('vulnshop.db')
    conn.row_factory = sqlite3.Row
    return conn

# ─────────────────────────────────────────────
# Home
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

# ─────────────────────────────────────────────
# Auth — Register
# ─────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, 'user')",
                (username, password, email)
            )
            db.commit()
            return redirect('/login')
        except sqlite3.IntegrityError:
            error = 'Username already exists.'
    return render_template('register.html', error=error)

# ─────────────────────────────────────────────
# Auth — Login (VULNERABLE: SQLi + Auth Bypass)
# ─────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        # ⚠ VULNERABLE: raw string concatenation — SQLi + auth bypass possible
        q = f"SELECT * FROM users WHERE username='{u}' AND password='{p}'"
        user = get_db().execute(q).fetchone()
        if user:
            session['user'] = user['username']
            session['role'] = user['role']
            return redirect('/')
        error = 'Invalid username or password.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ─────────────────────────────────────────────
# Search (VULNERABLE: Reflected XSS)
# ─────────────────────────────────────────────
@app.route('/search')
def search():
    query = request.args.get('q', '')
    results = []
    if query:
        db = get_db()
        # Safe search query — XSS is in the template, not here
        results = db.execute(
            "SELECT * FROM products WHERE name LIKE ?", (f'%{query}%',)
        ).fetchall()
    # ⚠ VULNERABLE: query passed to template with | safe filter (see search.html)
    return render_template('search.html', query=query, results=results)

# ─────────────────────────────────────────────
# Products (VULNERABLE: SQL Injection)
# ─────────────────────────────────────────────
@app.route('/products')
def products():
    pid = request.args.get('id', '1')
    conn = get_db()
    # ⚠ VULNERABLE: raw f-string SQL — SQLi possible
    query = f"SELECT * FROM products WHERE id = {pid}"
    try:
        result = conn.execute(query).fetchall()
    except Exception as e:
        result = []
    all_products = conn.execute("SELECT * FROM products").fetchall()
    return render_template('products.html', products=result, all_products=all_products, pid=pid)

# ─────────────────────────────────────────────
# Profile (VULNERABLE: CSRF)
# ─────────────────────────────────────────────
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user' not in session:
        return redirect('/login')
    message = None
    if request.method == 'POST':
        new_email = request.form['email']
        # ⚠ VULNERABLE: no CSRF token validation
        db = get_db()
        db.execute('UPDATE users SET email=? WHERE username=?', (new_email, session['user']))
        db.commit()
        message = 'Profile updated!'
    user = get_db().execute(
        "SELECT * FROM users WHERE username=?", (session['user'],)
    ).fetchone()
    # Generate CSRF token (unused in vulnerable version — for comparison)
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)
    return render_template('profile.html', user=user, message=message, token=session['csrf_token'])

# ─────────────────────────────────────────────
# Admin (VULNERABLE: Broken Access Control)
# ─────────────────────────────────────────────
@app.route('/admin')
def admin():
    # ⚠ VULNERABLE: only checks login, not role
    if 'user' not in session:
        return redirect('/login')
    users = get_db().execute('SELECT * FROM users').fetchall()
    return render_template('admin.html', users=users)

if __name__ == '__main__':
    app.run(debug=True)  # debug=True is intentionally insecure for lab use
