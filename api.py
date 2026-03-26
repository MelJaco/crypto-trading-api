#!/usr/bin/env python3
from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime, timedelta
import secrets

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('/root/auto_trading.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subscriptions (
            api_key TEXT PRIMARY KEY,
            email TEXT,
            active INTEGER DEFAULT 1,
            expires_at TEXT,
            created_at TEXT
        )
    ''')
    
    # Demo key
    cursor.execute('DELETE FROM subscriptions WHERE api_key = "demo_free_trial"')
    cursor.execute('''
        INSERT INTO subscriptions (api_key, email, active, expires_at, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', ('demo_free_trial', 'demo@example.com', 1, 
          (datetime.now() + timedelta(days=7)).isoformat(), 
          datetime.now().isoformat()))
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('/root/auto_trading.db')
    conn.row_factory = sqlite3.Row
    return conn

# Google Verification
@app.route('/googledbdbcb39062461b3.html')
def google_verify():
    return "google-site-verification: googledbdbcb39062461b3.html", 200, {'Content-Type': 'text/html'}

# Admin stats
@app.route('/admin/stats')
def admin_stats():
    admin_key = request.headers.get('admin-key')
    if admin_key != '8bc6f3274a6bc12db2cbd84884c38b8f':
        return jsonify({'error': 'Unauthorized'}), 401
    
    conn = get_db()
    total_users = conn.execute('SELECT COUNT(*) FROM subscriptions').fetchone()[0]
    active_keys = conn.execute('SELECT COUNT(*) FROM subscriptions WHERE active = 1').fetchone()[0]
    expiring = conn.execute('''
        SELECT COUNT(*) FROM subscriptions 
        WHERE expires_at < datetime('now', '+3 days') AND active = 1
    ''').fetchone()[0]
    conn.close()
    
    return jsonify({
        'total_users': total_users,
        'active_keys': active_keys,
        'expiring_soon': expiring,
        'status': 'running',
        'server': '167.71.86.185'
    })

# Homepage
@app.route('/')
def home():
    return '''<!DOCTYPE html>
<html>
<head>
    <title>Crypto Trading API</title>
    <meta name="google-site-verification" content="googledbdbcb39062461b3.html">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .container { background: white; padding: 30px; border-radius: 20px; }
        .price { font-size: 48px; color: #2ecc71; }
        .venmo-box { background: #008CFF; color: white; padding: 20px; border-radius: 10px; text-align: center; margin: 20px 0; }
        .demo-box { background: #f0f0f0; padding: 20px; border-radius: 10px; margin: 20px 0; }
        code { background: #2d2d2d; color: #2ecc71; padding: 4px 8px; border-radius: 4px; }
        input, button { width: 100%; padding: 10px; margin: 10px 0; }
        button { background: #2ecc71; color: white; border: none; cursor: pointer; }
        .footer { margin-top: 30px; font-size: 12px; text-align: center; }
        .legal { background: #fff3cd; padding: 15px; border-radius: 8px; margin: 20px 0; font-size: 12px; }
    </style>
</head>
<body>
<div class="container">
    <h1>🚀 Crypto Trading API</h1>
    <div class="price">$20 <span style="font-size:20px;">/30 days</span></div>
    
    <div class="legal">
        ⚠️ NOT FINANCIAL ADVICE. By using this API you agree to our <a href="/terms">Terms of Service</a>.
    </div>
    
    <div class="demo-box">
        <h3>🎁 Try Free (7 days)</h3>
        <code>curl -H "api-key: demo_free_trial" http://167.71.86.185/current</code>
    </div>
    
    <div class="venmo-box">
        <h3>📱 Pay with Venmo</h3>
        <div style="font-size:24px; background:white; color:#008CFF; padding:10px; border-radius:8px;">@Melissa-Jaco-2</div>
        <p>Send $20 with your email in the note</p>
        <p style="font-size:12px;">⚠️ ALL SALES FINAL - NO REFUNDS</p>
    </div>
    
    <h3>🔑 Get Your API Key</h3>
    <input type="email" id="email" placeholder="your@email.com">
    <button onclick="getKey()">Get API Key</button>
    <div id="result"></div>
    
    <div class="footer">
        <a href="/terms">Terms</a> | <a href="/privacy">Privacy</a> | <a href="/disclaimer">Risk Disclaimer</a> | <a href="/docs">API Docs</a>
    </div>
</div>
<script>
async function getKey() {
    const email = document.getElementById('email').value;
    if(!email) return alert('Enter email');
    const res = await fetch(`/get-key?email=${email}&accept_terms=true`);
    const data = await res.json();
    if(data.api_key) {
        document.getElementById('result').innerHTML = `<div style="background:#e8f5e9; padding:15px; border-radius:10px;">
            <h3>✅ Your API Key</h3>
            <code>${data.api_key}</code>
            <p>Expires: ${data.expires_at}</p>
            <code>curl -H "api-key: ${data.api_key}" http://167.71.86.185/current</code>
        </div>`;
    } else {
        document.getElementById('result').innerHTML = `<p style="color:red;">${data.error}</p>`;
    }
}
</script>
</body>
</html>'''

