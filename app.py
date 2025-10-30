from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for
import sqlite3
from datetime import datetime, timedelta
import secrets
import hashlib
import math
import random
import time
import os

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Chennai areas list with coordinates
CHENNAI_AREAS = {
    "Adyar": {"lat": 13.0067, "lng": 80.2206},
    "Alwarpet": {"lat": 13.0330, "lng": 80.2546},
    "Ambattur": {"lat": 13.1142, "lng": 80.1548},
    "Anna Nagar": {"lat": 13.0850, "lng": 80.2101},
    "Ashok Nagar": {"lat": 13.0358, "lng": 80.2080},
    "Besant Nagar": {"lat": 13.0052, "lng": 80.2668},
    "Chromepet": {"lat": 12.9516, "lng": 80.1462},
    "Egmore": {"lat": 13.0790, "lng": 80.2590},
    "Guindy": {"lat": 13.0103, "lng": 80.2145},
    "IIT Madras": {"lat": 12.9915, "lng": 80.2337},
    "K.K. Nagar": {"lat": 13.0477, "lng": 80.1991},
    "Kodambakkam": {"lat": 13.0519, "lng": 80.2209},
    "Koyambedu": {"lat": 13.0698, "lng": 80.1946},
    "Madipakkam": {"lat": 12.9622, "lng": 80.1986},
    "Mylapore": {"lat": 13.0339, "lng": 80.2614},
    "Nungambakkam": {"lat": 13.0588, "lng": 80.2406},
    "Perambur": {"lat": 13.1147, "lng": 80.2393},
    "Porur": {"lat": 13.0359, "lng": 80.1564},
    "Purasawalkam": {"lat": 13.0896, "lng": 80.2318},
    "Royapuram": {"lat": 13.1076, "lng": 80.2921},
    "Saidapet": {"lat": 13.0190, "lng": 80.2207},
    "Selaiyur": {"lat": 12.8996, "lng": 80.1179},
    "Sholinganallur": {"lat": 12.8990, "lng": 80.2271},
    "T. Nagar": {"lat": 13.0418, "lng": 80.2341},
    "Tambaram": {"lat": 12.9249, "lng": 80.1000},
    "Thiruvanmiyur": {"lat": 12.9850, "lng": 80.2594},
    "Thoraipakkam": {"lat": 12.9402, "lng": 80.2394},
    "Valasaravakkam": {"lat": 13.0473, "lng": 80.1759},
    "Vandalur": {"lat": 12.8924, "lng": 80.0808},
    "Velachery": {"lat": 12.9692, "lng": 80.2184}
}

# Modern animated UI with dark theme
MODERN_CSS = '''
<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --primary: #00d4aa;
    --primary-dark: #00b894;
    --secondary: #6c5ce7;
    --dark: #1a1a2e;
    --darker: #16213e;
    --light: #f8f9fa;
    --danger: #ff6b6b;
    --warning: #feca57;
    --success: #1dd1a1;
}

body {
    background: linear-gradient(135deg, var(--darker), var(--dark));
    color: var(--light);
    font-family: 'Segoe UI', system-ui, sans-serif;
    min-height: 100vh;
}

.glass {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 20px;
}

.navbar {
    background: rgba(26, 26, 46, 0.9) !important;
    backdrop-filter: blur(20px);
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.hero {
    min-height: 80vh;
    display: flex;
    align-items: center;
    background: linear-gradient(135deg, rgba(108, 92, 231, 0.1), rgba(0, 212, 170, 0.1));
}

.metric-card {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: none;
    overflow: hidden;
    position: relative;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    transition: left 0.5s;
}

.metric-card:hover::before {
    left: 100%;
}

.metric-card:hover {
    transform: translateY(-10px) scale(1.02);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

.value-display {
    font-size: 2.5rem;
    font-weight: 700;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    transition: all 0.3s ease;
}

.alert-card {
    animation: slideIn 0.5s ease-out;
    border-left: 4px solid;
    transition: all 0.3s ease;
}

.alert-card:hover {
    transform: translateX(10px);
}

.alert-critical { border-left-color: var(--danger); }
.alert-high { border-left-color: var(--warning); }
.alert-moderate { border-left-color: var(--primary); }
.alert-good { border-left-color: var(--success); }

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateX(-50px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.05); }
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}

@keyframes typewriter {
    from { width: 0; }
    to { width: 100%; }
}

@keyframes blink-caret {
    from, to { border-color: transparent; }
    50% { border-color: var(--primary); }
}

.pulse { animation: pulse 2s infinite; }
.float { animation: float 3s ease-in-out infinite; }

.typewriter {
    overflow: hidden;
    border-right: 3px solid var(--primary);
    white-space: nowrap;
    margin: 0 auto;
    letter-spacing: 0.15em;
    animation: 
        typewriter 3.5s steps(40, end),
        blink-caret 0.75s step-end infinite;
}

.chart-container {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 15px;
    padding: 20px;
    margin: 20px 0;
    height: 300px;
}

.btn-modern {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    border: none;
    border-radius: 25px;
    padding: 12px 30px;
    font-weight: 600;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.btn-modern::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
    transition: left 0.5s;
}

.btn-modern:hover::before {
    left: 100%;
}

.btn-modern:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(0, 212, 170, 0.3);
}

.gauge {
    width: 120px;
    height: 120px;
    position: relative;
}

.gauge-fill {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: conic-gradient(var(--primary) 0%, var(--secondary) 100%);
    mask: radial-gradient(transparent 50%, #000 51%);
    transition: all 1s ease;
}

.loading {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid rgba(255,255,255,.3);
    border-radius: 50%;
    border-top-color: var(--primary);
    animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.fade-in {
    animation: fadeIn 0.8s ease-in;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}

.area-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 10px;
    max-height: 200px;
    overflow-y: auto;
}

.area-option {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 8px 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    text-align: center;
}

.area-option:hover {
    background: rgba(0, 212, 170, 0.2);
    border-color: var(--primary);
}

.area-option.selected {
    background: rgba(0, 212, 170, 0.3);
    border-color: var(--primary);
    color: var(--primary);
}

.trend-analysis {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 15px;
    padding: 15px;
    margin: 10px 0;
    border-left: 4px solid var(--primary);
}

.trend-up { border-left-color: var(--danger); }
.trend-down { border-left-color: var(--success); }
.trend-stable { border-left-color: var(--warning); }

.live-indicator {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: var(--success);
    border-radius: 50%;
    margin-right: 8px;
    animation: pulse 2s infinite;
}

.map-container {
    height: 200px;
    border-radius: 15px;
    overflow: hidden;
    margin: 15px 0;
}

.enhanced-alert {
    border-radius: 15px;
    margin: 10px 0;
    padding: 15px;
    border-left: 5px solid;
    animation: slideIn 0.5s ease-out;
}

.alert-emergency {
    background: linear-gradient(135deg, rgba(255, 107, 107, 0.2), rgba(255, 107, 107, 0.1));
    border-left-color: var(--danger);
    animation: pulse 2s infinite;
}

.alert-warning {
    background: linear-gradient(135deg, rgba(254, 202, 87, 0.2), rgba(254, 202, 87, 0.1));
    border-left-color: var(--warning);
}

.alert-info {
    background: linear-gradient(135deg, rgba(0, 212, 170, 0.2), rgba(0, 212, 170, 0.1));
    border-left-color: var(--primary);
}

.location-badge {
    background: rgba(108, 92, 231, 0.3);
    border: 1px solid rgba(108, 92, 231, 0.5);
    border-radius: 20px;
    padding: 5px 15px;
    font-size: 0.9em;
    cursor: pointer;
    transition: all 0.3s ease;
}

.location-badge:hover {
    background: rgba(108, 92, 231, 0.5);
    transform: scale(1.05);
}
</style>
'''

