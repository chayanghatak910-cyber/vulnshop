# VulnShop — Vulnerable Web App Lab

> ⚠️ **For local educational use only. Never deploy publicly.**

A deliberately vulnerable e-commerce app built with Python Flask + SQLite to demonstrate
and practice the four most common web vulnerabilities.

---

## Quick Start

```bash
# 1. Install dependencies
pip install flask flask-wtf

# 2. Initialise the database
python database.py

# 3. Run the app
python app.py

# 4. Open in browser
http://localhost:5000
```

---

## Lab Credentials

| Username | Password | Role  |
|----------|----------|-------|
| admin    | admin123 | admin |
| alice    | pass123  | user  |

---

## Exploit Cheatsheet

### V1 — Cross-Site Scripting (XSS)
**URL:** `/search?q=<script>alert('XSS')</script>`  
**Fix:** Remove `| safe` from `{{ query | safe }}` in `search.html`

---

### V2 — SQL Injection (SQLi)
**URL:** `/products?id=1 OR 1=1`  
**Data dump:** `/products?id=1 UNION SELECT id,username,password,email FROM users--`  
**Fix:** Use parameterised queries: `conn.execute("SELECT * FROM products WHERE id = ?", (pid,))`

---

### V3 — Authentication Bypass
**Login page** — use these payloads:

| Field    | Payload              |
|----------|----------------------|
| Username | `admin' --`          |
| Password | (anything)           |

OR:

| Field    | Payload              |
|----------|----------------------|
| Username | `admin`              |
| Password | `' OR '1'='1`        |

**Broken access control:** Visit `/admin` while logged in as a regular user.  
**Fix:** Check `session.get('role') != 'admin'` and `abort(403)`

---

### V4 — CSRF
**Attack vector:** Save the HTML below to a file and open it while logged into VulnShop:

```html
<html>
<body onload="document.forms[0].submit()">
  <form action="http://localhost:5000/profile" method="POST">
    <input name="email" value="attacker@evil.com">
  </form>
</body>
</html>
```

**Fix:** Validate `request.form['csrf'] == session['csrf_token']` on POST

---

## Folder Structure

```
vulnshop/
├── app.py              # All routes (vulnerabilities live here)
├── database.py         # DB init + sample data
├── vulnshop.db         # Auto-generated SQLite DB
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── search.html     # XSS
│   ├── products.html   # SQLi
│   ├── profile.html    # CSRF
│   └── admin.html      # Broken Access Control
└── static/
    └── style.css
```