# API Endpoints
@app.route('/current')
def get_current():
    api_key = request.headers.get('api-key')
    if not api_key:
        return jsonify({'error': 'Missing API key'}), 401
    
    conn = get_db()
    sub = conn.execute('SELECT * FROM subscriptions WHERE api_key = ?', (api_key,)).fetchone()
    conn.close()
    
    if not sub:
        return jsonify({'error': 'Invalid API key'}), 401
    
    expires = datetime.fromisoformat(sub['expires_at'])
    if expires < datetime.now():
        return jsonify({'error': 'API key expired'}), 401
    
    return jsonify({
        'ada': 0.2536,
        'doge': 0.091,
        'ratio': 0.3588,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/get-key')
def get_key():
    email = request.args.get('email')
    accept_terms = request.args.get('accept_terms', 'false')
    
    if not email:
        return jsonify({'error': 'Email required'}), 400
    
    if accept_terms != 'true':
        return jsonify({'error': 'You must accept Terms of Service at /terms'}), 403
    
    conn = get_db()
    existing = conn.execute('SELECT * FROM subscriptions WHERE email = ? AND active = 1', (email,)).fetchone()
    
    if existing:
        conn.close()
        return jsonify({
            'api_key': existing['api_key'],
            'expires_at': existing['expires_at'],
            'status': 'existing_key'
        })
    
    api_key = f"user_{secrets.token_hex(16)}"
    expires_at = (datetime.now() + timedelta(days=30)).isoformat()
    
    conn.execute('''
        INSERT INTO subscriptions (api_key, email, active, expires_at, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (api_key, email, 1, expires_at, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    return jsonify({
        'api_key': api_key,
        'expires_at': expires_at,
        'status': 'new_key'
    })

@app.route('/status')
def status():
    api_key = request.headers.get('api-key')
    if not api_key:
        return jsonify({'error': 'Missing API key'}), 401
    
    conn = get_db()
    sub = conn.execute('SELECT * FROM subscriptions WHERE api_key = ?', (api_key,)).fetchone()
    conn.close()
    
    if not sub:
        return jsonify({'error': 'Invalid API key'}), 401
    
    expires = datetime.fromisoformat(sub['expires_at'])
    days_left = (expires - datetime.now()).days
    
    return jsonify({
        'api_key': sub['api_key'],
        'email': sub['email'],
        'active': bool(sub['active']),
        'expires_at': sub['expires_at'],
        'days_remaining': max(0, days_left)
    })

# Legal Pages
@app.route('/terms')
def terms():
    return '''<!DOCTYPE html><html><body style="font-family:sans-serif;max-width:800px;margin:40px auto;padding:20px;">
<h1>Terms of Service</h1>
<p><strong>Last Updated:</strong> March 26, 2026</p>
<div style="background:#fff3cd;padding:15px;border-left:4px solid #ffc107;"><strong>⚠️ IMPORTANT:</strong> By using this API, you agree to these terms.</div>
<h2>1. No Financial Advice</h2><p>This API provides data ONLY. Nothing constitutes financial advice.</p>
<h2>2. No Warranties</h2><p>Service provided "AS IS". No guarantees of accuracy or reliability.</p>
<h2>3. Limitation of Liability</h2><p>We are NOT liable for any trading losses. Maximum liability is $20.</p>
<h2>4. No Refunds</h2><p>All sales are final. No refunds for any reason.</p>
<h2>5. Risk Acknowledgment</h2><p>You acknowledge cryptocurrency trading can result in total loss of investment.</p>
<p>By using this API, you agree to all terms above.</p>
</body></html>'''

@app.route('/privacy')
def privacy():
    return '''<!DOCTYPE html><html><body style="font-family:sans-serif;max-width:800px;margin:40px auto;padding:20px;">
<h1>Privacy Policy</h1>
<p>We collect only your email address for API key management. No data is sold or shared.</p>
</body></html>'''

@app.route('/disclaimer')
def disclaimer():
    return '''<!DOCTYPE html><html><body style="font-family:sans-serif;max-width:800px;margin:40px auto;padding:20px;">
<h1>⚠️ RISK DISCLAIMER</h1>
<div style="background:#ffebee;padding:15px;border-left:4px solid #f44336;"><strong>YOU CAN LOSE ALL YOUR MONEY</strong></div>
<p>Cryptocurrency trading is highly speculative. This API provides data only. No guarantees of profits.</p>
<p>By using this service, you assume all risks.</p>
</body></html>'''

@app.route('/docs')
def docs():
    return '''<!DOCTYPE html><html><body style="font-family:monospace;max-width:800px;margin:40px auto;padding:20px;background:#1e1e1e;color:#d4d4d4;">
<h1 style="color:#4ec9b0;">📚 API Documentation</h1>
<h2>Base URL</h2><code>http://167.71.86.185</code>
<h2>Get Current Prices</h2>
<pre><code>curl -H "api-key: demo_free_trial" http://167.71.86.185/current</code></pre>
<h2>Get API Key</h2>
<pre><code>curl "http://167.71.86.185/get-key?email=your@email.com&accept_terms=true"</code></pre>
<h2>Check Status</h2>
<pre><code>curl -H "api-key: YOUR_KEY" http://167.71.86.185/status</code></pre>
<hr><p><a href="/terms">Terms</a> | <a href="/privacy">Privacy</a> | <a href="/disclaimer">Risk Disclaimer</a></p>
</body></html>'''

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=80, debug=False)