def get_base_html(content, user_id=None, username=None):
    return f'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌍 ECOLENS</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    {MODERN_CSS}
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark">
        <div class="container">
            <a class="navbar-brand fw-bold" href="/">
                <i class="fas fa-earth-americas me-2 float"></i>
                ECOLENS
            </a>
            <div class="navbar-nav ms-auto">
                {'<a class="nav-link" href="/dashboard"><i class="fas fa-chart-line me-1"></i> Dashboard</a>' if user_id else ''}
                {'<a class="nav-link" href="/preventions"><i class="fas fa-shield-alt me-1"></i> Preventions</a>' if user_id else ''}
                {'<a class="nav-link" href="/logout"><i class="fas fa-sign-out-alt me-1"></i> Logout (' + (username or '') + ')</a>' if user_id else ''}
                {'<a class="nav-link" href="/login"><i class="fas fa-sign-in-alt me-1"></i> Login</a>' if not user_id else ''}
                {'<a class="nav-link" href="/register"><i class="fas fa-user-plus me-1"></i> Register</a>' if not user_id else ''}
            </div>
        </div>
    </nav>
    
    <div class="container-fluid p-0">
        {content}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://maps.googleapis.com/maps/api/js?key=AIzaSyC0lC6l5p24l1xZkZQg7QdIJ4k9lK2YfY8&libraries=places"></script>
</body>
</html>
'''

# HTML Templates
INDEX_HTML = '''
<div class="hero">
    <div class="container">
        <div class="row align-items-center">
            <div class="col-lg-6 fade-in">
                <h1 class="display-3 fw-bold mb-4 typewriter">
                    ECOLENS
                </h1>
                <p class="lead mb-4">
                    Advanced environmental intelligence platform for Chennai. Real-time tracking of air quality, CO2 emissions, water pollution, and energy consumption with AI-powered insights.
                </p>
                <div class="d-flex gap-3 flex-wrap">
                    <a href="/register" class="btn btn-modern">
                        <i class="fas fa-rocket me-2"></i>Get Started
                    </a>
                    <a href="/login" class="btn btn-outline-light">
                        <i class="fas fa-sign-in-alt me-2"></i>Login
                    </a>
                </div>
                <div class="mt-4">
                    <div class="d-flex align-items-center text-success">
                        <span class="live-indicator"></span>
                        <small>LIVE monitoring active across 30+ Chennai locations</small>
                    </div>
                </div>
            </div>
            <div class="col-lg-6">
                <div class="row text-center">
                    <div class="col-6 mb-4">
                        <div class="glass metric-card p-4">
                            <i class="fas fa-wind fa-3x mb-3 text-primary"></i>
                            <h4>Air Quality</h4>
                            <div class="value-display">45.2</div>
                            <small>Good</small>
                        </div>
                    </div>
                    <div class="col-6 mb-4">
                        <div class="glass metric-card p-4">
                            <i class="fas fa-industry fa-3x mb-3 text-warning"></i>
                            <h4>CO2 Levels</h4>
                            <div class="value-display">415.8</div>
                            <small>Excellent</small>
                        </div>
                    </div>
                    <div class="col-6">
                        <div class="glass metric-card p-4">
                            <i class="fas fa-tint fa-3x mb-3 text-info"></i>
                            <h4>Water Quality</h4>
                            <div class="value-display">28.5</div>
                            <small>Pure</small>
                        </div>
                    </div>
                    <div class="col-6">
                        <div class="glass metric-card p-4">
                            <i class="fas fa-bolt fa-3x mb-3 text-success"></i>
                            <h4>Energy Usage</h4>
                            <div class="value-display">12.3</div>
                            <small>Efficient</small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
'''

def init_db():
    conn = sqlite3.connect('environment.db', check_same_thread=False)
    c = conn.cursor()
    
    # Check if tables exist and get their structure
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    users_table_exists = c.fetchone()
    
    if users_table_exists:
        # Check if area column exists in users table
        c.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in c.fetchall()]
        
        if 'area' not in columns:
            print("🔄 Adding 'area' column to users table...")
            c.execute("ALTER TABLE users ADD COLUMN area TEXT DEFAULT 'Adyar'")
        
        if 'location' not in columns:
            print("🔄 Adding 'location' column to users table...")
            c.execute("ALTER TABLE users ADD COLUMN location TEXT DEFAULT 'Chennai'")
    
    # Create tables if they don't exist
    tables = [
        '''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            location TEXT DEFAULT 'Chennai',
            area TEXT DEFAULT 'Adyar',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''',
        '''CREATE TABLE IF NOT EXISTS environmental_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            air_quality_index REAL,
            co2_emissions REAL,
            water_pollution_index REAL,
            energy_consumption REAL,
            area TEXT,
            latitude REAL,
            longitude REAL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''',
        '''CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            precaution TEXT NOT NULL,
            location TEXT,
            area TEXT,
            is_read INTEGER DEFAULT 0,
            is_emergency INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''',
        '''CREATE TABLE IF NOT EXISTS user_locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            area TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )'''
    ]
    
    for table in tables:
        try:
            c.execute(table)
        except Exception as e:
            print(f"❌ Error creating table: {e}")
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")
    return True

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def generate_sample_data(user_id, area, days=3):
    """Generate sample environmental data for a user in specific Chennai area"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        # Check if data already exists
        c.execute("SELECT COUNT(*) FROM environmental_data WHERE user_id = ?", (user_id,))
        if c.fetchone()[0] > 0:
            conn.close()
            return
        
        base_date = datetime.now() - timedelta(days=days)
        area_coords = CHENNAI_AREAS.get(area, {"lat": 13.0827, "lng": 80.2707})
        
        # Area-specific baseline adjustments for Chennai
        area_factors = {
            'Adyar': {'aqi': 5, 'co2': 10, 'wpi': 3, 'energy': 2},
            'Anna Nagar': {'aqi': 8, 'co2': 15, 'wpi': 5, 'energy': 4},
            'T. Nagar': {'aqi': 12, 'co2': 20, 'wpi': 8, 'energy': 6},
            'Guindy': {'aqi': 10, 'co2': 18, 'wpi': 6, 'energy': 5},
            'Porur': {'aqi': 7, 'co2': 12, 'wpi': 4, 'energy': 3},
            'Tambaram': {'aqi': 6, 'co2': 11, 'wpi': 3, 'energy': 2},
            'Velachery': {'aqi': 9, 'co2': 16, 'wpi': 7, 'energy': 5},
        }
        
        factor = area_factors.get(area, {'aqi': 5, 'co2': 10, 'wpi': 3, 'energy': 2})
        
        for i in range(days * 24):
            timestamp = base_date + timedelta(hours=i)
            hour = timestamp.hour
            day_factor = 1.2 if timestamp.weekday() < 5 else 0.8  # Weekday vs weekend
            
            # Generate realistic data with patterns based on area
            aqi = (45 + factor['aqi']) + 20 * math.sin(i/50) + random.uniform(-10, 10) * day_factor
            co2 = (415 + factor['co2']) + 30 * math.sin(i/100) + random.uniform(-15, 15) * day_factor
            wpi = (25 + factor['wpi']) + 15 * math.sin(i/70) + random.uniform(-8, 8) * day_factor
            energy = (10 + factor['energy']) + 6 * math.sin(i/24) + (5 if 18 <= hour <= 22 else 0) + random.uniform(-2, 2)
            
            c.execute('''INSERT INTO environmental_data 
                        (user_id, timestamp, air_quality_index, co2_emissions, 
                         water_pollution_index, energy_consumption, area, latitude, longitude)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (user_id, timestamp, max(0, aqi), max(300, co2), 
                      max(0, min(100, wpi)), max(0, energy), area, area_coords['lat'], area_coords['lng']))
        
        conn.commit()
        conn.close()
        print(f"✅ Generated sample data for user {user_id} in {area}")
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")

