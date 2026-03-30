from flask import request, jsonify, current_app
import hashlib
import jwt
import datetime
import os
import uuid
from database import get_connection
from werkzeug.utils import secure_filename

SECRET = 'replate-secret-key-change-in-production'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def make_token(user_id, role):
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, SECRET, algorithm='HS256')

def decode_token(token):
    try:
        return jwt.decode(token, SECRET, algorithms=['HS256'])
    except Exception:
        return None

def get_current_user():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '').strip()
    return decode_token(token)

def require_login(role=None):
    user = get_current_user()
    if not user:
        return None, (jsonify({'error': 'Authentication required'}), 401)
    if role and user.get('role') != role:
        return None, (jsonify({'error': f'Only {role}s can do this'}), 403)
    return user, None

def row_to_food(row, restaurant_name=None):
    return {
        'id': row[0],
        'restaurant_id': row[1],
        'restaurant_name': restaurant_name or row[1],
        'food_name': row[2],
        'original_price': float(row[3]) if row[3] else None,
        'discount_price': float(row[4]) if row[4] is not None else 0,
        'quantity': row[5],
        'pickup_time': row[6],
        'location': row[7],
        'description': row[8],
        'created_at': str(row[9]),
        'image_url': row[10] if len(row) > 10 else None
    }

