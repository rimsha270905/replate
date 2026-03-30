from flask import Flask, send_from_directory
from flask_cors import CORS
from database import init_db
from routes import register_routes
import os

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), '..', 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'replate-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max

CORS(app, resources={r"/*": {"origins": "*"}})

register_routes(app)

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/index.html')
def index_html():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/register.html')
def register_html():
    return send_from_directory(FRONTEND_DIR, 'register.html')

@app.route('/login.html')
def login_html():
    return send_from_directory(FRONTEND_DIR, 'login.html')

@app.route('/food_list.html')
def food_list_html():
    return send_from_directory(FRONTEND_DIR, 'food_list.html')

@app.route('/restaurant_dashboard.html')
def restaurant_dashboard_html():
    return send_from_directory(FRONTEND_DIR, 'restaurant_dashboard.html')

@app.route('/reservation.html')
def reservation_html():
    return send_from_directory(FRONTEND_DIR, 'reservation.html')

@app.route('/analytics.html')
def analytics_html():
    return send_from_directory(FRONTEND_DIR, 'analytics.html')

@app.route('/style.css')
def style_css():
    return send_from_directory(FRONTEND_DIR, 'style.css')

@app.route('/script.js')
def script_js():
    return send_from_directory(FRONTEND_DIR, 'script.js')

if __name__ == '__main__':
    init_db()
    print("🌿 RePlate server running at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