def get_current_readings(user_id):
    """Get the latest environmental readings for a user"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        c.execute('''SELECT air_quality_index, co2_emissions, water_pollution_index, energy_consumption
                     FROM environmental_data 
                     WHERE user_id = ? 
                     ORDER BY timestamp DESC LIMIT 1''', (user_id,))
        data = c.fetchone()
        conn.close()
        
        if data:
            return {
                'air_quality': data[0],
                'co2_emissions': data[1],
                'water_pollution': data[2],
                'energy_consumption': data[3]
            }
        return None
    except Exception as e:
        print(f"❌ Error getting current readings: {e}")
        return None

def get_trend_data(user_id, days=1):
    """Get trend data for charts"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        cutoff = datetime.now() - timedelta(days=days)
        c.execute('''SELECT timestamp, air_quality_index, co2_emissions, 
                            water_pollution_index, energy_consumption
                     FROM environmental_data 
                     WHERE user_id = ? AND timestamp > ? 
                     ORDER BY timestamp''', (user_id, cutoff))
        
        data = c.fetchall()
        conn.close()
        return data
    except Exception as e:
        print(f"❌ Error getting trend data: {e}")
        return []

def analyze_trends(user_id, hours=24):
    """Analyze trends and provide insights"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        cutoff = datetime.now() - timedelta(hours=hours)
        c.execute('''SELECT air_quality_index, co2_emissions, water_pollution_index, energy_consumption
                     FROM environmental_data 
                     WHERE user_id = ? AND timestamp > ? 
                     ORDER BY timestamp''', (user_id, cutoff))
        
        data = c.fetchall()
        conn.close()
        
        if len(data) < 2:
            return []
        
        # Calculate trends (simple linear regression slope)
        trends = []
        metrics = ['air_quality', 'co2_emissions', 'water_pollution', 'energy_consumption']
        
        for i, metric in enumerate(metrics):
            values = [row[i] for row in data]
            if len(values) > 1:
                # Simple trend calculation
                first_half = sum(values[:len(values)//2]) / (len(values)//2)
                second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
                trend = (second_half - first_half) / first_half * 100  # Percentage change
                
                trends.append({
                    'metric': metric,
                    'trend': trend,
                    'current': values[-1],
                    'direction': 'up' if trend > 5 else 'down' if trend < -5 else 'stable'
                })
        
        return trends
        
    except Exception as e:
        print(f"❌ Error analyzing trends: {e}")
        return []

def generate_trend_alerts(user_id, trends):
    """Generate alerts based on trend analysis"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        alerts = []
        precautions = {
            'air_quality': {
                'up': "🚨 AIR QUALITY CRISIS! Wear N95 masks, use air purifiers, avoid outdoor activities. Close windows during peak hours.",
                'down': "✅ Air quality improving! Good time for outdoor activities with precautions.",
                'stable': "🌫️ Air quality stable. Continue using preventive measures and monitor regularly."
            },
            'co2_emissions': {
                'up': "💨 CO2 SPIKE DETECTED! Immediate ventilation required. Add indoor plants, reduce energy consumption, check appliances.",
                'down': "🌿 CO2 levels improving! Maintain good ventilation practices and continue monitoring.",
                'stable': "💡 CO2 levels stable. Regular monitoring and proper ventilation recommended."
            },
            'water_pollution': {
                'up': "💧 WATER CONTAMINATION ALERT! Use RO filters, boil water before use. Avoid direct consumption. Report to authorities.",
                'down': "✅ Water quality improving! Continue using filtration systems and regular testing.",
                'stable': "🚰 Water quality stable. Maintain filtration systems and conduct regular tests."
            },
            'energy_consumption': {
                'up': "⚡ ENERGY CRISIS! High consumption detected. Turn off unused appliances, switch to LED, optimize usage patterns immediately.",
                'down': "💡 Energy usage optimized! Excellent conservation efforts. Maintain efficient practices.",
                'stable': "🔌 Energy consumption stable. Look for optimization opportunities and monitor usage."
            }
        }
        
        for trend in trends:
            if abs(trend['trend']) > 10:  # Significant change
                severity = 'critical' if abs(trend['trend']) > 20 else 'high'
                is_emergency = 1 if abs(trend['trend']) > 25 else 0
                direction = trend['direction']
                metric_name = trend['metric'].replace('_', ' ').title()
                
                message = f"📈 {metric_name} trending {direction.upper()} by {abs(trend['trend']):.1f}%"
                precaution = precautions[trend['metric']][direction]
                
                alerts.append({
                    'type': trend['metric'],
                    'severity': severity,
                    'message': message,
                    'precaution': precaution,
                    'is_emergency': is_emergency
                })
        
        # Insert alerts
        for alert in alerts:
            c.execute('''INSERT INTO alerts (user_id, alert_type, severity, message, precaution, 
                         location, area, is_emergency)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', 
                     (user_id, alert['type'], alert['severity'], alert['message'], 
                      alert['precaution'], 'Chennai', session.get('area', 'Adyar'), alert['is_emergency']))
        
        conn.commit()
        conn.close()
        return len(alerts)
        
    except Exception as e:
        print(f"❌ Error generating trend alerts: {e}")
        return 0

def generate_alerts(user_id):
    """Generate alerts based on current environmental data"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        # Get latest readings
        c.execute('''SELECT air_quality_index, co2_emissions, water_pollution_index, energy_consumption
                     FROM environmental_data 
                     WHERE user_id = ? 
                     ORDER BY timestamp DESC LIMIT 1''', (user_id,))
        data = c.fetchone()
        
        if not data:
            conn.close()
            return 0
        
        aqi, co2, wpi, energy = data
        alerts = []
        
        # Enhanced alert thresholds with emergency levels
        if aqi > 300:
            alerts.append(('air_quality', 'critical', '🚨 DANGEROUS AIR QUALITY EMERGENCY! Avoid all outdoor activities', 'Wear N95 masks, use air purifiers, stay indoors. EMERGENCY PROTOCOL ACTIVATED.', 1))
        elif aqi > 200:
            alerts.append(('air_quality', 'high', '⚠️ POOR AIR QUALITY ALERT! Sensitive groups take immediate action', 'Limit outdoor exposure, use masks, close windows. Monitor continuously.', 0))
        elif aqi > 100:
            alerts.append(('air_quality', 'moderate', '🌫️ MODERATE AIR POLLUTION DETECTED', 'Sensitive individuals should take precautions. Use air purifiers.', 0))
        
        if co2 > 1000:
            alerts.append(('co2_emissions', 'critical', '🚨 CRITICAL CO2 LEVELS! VENTILATE IMMEDIATELY', 'Open all windows, use exhaust fans, evacuate if necessary. EMERGENCY.', 1))
        elif co2 > 800:
            alerts.append(('co2_emissions', 'high', '💨 HIGH CO2 DETECTED! Increase ventilation now', 'Improve air circulation immediately. Check gas appliances.', 0))
        
        if wpi > 80:
            alerts.append(('water_pollution', 'critical', '🚨 WATER CONTAMINATION CRITICAL! DO NOT CONSUME', 'Use RO filters, boil water. Avoid all consumption. REPORT TO AUTHORITIES.', 1))
        elif wpi > 60:
            alerts.append(('water_pollution', 'high', '💧 WATER QUALITY POOR! Use filtration immediately', 'Install water filters, test regularly. Avoid direct consumption.', 0))
        
        if energy > 25:
            alerts.append(('energy_consumption', 'critical', '⚡ CRITICAL ENERGY USAGE! REVIEW IMMEDIATELY', 'Turn off unused devices, check for faults. HIGH RISK OF OUTAGE.', 1))
        elif energy > 20:
            alerts.append(('energy_consumption', 'high', '💡 HIGH ENERGY CONSUMPTION DETECTED', 'Optimize usage patterns. Check appliance efficiency.', 0))
        
        # Insert alerts
        for alert_type, severity, message, precaution, is_emergency in alerts:
            c.execute('''INSERT INTO alerts (user_id, alert_type, severity, message, precaution, 
                         location, area, is_emergency)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', 
                     (user_id, alert_type, severity, message, precaution, 'Chennai', session.get('area', 'Adyar'), is_emergency))
        
        conn.commit()
        conn.close()
        return len(alerts)
        
    except Exception as e:
        print(f"❌ Error generating alerts: {e}")
        return 0