def register_routes(app):

    # ── AUTH ──────────────────────────────────────────────────────────────────

    @app.route('/register', methods=['POST'])
    def register():
        data = request.get_json()
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        phone = (data.get('phone') or '').strip()
        password = data.get('password', '')
        role = data.get('role', 'customer')

        if not name or not email or not password:
            return jsonify({'error': 'Name, email and password are required'}), 400
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        if role not in ('customer', 'restaurant'):
            return jsonify({'error': 'Role must be customer or restaurant'}), 400

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute('SELECT id FROM users WHERE email=%s', (email,))
            if cur.fetchone():
                return jsonify({'error': 'Email already registered'}), 409
            cur.execute(
                'INSERT INTO users (name, email, phone, password_hash, role) VALUES (%s,%s,%s,%s,%s)',
                (name, email, phone, hash_password(password), role)
            )
            return jsonify({'message': 'Account created successfully'}), 201
        finally:
            cur.close()
            conn.close()

    @app.route('/login', methods=['POST'])
    def login():
        data = request.get_json()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password', '')

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute('SELECT id, name, email, phone, role FROM users WHERE email=%s AND password_hash=%s',
                        (email, hash_password(password)))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': 'Invalid email or password'}), 401
            user = {'id': row[0], 'name': row[1], 'email': row[2], 'phone': row[3], 'role': row[4]}
            token = make_token(user['id'], user['role'])
            return jsonify({'token': token, 'user': user})
        finally:
            cur.close()
            conn.close()

    # ── FOOD LISTINGS ─────────────────────────────────────────────────────────

    @app.route('/foods', methods=['GET'])
    def get_foods():
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT f.id, f.restaurant_id, f.food_name, f.original_price,
                       f.discount_price, f.quantity, f.pickup_time, f.location,
                       f.description, f.created_at, f.image_url, u.name AS restaurant_name
                FROM food_listings f
                JOIN users u ON f.restaurant_id = u.id
                WHERE f.quantity > 0
                ORDER BY f.created_at DESC
            """)
            rows = cur.fetchall()
            foods = []
            for row in rows:
                f = row_to_food(row)
                f['restaurant_name'] = row[11]
                foods.append(f)
            return jsonify(foods)
        finally:
            cur.close()
            conn.close()

    @app.route('/add-food', methods=['POST'])
    def add_food():
        user, err = require_login('restaurant')
        if err: return err

        # Handle multipart form (with image) or JSON (without image)
        if request.content_type and 'multipart/form-data' in request.content_type:
            food_name = (request.form.get('food_name') or '').strip()
            original_price = request.form.get('original_price') or None
            discount_price = request.form.get('discount_price') or 0
            quantity = request.form.get('quantity')
            pickup_time = request.form.get('pickup_time', '').strip()
            location = (request.form.get('location') or '').strip()
            description = (request.form.get('description') or '').strip()
            image_url = None

            # Handle image upload
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename and allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    filename = f"{uuid.uuid4().hex}.{ext}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    image_url = f"/uploads/{filename}"
        else:
            data = request.get_json()
            food_name = (data.get('food_name') or '').strip()
            original_price = data.get('original_price') or None
            discount_price = data.get('discount_price') or 0
            quantity = data.get('quantity')
            pickup_time = data.get('pickup_time', '').strip()
            location = (data.get('location') or '').strip()
            description = (data.get('description') or '').strip()
            image_url = None

        if not food_name or not quantity or not pickup_time or not location:
            return jsonify({'error': 'food_name, quantity, pickup_time and location are required'}), 400

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO food_listings
                (restaurant_id, food_name, original_price, discount_price, quantity, pickup_time, location, description, image_url)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (user['user_id'], food_name, original_price, discount_price, quantity, pickup_time, location, description, image_url))
            return jsonify({'message': 'Food listing created', 'id': cur.lastrowid}), 201
        finally:
            cur.close()
            conn.close()

    @app.route('/my-foods', methods=['GET'])
    def my_foods():
        user, err = require_login('restaurant')
        if err: return err

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT id, restaurant_id, food_name, original_price, discount_price,
                       quantity, pickup_time, location, description, created_at, image_url
                FROM food_listings
                WHERE restaurant_id = %s
                ORDER BY created_at DESC
            """, (user['user_id'],))
            foods = [row_to_food(row) for row in cur.fetchall()]
            return jsonify(foods)
        finally:
            cur.close()
            conn.close()

    @app.route('/update-food/<int:food_id>', methods=['PUT'])
    def update_food(food_id):
        user, err = require_login('restaurant')
        if err: return err

        # Support both JSON and multipart (with image)
        if request.content_type and 'multipart/form-data' in request.content_type:
            food_name = (request.form.get('food_name') or '').strip()
            original_price = request.form.get('original_price') or None
            discount_price = request.form.get('discount_price') or 0
            quantity = request.form.get('quantity')
            pickup_time = request.form.get('pickup_time', '').strip()
            location = (request.form.get('location') or '').strip()
            new_image_url = None

            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename and allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    filename = f"{uuid.uuid4().hex}.{ext}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    new_image_url = f"/uploads/{filename}"
        else:
            data = request.get_json()
            food_name = (data.get('food_name') or '').strip()
            original_price = data.get('original_price') or None
            discount_price = data.get('discount_price') or 0
            quantity = data.get('quantity')
            pickup_time = data.get('pickup_time', '').strip()
            location = (data.get('location') or '').strip()
            new_image_url = None

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute('SELECT restaurant_id, image_url FROM food_listings WHERE id=%s', (food_id,))
            row = cur.fetchone()
            if not row or row[0] != user['user_id']:
                return jsonify({'error': 'Not found or permission denied'}), 404

            existing_image = row[1]
            final_image = new_image_url if new_image_url else existing_image

            cur.execute("""
                UPDATE food_listings
                SET food_name=%s, original_price=%s, discount_price=%s,
                    quantity=%s, pickup_time=%s, location=%s, image_url=%s
                WHERE id=%s
            """, (food_name, original_price, discount_price, quantity,
                  pickup_time, location, final_image, food_id))
            return jsonify({'message': 'Updated'})
        finally:
            cur.close()
            conn.close()

    @app.route('/delete-food/<int:food_id>', methods=['DELETE'])
    def delete_food(food_id):
        user, err = require_login('restaurant')
        if err: return err

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute('SELECT restaurant_id FROM food_listings WHERE id=%s', (food_id,))
            row = cur.fetchone()
            if not row or row[0] != user['user_id']:
                return jsonify({'error': 'Not found or permission denied'}), 404
            cur.execute('DELETE FROM food_listings WHERE id=%s', (food_id,))
            return jsonify({'message': 'Deleted'})
        finally:
            cur.close()
            conn.close()

    # ── RESERVATIONS ──────────────────────────────────────────────────────────

    @app.route('/reserve-food', methods=['POST'])
    def reserve_food():
        user, err = require_login('customer')
        if err: return err

        data = request.get_json()
        food_id = data.get('food_id')
        if not food_id:
            return jsonify({'error': 'food_id is required'}), 400

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute('SELECT quantity FROM food_listings WHERE id=%s', (food_id,))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': 'Food listing not found'}), 404
            if row[0] <= 0:
                return jsonify({'error': 'This item is sold out'}), 400
            cur.execute('SELECT id FROM reservations WHERE user_id=%s AND food_id=%s', (user['user_id'], food_id))
            if cur.fetchone():
                return jsonify({'error': 'You have already reserved this item'}), 409
            cur.execute('UPDATE food_listings SET quantity = quantity - 1 WHERE id=%s', (food_id,))
            cur.execute('INSERT INTO reservations (user_id, food_id) VALUES (%s,%s)', (user['user_id'], food_id))
            return jsonify({'message': 'Reservation successful', 'reservation_id': cur.lastrowid}), 201
        finally:
            cur.close()
            conn.close()

    @app.route('/reservations', methods=['GET'])
    def get_reservations():
        user, err = require_login('customer')
        if err: return err

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT r.id, r.reservation_time,
                       f.food_name, f.discount_price, f.original_price,
                       f.pickup_time, f.location, f.image_url,
                       u.name AS restaurant_name
                FROM reservations r
                JOIN food_listings f ON r.food_id = f.id
                JOIN users u ON f.restaurant_id = u.id
                WHERE r.user_id = %s
                ORDER BY r.reservation_time DESC
            """, (user['user_id'],))
            rows = cur.fetchall()
            result = [{
                'id': row[0],
                'reservation_time': str(row[1]),
                'food_name': row[2],
                'discount_price': float(row[3]) if row[3] is not None else 0,
                'original_price': float(row[4]) if row[4] else None,
                'pickup_time': row[5],
                'location': row[6],
                'image_url': row[7],
                'restaurant_name': row[8]
            } for row in rows]
            return jsonify(result)
        finally:
            cur.close()
            conn.close()

    @app.route('/my-reservations', methods=['GET'])
    def my_reservations():
        user, err = require_login('restaurant')
        if err: return err

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT r.id, r.reservation_time,
                       f.food_name,
                       u.name AS customer_name,
                       u.phone AS customer_phone
                FROM reservations r
                JOIN food_listings f ON r.food_id = f.id
                JOIN users u ON r.user_id = u.id
                WHERE f.restaurant_id = %s
                ORDER BY r.reservation_time DESC
            """, (user['user_id'],))
            rows = cur.fetchall()
            result = [{
                'id': row[0],
                'reservation_time': str(row[1]),
                'food_name': row[2],
                'customer_name': row[3],
                'customer_phone': row[4]
            } for row in rows]
            return jsonify(result)
        finally:
            cur.close()
            conn.close()

    # ── ANALYTICS ─────────────────────────────────────────────────────────────

    @app.route('/analytics', methods=['GET'])
    def analytics():
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT COUNT(*) FROM reservations")
            total_meals = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM users WHERE role='restaurant'")
            total_restaurants = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM users WHERE role='customer'")
            total_customers = cur.fetchone()[0]
            cur.execute("""
                SELECT MONTH(reservation_time), COUNT(*)
                FROM reservations
                WHERE YEAR(reservation_time) = YEAR(NOW())
                GROUP BY MONTH(reservation_time)
            """)
            monthly_raw = {row[0]: row[1] for row in cur.fetchall()}
            monthly_meals = [monthly_raw.get(m, 0) for m in range(1, 13)]
            cur.execute("""
                SELECT u.name, COUNT(r.id) AS cnt
                FROM reservations r
                JOIN food_listings f ON r.food_id = f.id
                JOIN users u ON f.restaurant_id = u.id
                GROUP BY u.id, u.name
                ORDER BY cnt DESC
                LIMIT 5
            """)
            top_restaurants = [{'name': row[0], 'count': row[1]} for row in cur.fetchall()]
            cur.execute("""
                SELECT r.reservation_time, f.food_name, f.discount_price,
                       res_user.name, rest_user.name
                FROM reservations r
                JOIN food_listings f ON r.food_id = f.id
                JOIN users res_user ON r.user_id = res_user.id
                JOIN users rest_user ON f.restaurant_id = rest_user.id
                ORDER BY r.reservation_time DESC
                LIMIT 10
            """)
            recent = [{
                'reservation_time': str(row[0]),
                'food_name': row[1],
                'discount_price': float(row[2]) if row[2] is not None else 0,
                'customer_name': row[3],
                'restaurant_name': row[4]
            } for row in cur.fetchall()]
            return jsonify({
                'total_meals_saved': total_meals,
                'food_waste_kg': round(total_meals * 0.45, 1),
                'total_restaurants': total_restaurants,
                'total_customers': total_customers,
                'monthly_meals': monthly_meals,
                'top_restaurants': top_restaurants,
                'recent_reservations': recent
            })
        finally:
            cur.close()
            conn.close()