def get_user_alerts(user_id):
    """Get unread alerts for a user"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        c.execute('''SELECT id, alert_type, severity, message, precaution, timestamp, is_emergency
                     FROM alerts 
                     WHERE user_id = ? AND is_read = 0 
                     ORDER BY is_emergency DESC, timestamp DESC LIMIT 15''', (user_id,))
        alerts = c.fetchall()
        conn.close()
        return alerts
    except Exception as e:
        print(f"❌ Error getting alerts: {e}")
        return []

def get_user_locations(user_id):
    """Get all locations for a user"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        c.execute('''SELECT area, latitude, longitude, is_active 
                     FROM user_locations 
                     WHERE user_id = ? 
                     ORDER BY is_active DESC, created_at DESC''', (user_id,))
        locations = c.fetchall()
        conn.close()
        return locations
    except Exception as e:
        print(f"❌ Error getting user locations: {e}")
        return []

def add_user_location(user_id, area, lat, lng):
    """Add a new location for user"""
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        
        # Deactivate other locations
        c.execute('UPDATE user_locations SET is_active = 0 WHERE user_id = ?', (user_id,))
        
        # Add new location
        c.execute('''INSERT INTO user_locations (user_id, area, latitude, longitude, is_active)
                     VALUES (?, ?, ?, ?, 1)''', (user_id, area, lat, lng))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error adding user location: {e}")
        return False

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect('/dashboard')
    return get_base_html(INDEX_HTML, user_id=None, username=None)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect('/dashboard')
    
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        location = 'Chennai'
        area = request.form.get('area', 'Adyar')
        
        try:
            conn = sqlite3.connect('environment.db', check_same_thread=False)
            c = conn.cursor()
            
            # Check if username or email already exists
            c.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
            existing_user = c.fetchone()
            if existing_user:
                error = 'Username or email already exists'
            else:
                c.execute('INSERT INTO users (username, password_hash, email, location, area) VALUES (?, ?, ?, ?, ?)',
                         (username, hash_password(password), email, location, area))
                user_id = c.lastrowid
                
                # Add user location
                area_coords = CHENNAI_AREAS.get(area, {"lat": 13.0827, "lng": 80.2707})
                c.execute('''INSERT INTO user_locations (user_id, area, latitude, longitude, is_active)
                             VALUES (?, ?, ?, ?, 1)''', (user_id, area, area_coords['lat'], area_coords['lng']))
                
                conn.commit()
                
                generate_sample_data(user_id, area)
                
                session['user_id'] = user_id
                session['username'] = username
                session['location'] = location
                session['area'] = area
                
                conn.close()
                
                success_html = '''
                <div class="hero">
                    <div class="container text-center">
                        <div class="glass p-5 mx-auto" style="max-width: 500px;">
                            <i class="fas fa-check-circle fa-5x text-success mb-4 pulse"></i>
                            <h2>Welcome to ECOLENS!</h2>
                            <p class="mb-4">Your account has been created successfully.</p>
                            <a href="/dashboard" class="btn btn-modern">
                                <i class="fas fa-rocket me-2"></i>Launch Dashboard
                            </a>
                        </div>
                    </div>
                </div>
                '''
                return get_base_html(success_html, user_id=None, username=None)
            
        except sqlite3.IntegrityError as e:
            error = 'Username or email already exists'
        except Exception as e:
            error = f'Registration error: {str(e)}'
        finally:
            try:
                conn.close()
            except:
                pass
    
    areas_options = ''.join([f'<div class="area-option" data-area="{area}">{area}</div>' for area in CHENNAI_AREAS.keys()])
    
    register_html = f'''
    <div class="hero">
        <div class="container">
            <div class="row justify-content-center">
                <div class="col-md-8">
                    <div class="glass p-5 fade-in">
                        <h2 class="text-center mb-4"><i class="fas fa-user-plus me-2"></i>Create ECOLENS Account</h2>
                        {f'<div class="alert alert-danger">{error}</div>' if error else ''}
                        <form method="POST" id="registerForm">
                            <div class="row">
                                <div class="col-md-6">
                                    <div class="mb-3">
                                        <label class="form-label">Username</label>
                                        <input type="text" name="username" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Email</label>
                                        <input type="email" name="email" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" required>
                                    </div>
                                </div>
                                <div class="col-md-6">
                                    <div class="mb-3">
                                        <label class="form-label">Location</label>
                                        <input type="text" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" value="Chennai" readonly>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Select Area in Chennai</label>
                                        <input type="hidden" name="area" id="selectedArea" value="Adyar" required>
                                        <div class="area-grid" id="areaGrid">
                                            {areas_options}
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div class="mb-4">
                                <label class="form-label">Password</label>
                                <input type="password" name="password" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" required minlength="6">
                            </div>
                            <button type="submit" class="btn btn-modern w-100">
                                <i class="fas fa-rocket me-2"></i>Create Account
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Area selection functionality
        document.querySelectorAll('.area-option').forEach(option => {{
            option.addEventListener('click', function() {{
                document.querySelectorAll('.area-option').forEach(opt => opt.classList.remove('selected'));
                this.classList.add('selected');
                document.getElementById('selectedArea').value = this.getAttribute('data-area');
            }});
        }});

        // Select first area by default
        document.querySelector('.area-option').classList.add('selected');
    </script>
    '''
    
    return get_base_html(register_html, user_id=None, username=None)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect('/dashboard')
    
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        try:
            conn = sqlite3.connect('environment.db', check_same_thread=False)
            c = conn.cursor()
            c.execute('SELECT id, username, password_hash, location, area FROM users WHERE username = ?', (username,))
            user = c.fetchone()
            conn.close()
            
            if user and user[2] == hash_password(password):
                session['user_id'] = user[0]
                session['username'] = user[1]
                session['location'] = user[3] or 'Chennai'
                session['area'] = user[4] or 'Adyar'
                return redirect('/dashboard')
            else:
                error = 'Invalid credentials'
        except Exception as e:
            error = f'Login error: {str(e)}'
    
    login_html = f'''
    <div class="hero">
        <div class="container">
            <div class="row justify-content-center">
                <div class="col-md-5">
                    <div class="glass p-5 fade-in">
                        <h2 class="text-center mb-4"><i class="fas fa-sign-in-alt me-2"></i>Welcome to ECOLENS</h2>
                        {f'<div class="alert alert-danger">{error}</div>' if error else ''}
                        <form method="POST">
                            <div class="mb-3">
                                <label class="form-label">Username</label>
                                <input type="text" name="username" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" required>
                            </div>
                            <div class="mb-4">
                                <label class="form-label">Password</label>
                                <input type="password" name="password" class="form-control glass" style="background: rgba(255,255,255,0.1); border: none; color: white;" required>
                            </div>
                            <button type="submit" class="btn btn-modern w-100 mb-3">
                                <i class="fas fa-sign-in-alt me-2"></i>Login
                            </button>
                            <div class="text-center">
                                <small>Don't have an account? <a href="/register" class="text-primary">Register here</a></small>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
    '''
    
    return get_base_html(login_html, user_id=None, username=None)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/dashboard')
@login_required
def dashboard():
    try:
        # Generate alerts and get data
        alert_count = generate_alerts(session['user_id'])
        readings = get_current_readings(session['user_id'])
        alerts = get_user_alerts(session['user_id'])
        trends = analyze_trends(session['user_id'])
        trend_alert_count = generate_trend_alerts(session['user_id'], trends)
        user_locations = get_user_locations(session['user_id'])
        
        # Create metrics HTML
        metrics_html = ''
        if readings:
            metrics = [
                ('air_quality', 'Air Quality', 'fas fa-wind', '#00d4aa', f"{readings['air_quality']:.1f}", 'AQI'),
                ('co2_emissions', 'CO2 Levels', 'fas fa-industry', '#feca57', f"{readings['co2_emissions']:.1f}", 'ppm'),
                ('water_pollution', 'Water Quality', 'fas fa-tint', '#6c5ce7', f"{readings['water_pollution']:.1f}", 'WPI'),
                ('energy_consumption', 'Energy Usage', 'fas fa-bolt', '#ff6b6b', f"{readings['energy_consumption']:.1f}", 'kWh')
            ]
            
            for metric_id, title, icon, color, value, unit in metrics:
                metrics_html += f'''
                <div class="col-lg-3 col-md-6 mb-4">
                    <div class="glass metric-card p-4 text-center fade-in">
                        <i class="{icon} fa-2x mb-3" style="color: {color}"></i>
                        <h5 class="mb-2">{title}</h5>
                        <div class="value-display" id="{metric_id}-value">{value}</div>
                        <small class="text-muted">{unit}</small>
                    </div>
                </div>
                '''
        else:
            metrics_html = '<div class="col-12 text-center"><p>No data available. Generating sample data...</p></div>'
            generate_sample_data(session['user_id'], session.get('area', 'Adyar'))
        
        # Create trend analysis HTML
        trends_html = ''
        for trend in trends:
            trend_class = f'trend-{trend["direction"]}'
            trend_icon = '📈' if trend['direction'] == 'up' else '📉' if trend['direction'] == 'down' else '➡️'
            trends_html += f'''
            <div class="trend-analysis {trend_class}">
                <div class="d-flex justify-content-between align-items-center">
                    <h6 class="mb-1">{trend_icon} {trend["metric"].replace("_", " ").title()}</h6>
                    <span class="badge {'bg-danger' if trend['direction'] == 'up' else 'bg-success' if trend['direction'] == 'down' else 'bg-warning'}">
                        {trend['trend']:+.1f}%
                    </span>
                </div>
                <small class="text-muted">Current: {trend['current']:.1f}</small>
            </div>
            '''
        
        if not trends_html:
            trends_html = '<p class="text-center text-muted">No significant trends detected in the last 24 hours.</p>'
        
        # Create enhanced alerts HTML
        alerts_html = ''
        alert_classes = {
            'critical': 'alert-emergency',
            'high': 'alert-warning',
            'moderate': 'alert-info',
            'good': 'alert-info'
        }
        
        emergency_count = 0
        for alert_id, alert_type, severity, message, precaution, timestamp, is_emergency in alerts:
            alert_class = alert_classes.get(severity, 'alert-info')
            if is_emergency:
                emergency_count += 1
                alert_class = 'alert-emergency'
            
            alerts_html += f'''
            <div class="enhanced-alert {alert_class}">
                <div class="d-flex align-items-start">
                    <i class="{'fas fa-exclamation-triangle' if is_emergency else 'fas fa-exclamation-circle'} fa-2x me-3 mt-1"></i>
                    <div class="flex-grow-1">
                        <h6 class="mb-1">{'🚨 EMERGENCY: ' if is_emergency else ''}{message}</h6>
                        <p class="mb-1 small">{precaution}</p>
                        <small class="text-muted">{timestamp}</small>
                    </div>
                    <button class="btn btn-sm btn-outline-light mark-read" data-id="{alert_id}">
                        <i class="fas fa-check"></i>
                    </button>
                </div>
            </div>
            '''
        
        if not alerts:
            alerts_html = '<p class="text-center text-muted">No active alerts 🎉</p>'

        # Create locations HTML
        locations_html = ''
        for area, lat, lng, is_active in user_locations:
            active_class = 'selected' if is_active else ''
            locations_html += f'''
            <div class="area-option {active_class}" data-area="{area}" data-lat="{lat}" data-lng="{lng}">
                {area} {'📍' if is_active else ''}
            </div>
            '''
        
        # Chennai areas options for modal
        areas_options = ''.join([f'<div class="area-option" data-area="{area}" data-lat="{coords["lat"]}" data-lng="{coords["lng"]}">{area}</div>' for area, coords in CHENNAI_AREAS.items()])
        
        dashboard_content = f'''
        <div class="container-fluid py-4">
            <!-- Header -->
            <div class="row mb-4">
                <div class="col">
                    <h1 class="display-5 fw-bold">
                        <i class="fas fa-chart-line me-2"></i>ECOLENS Dashboard
                    </h1>
                    <div class="d-flex align-items-center flex-wrap gap-2">
                        <p class="lead mb-0">Welcome back, {session['username']}!</p>
                        <span class="location-badge" data-bs-toggle="modal" data-bs-target="#locationModal">
                            <i class="fas fa-map-marker-alt me-1"></i>{session.get('area', 'Adyar')}, {session.get('location', 'Chennai')}
                        </span>
                        <span class="d-flex align-items-center text-success">
                            <span class="live-indicator"></span>
                            <small>LIVE</small>
                        </span>
                    </div>
                </div>
                <div class="col-auto">
                    <button id="refreshData" class="btn btn-outline-light">
                        <i class="fas fa-sync-alt me-2"></i>Refresh
                    </button>
                </div>
            </div>

            <!-- Emergency Banner -->
            {f'<div class="alert-emergency text-center mb-4"><i class="fas fa-exclamation-triangle me-2"></i><strong>EMERGENCY ALERT:</strong> {emergency_count} critical situation(s) detected - Immediate action required!</div>' if emergency_count > 0 else ''}

            <!-- Metrics Grid -->
            <div class="row">
                {metrics_html}
            </div>

            <!-- Live Map and Trends -->
            <div class="row mt-4">
                <!-- Map Column -->
                <div class="col-lg-4">
                    <div class="glass p-4">
                        <h4><i class="fas fa-map me-2"></i>Live Location Map</h4>
                        <div id="liveMap" class="map-container">
                            <div class="d-flex justify-content-center align-items-center h-100">
                                <div class="text-center">
                                    <i class="fas fa-map-marked-alt fa-3x text-primary mb-3"></i>
                                    <p>Live monitoring: {session.get('area', 'Adyar')}</p>
                                    <small class="text-muted">Real-time environmental tracking</small>
                                </div>
                            </div>
                        </div>
                        <div class="mt-3">
                            <h6>Your Locations:</h6>
                            <div class="area-grid" style="max-height: 120px;">
                                {locations_html}
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Trends Column -->
                <div class="col-lg-8">
                    <div class="glass p-4">
                        <h4><i class="fas fa-chart-line me-2"></i>AI Trend Analysis</h4>
                        <div style="max-height: 300px; overflow-y: auto;">
                            {trends_html}
                        </div>
                    </div>
                </div>
            </div>

            <!-- Charts Row -->
            <div class="row mt-4">
                <div class="col-12">
                    <div class="glass p-4">
                        <h4><i class="fas fa-chart-bar me-2"></i>Real-time Environmental Trends</h4>
                        <div class="chart-container">
                            <canvas id="trendChart" height="250"></canvas>
                        </div>
                        <div class="btn-group w-100 mt-3">
                            <button class="btn btn-outline-light timeframe-btn active" data-days="1">24H</button>
                            <button class="btn btn-outline-light timeframe-btn" data-days="3">3D</button>
                            <button class="btn btn-outline-light timeframe-btn" data-days="7">7D</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Enhanced Alerts Row -->
            <div class="row mt-4">
                <div class="col-12">
                    <div class="glass p-4">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h4><i class="fas fa-bell me-2"></i>Enhanced Alerts & Precautions</h4>
                            <div>
                                <span class="badge bg-danger me-2">{emergency_count} EMERGENCY</span>
                                <span class="badge bg-warning">{len(alerts)} TOTAL</span>
                            </div>
                        </div>
                        <div id="alerts-container" style="max-height: 400px; overflow-y: auto;">
                            {alerts_html}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Location Modal -->
        <div class="modal fade" id="locationModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content glass" style="background: rgba(26, 26, 46, 0.95);">
                    <div class="modal-header">
                        <h5 class="modal-title"><i class="fas fa-map-marker-alt me-2"></i>Manage Locations</h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col-md-6">
                                <h6>Add New Location:</h6>
                                <div class="area-grid" style="max-height: 300px; overflow-y: auto;">
                                    {areas_options}
                                </div>
                                <input type="hidden" id="selectedArea" value="{session.get('area', 'Adyar')}">
                                <input type="hidden" id="selectedLat">
                                <input type="hidden" id="selectedLng">
                            </div>
                            <div class="col-md-6">
                                <h6>Your Saved Locations:</h6>
                                <div id="savedLocations" class="area-grid" style="max-height: 300px; overflow-y: auto;">
                                    {locations_html}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-modern" id="saveLocation">Save & Switch Location</button>
                    </div>
                </div>
            </div>
        </div>

        <script>
        let trendChart = null;
        let liveDataInterval = null;

        // Initialize live map
        function initMap() {{
            const area = "{session.get('area', 'Adyar')}";
            const coords = {CHENNAI_AREAS.get(session.get('area', 'Adyar'), {"lat": 13.0827, "lng": 80.2707})};
            
            const mapElement = document.getElementById('liveMap');
            if (mapElement && window.google) {{
                const map = new google.maps.Map(mapElement, {{
                    center: coords,
                    zoom: 13,
                    styles: [
                        {{
                            "featureType": "all",
                            "elementType": "geometry",
                            "stylers": [{{ "color": "#1a1a2e" }}]
                        }},
                        {{
                            "featureType": "all",
                            "elementType": "labels.text.fill",
                            "stylers": [{{ "color": "#f8f9fa" }}]
                        }}
                    ]
                }});
                
                new google.maps.Marker({{
                    position: coords,
                    map: map,
                    title: area,
                    icon: {{
                        url: "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(
                            '<svg width="32" height="32" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><circle cx="16" cy="16" r="12" fill="#00d4aa" stroke="#ffffff" stroke-width="2"/></svg>'
                        )
                    }}
                }});
            }}
        }}

        // Load chart data
        function loadChartData(days = 1) {{
            fetch("/api/trend_data?days=" + days)
                .then(r => {{
                    if (!r.ok) throw new Error('Network response was not ok');
                    return r.json();
                }})
                .then(data => {{
                    console.log('Chart data received:', data);
                    if (data && data.length > 0) {{
                        const labels = data.map(d => new Date(d.timestamp).toLocaleTimeString());
                        const aqiData = data.map(d => d.air_quality);
                        const co2Data = data.map(d => d.co2_emissions);
                        const waterData = data.map(d => d.water_pollution);
                        const energyData = data.map(d => d.energy_consumption);
                        
                        if (trendChart) {{
                            trendChart.destroy();
                        }}
                        
                        const ctx = document.getElementById('trendChart').getContext('2d');
                        trendChart = new Chart(ctx, {{
                            type: 'line',
                            data: {{
                                labels: labels,
                                datasets: [
                                    {{
                                        label: 'Air Quality',
                                        data: aqiData,
                                        borderColor: '#00d4aa',
                                        backgroundColor: 'rgba(0, 212, 170, 0.1)',
                                        tension: 0.4,
                                        fill: true,
                                        borderWidth: 2
                                    }},
                                    {{
                                        label: 'CO2 Levels',
                                        data: co2Data,
                                        borderColor: '#feca57',
                                        backgroundColor: 'rgba(254, 202, 87, 0.1)',
                                        tension: 0.4,
                                        fill: true,
                                        borderWidth: 2
                                    }},
                                    {{
                                        label: 'Water Quality',
                                        data: waterData,
                                        borderColor: '#6c5ce7',
                                        backgroundColor: 'rgba(108, 92, 231, 0.1)',
                                        tension: 0.4,
                                        fill: true,
                                        borderWidth: 2
                                    }},
                                    {{
                                        label: 'Energy Usage',
                                        data: energyData,
                                        borderColor: '#ff6b6b',
                                        backgroundColor: 'rgba(255, 107, 107, 0.1)',
                                        tension: 0.4,
                                        fill: true,
                                        borderWidth: 2
                                    }}
                                ]
                            }},
                            options: {{
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: {{
                                    legend: {{
                                        labels: {{ 
                                            color: 'white',
                                            font: {{ size: 11 }}
                                        }}
                                    }},
                                    tooltip: {{
                                        mode: 'index',
                                        intersect: false
                                    }}
                                }},
                                scales: {{
                                    x: {{ 
                                        ticks: {{ color: 'white' }},
                                        grid: {{ color: 'rgba(255,255,255,0.1)' }}
                                    }},
                                    y: {{ 
                                        ticks: {{ color: 'white' }},
                                        grid: {{ color: 'rgba(255,255,255,0.1)' }}
                                    }}
                                }},
                                interaction: {{
                                    mode: 'nearest',
                                    axis: 'x',
                                    intersect: false
                                }}
                            }}
                        }});
                    }} else {{
                        console.log('No data available for chart');
                        const chartContainer = document.querySelector('.chart-container');
                        if (chartContainer && !chartContainer.querySelector('.no-data')) {{
                            chartContainer.innerHTML = '<div class="no-data text-center text-muted"><p>No trend data available yet. Data will appear after monitoring.</p></div>';
                        }}
                    }}
                }})
                .catch(error => {{
                    console.error('Error loading chart data:', error);
                    const chartContainer = document.querySelector('.chart-container');
                    if (chartContainer) {{
                        chartContainer.innerHTML = '<div class="no-data text-center text-muted"><p>Error loading chart data. Please try again.</p></div>';
                    }}
                }});
        }}

        // Live data updates
        function startLiveUpdates() {{
            // Update metrics every 30 seconds
            liveDataInterval = setInterval(() => {{
                fetch('/api/current_readings')
                    .then(r => r.json())
                    .then(data => {{
                        if (data) {{
                            document.getElementById('air_quality-value').textContent = data.air_quality.toFixed(1);
                            document.getElementById('co2_emissions-value').textContent = data.co2_emissions.toFixed(1);
                            document.getElementById('water_pollution-value').textContent = data.water_pollution.toFixed(1);
                            document.getElementById('energy_consumption-value').textContent = data.energy_consumption.toFixed(1);
                        }}
                    }});
            }}, 30000);
        }}

        // Area selection functionality
        function setupAreaSelection() {{
            document.querySelectorAll('.area-option').forEach(option => {{
                option.addEventListener('click', function() {{
                    document.querySelectorAll('.area-option').forEach(opt => opt.classList.remove('selected'));
                    this.classList.add('selected');
                    document.getElementById('selectedArea').value = this.getAttribute('data-area');
                    document.getElementById('selectedLat').value = this.getAttribute('data-lat');
                    document.getElementById('selectedLng').value = this.getAttribute('data-lng');
                }});
            }});

            // Select current area
            const currentArea = "{session.get('area', 'Adyar')}";
            document.querySelectorAll('.area-option').forEach(option => {{
                if (option.getAttribute('data-area') === currentArea) {{
                    option.classList.add('selected');
                    document.getElementById('selectedLat').value = option.getAttribute('data-lat');
                    document.getElementById('selectedLng').value = option.getAttribute('data-lng');
                }}
            }});
        }}

        // Interactive elements
        document.getElementById('refreshData').addEventListener('click', () => {{
            const btn = document.getElementById('refreshData');
            const originalHtml = btn.innerHTML;
            btn.innerHTML = '<span class="loading"></span> Loading...';
            setTimeout(() => {{
                location.reload();
            }}, 1000);
        }});

        document.getElementById('saveLocation').addEventListener('click', () => {{
            const newArea = document.getElementById('selectedArea').value;
            const lat = document.getElementById('selectedLat').value;
            const lng = document.getElementById('selectedLng').value;
            
            fetch('/api/update_location', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{
                    area: newArea,
                    latitude: lat,
                    longitude: lng
                }})
            }})
            .then(r => r.json())
            .then(data => {{
                if (data.success) {{
                    const modal = bootstrap.Modal.getInstance(document.getElementById('locationModal'));
                    modal.hide();
                    location.reload();
                }} else {{
                    alert('Error updating location: ' + (data.error || 'Unknown error'));
                }}
            }})
            .catch(error => {{
                alert('Error updating location: ' + error);
            }});
        }});

        document.querySelectorAll('.mark-read').forEach(btn => {{
            btn.addEventListener('click', function() {{
                const alertId = this.getAttribute('data-id');
                fetch('/api/mark_alert_read', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{alert_id: alertId}})
                }}).then(() => {{
                    this.closest('.enhanced-alert').style.opacity = '0.5';
                    setTimeout(() => this.closest('.enhanced-alert').remove(), 500);
                }});
            }});
        }});

        document.querySelectorAll('.timeframe-btn').forEach(btn => {{
            btn.addEventListener('click', function() {{
                document.querySelectorAll('.timeframe-btn').forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                const days = parseInt(this.getAttribute('data-days'));
                loadChartData(days);
            }});
        }});

        // Initialize
        document.addEventListener('DOMContentLoaded', function() {{
            loadChartData(1);
            setupAreaSelection();
            startLiveUpdates();
            
            // Initialize map when Google Maps loads
            if (window.google) {{
                initMap();
            }} else {{
                window.initMap = initMap;
            }}
            
            // Fix typewriter animation
            const typewriter = document.querySelector('.typewriter');
            if (typewriter) {{
                typewriter.style.animation = 'none';
                setTimeout(() => {{
                    typewriter.style.animation = 'typewriter 3.5s steps(40, end), blink-caret 0.75s step-end infinite';
                }}, 10);
            }}
        }});

        // Cleanup on page unload
        window.addEventListener('beforeunload', () => {{
            if (liveDataInterval) {{
                clearInterval(liveDataInterval);
            }}
        }});
        </script>
        '''
        
        return get_base_html(dashboard_content, 
                           user_id=session['user_id'], 
                           username=session['username'])
        
    except Exception as e:
        error_html = f'''
        <div class="hero">
            <div class="container text-center">
                <div class="glass p-5">
                    <i class="fas fa-exclamation-triangle fa-5x text-warning mb-4"></i>
                    <h2>Dashboard Error</h2>
                    <p class="mb-4">There was an error loading the dashboard: {str(e)}</p>
                    <a href="/" class="btn btn-modern">Return Home</a>
                </div>
            </div>
        </div>
        '''
        return get_base_html(error_html, user_id=session.get('user_id'), username=session.get('username'))

# API Routes
@app.route('/api/trend_data')
@login_required
def api_trend_data():
    days = request.args.get('days', 1, type=int)
    data = get_trend_data(session['user_id'], days)
    
    # Convert datetime objects to strings for JSON serialization
    formatted_data = []
    for row in data:
        formatted_data.append({
            'timestamp': row[0],
            'air_quality': float(row[1]) if row[1] is not None else 0,
            'co2_emissions': float(row[2]) if row[2] is not None else 0,
            'water_pollution': float(row[3]) if row[3] is not None else 0,
            'energy_consumption': float(row[4]) if row[4] is not None else 0
        })
    
    return jsonify(formatted_data)

@app.route('/api/current_readings')
@login_required
def api_current_readings():
    readings = get_current_readings(session['user_id'])
    if readings:
        return jsonify(readings)
    return jsonify({'error': 'No data available'})

@app.route('/api/update_location', methods=['POST'])
@login_required
def api_update_location():
    data = request.get_json()
    new_area = data.get('area', 'Adyar')
    lat = data.get('latitude')
    lng = data.get('longitude')
    
    try:
        # Update area in database
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        c.execute('UPDATE users SET area = ? WHERE id = ?', (new_area, session['user_id']))
        
        # Add user location
        if lat and lng:
            add_user_location(session['user_id'], new_area, lat, lng)
        
        # Regenerate sample data for new area
        generate_sample_data(session['user_id'], new_area)
        
        conn.commit()
        conn.close()
        
        # Update session
        session['area'] = new_area
        
        return jsonify({'success': True, 'area': new_area})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/mark_alert_read', methods=['POST'])
@login_required
def api_mark_alert_read():
    data = request.get_json()
    try:
        conn = sqlite3.connect('environment.db', check_same_thread=False)
        c = conn.cursor()
        c.execute('UPDATE alerts SET is_read = 1 WHERE id = ? AND user_id = ?', 
                 (data['alert_id'], session['user_id']))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/preventions')
@login_required
def preventions():
    preventions_html = '''
    <div class="container-fluid py-4">
        <div class="row">
            <div class="col">
                <h1 class="display-5 fw-bold">
                    <i class="fas fa-shield-alt me-2"></i>ECOLENS Preventions
                </h1>
                <p class="lead">AI-powered environmental protection strategies for Chennai</p>
            </div>
        </div>
        
        <div class="row mt-4">
            <div class="col-md-6 mb-4">
                <div class="glass p-4">
                    <h4><i class="fas fa-wind me-2 text-primary"></i>Air Quality Protection</h4>
                    <ul>
                        <li>Use HEPA air purifiers with smart sensors</li>
                        <li>Install real-time air quality monitors</li>
                        <li>Add air-purifying plants: Areca Palm, Snake Plant</li>
                        <li>Use Chennai Metro to reduce vehicle emissions</li>
                        <li>Smart ventilation systems with pollution sensors</li>
                    </ul>
                </div>
            </div>
            <div class="col-md-6 mb-4">
                <div class="glass p-4">
                    <h4><i class="fas fa-industry me-2 text-warning"></i>CO2 Reduction</h4>
                    <ul>
                        <li>5-star rated energy-efficient appliances</li>
                        <li>Solar panel installations with monitoring</li>
                        <li>Electric vehicle charging stations</li>
                        <li>Smart tree plantation drives</li>
                        <li>AI-optimized energy consumption</li>
                    </ul>
                </div>
            </div>
            <div class="col-md-6 mb-4">
                <div class="glass p-4">
                    <h4><i class="fas fa-tint me-2 text-info"></i>Water Conservation</h4>
                    <ul>
                        <li>Smart leak detection systems</li>
                        <li>AI-powered water quality monitoring</li>
                        <li>Rainwater harvesting with filtration</li>
                        <li>RO waste water recycling systems</li>
                        <li>Real-time water quality alerts</li>
                    </ul>
                </div>
            </div>
            <div class="col-md-6 mb-4">
                <div class="glass p-4">
                    <h4><i class="fas fa-bolt me-2 text-success"></i>Energy Efficiency</h4>
                    <ul>
                        <li>Smart LED lighting with motion sensors</li>
                        <li>AI-powered energy consumption optimization</li>
                        <li>Solar water heating systems</li>
                        <li>Smart plug energy monitors</li>
                        <li>Peak hour usage optimization</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
    '''
    return get_base_html(preventions_html, 
                        user_id=session['user_id'], 
                        username=session['username'])

if __name__ == '__main__':
    # Delete old database to force recreation with new schema
    if os.path.exists('environment.db'):
        os.remove('environment.db')
        print("🗑️  Old database deleted to apply new schema")
    
    init_db()
    app.run(debug=True)