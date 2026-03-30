"""
RePlate - Unit Tests
Run: pytest tests/test_unit.py -v
"""
import pytest
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import app as flask_app
from routes import hash_password, make_token, decode_token


# ─── FIXTURES ────────────────────────────────────────────────────────────────

@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    flask_app.config['SECRET_KEY'] = 'test-secret-key'
    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def restaurant_token():
    """Generate a valid restaurant JWT token for testing."""
    return make_token(999, 'restaurant')


@pytest.fixture
def customer_token():
    """Generate a valid customer JWT token for testing."""
    return make_token(998, 'customer')


# ─── HELPER TESTS ─────────────────────────────────────────────────────────────

class TestHelpers:

    def test_hash_password_returns_string(self):
        result = hash_password('mypassword')
        assert isinstance(result, str)

    def test_hash_password_is_consistent(self):
        assert hash_password('hello') == hash_password('hello')

    def test_hash_password_different_inputs(self):
        assert hash_password('abc') != hash_password('xyz')

    def test_hash_password_not_plaintext(self):
        assert hash_password('secret') != 'secret'

    def test_make_token_returns_string(self):
        token = make_token(1, 'customer')
        assert isinstance(token, str)
        assert len(token) > 10

    def test_decode_token_valid(self):
        token = make_token(42, 'restaurant')
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded['user_id'] == 42
        assert decoded['role'] == 'restaurant'

    def test_decode_token_invalid(self):
        result = decode_token('totally.invalid.token')
        assert result is None

    def test_decode_token_empty(self):
        result = decode_token('')
        assert result is None


# ─── AUTH ENDPOINT TESTS ──────────────────────────────────────────────────────

class TestAuthEndpoints:

    def test_register_missing_fields(self, client):
        res = client.post('/register',
            data=json.dumps({}),
            content_type='application/json')
        assert res.status_code == 400
        data = json.loads(res.data)
        assert 'error' in data

    def test_register_invalid_role(self, client):
        res = client.post('/register',
            data=json.dumps({
                'name': 'Test', 'email': 'test@test.com',
                'password': 'pass123', 'role': 'admin'
            }),
            content_type='application/json')
        assert res.status_code == 400

    def test_register_short_password(self, client):
        res = client.post('/register',
            data=json.dumps({
                'name': 'Test', 'email': 'test@test.com',
                'password': '123', 'role': 'customer'
            }),
            content_type='application/json')
        assert res.status_code == 400
        data = json.loads(res.data)
        assert 'password' in data['error'].lower()

    def test_login_missing_fields(self, client):
        res = client.post('/login',
            data=json.dumps({}),
            content_type='application/json')
        assert res.status_code == 401

    def test_login_wrong_credentials(self, client):
        res = client.post('/login',
            data=json.dumps({
                'email': 'nobody@nowhere.com',
                'password': 'wrongpassword'
            }),
            content_type='application/json')
        assert res.status_code == 401
        data = json.loads(res.data)
        assert 'error' in data


# ─── FOOD ENDPOINT TESTS ──────────────────────────────────────────────────────

class TestFoodEndpoints:

    def test_get_foods_no_auth_required(self, client):
        """GET /foods should be public."""
        res = client.get('/foods')
        assert res.status_code == 200
        data = json.loads(res.data)
        assert isinstance(data, list)

    def test_add_food_no_auth(self, client):
        """POST /add-food requires authentication."""
        res = client.post('/add-food',
            data=json.dumps({'food_name': 'Test'}),
            content_type='application/json')
        assert res.status_code == 401

    def test_add_food_wrong_role(self, client, customer_token):
        """Only restaurants can add food."""
        res = client.post('/add-food',
            data=json.dumps({
                'food_name': 'Biryani', 'quantity': 5,
                'pickup_time': '20:00', 'location': 'Test'
            }),
            content_type='application/json',
            headers={'Authorization': f'Bearer {customer_token}'})
        assert res.status_code == 403

    def test_my_foods_no_auth(self, client):
        """GET /my-foods requires authentication."""
        res = client.get('/my-foods')
        assert res.status_code == 401

    def test_update_food_no_auth(self, client):
        """PUT /update-food requires authentication."""
        res = client.put('/update-food/1',
            data=json.dumps({'food_name': 'New Name'}),
            content_type='application/json')
        assert res.status_code == 401

    def test_delete_food_no_auth(self, client):
        """DELETE /delete-food requires authentication."""
        res = client.delete('/delete-food/1')
        assert res.status_code == 401


# ─── RESERVATION ENDPOINT TESTS ───────────────────────────────────────────────

class TestReservationEndpoints:

    def test_reserve_food_no_auth(self, client):
        res = client.post('/reserve-food',
            data=json.dumps({'food_id': 1}),
            content_type='application/json')
        assert res.status_code == 401

    def test_reserve_food_wrong_role(self, client, restaurant_token):
        """Only customers can reserve food."""
        res = client.post('/reserve-food',
            data=json.dumps({'food_id': 1}),
            content_type='application/json',
            headers={'Authorization': f'Bearer {restaurant_token}'})
        assert res.status_code == 403

    def test_reserve_food_missing_food_id(self, client, customer_token):
        res = client.post('/reserve-food',
            data=json.dumps({}),
            content_type='application/json',
            headers={'Authorization': f'Bearer {customer_token}'})
        assert res.status_code == 400

    def test_get_reservations_no_auth(self, client):
        res = client.get('/reservations')
        assert res.status_code == 401

    def test_my_reservations_wrong_role(self, client, customer_token):
        """Only restaurants can access my-reservations."""
        res = client.get('/my-reservations',
            headers={'Authorization': f'Bearer {customer_token}'})
        assert res.status_code == 403


# ─── ANALYTICS TESTS ──────────────────────────────────────────────────────────

class TestAnalytics:

    def test_analytics_public(self, client):
        """Analytics endpoint should be public."""
        res = client.get('/analytics')
        assert res.status_code == 200
        data = json.loads(res.data)
        assert 'total_meals_saved' in data
        assert 'total_restaurants' in data
        assert 'total_customers' in data
        assert 'food_waste_kg' in data


# ─── FRONTEND ROUTE TESTS ─────────────────────────────────────────────────────

class TestFrontendRoutes:

    def test_home_page(self, client):
        res = client.get('/')
        assert res.status_code == 200

    def test_register_page(self, client):
        res = client.get('/register.html')
        assert res.status_code == 200

    def test_login_page(self, client):
        res = client.get('/login.html')
        assert res.status_code == 200

    def test_food_list_page(self, client):
        res = client.get('/food_list.html')
        assert res.status_code == 200

    def test_analytics_page(self, client):
        res = client.get('/analytics.html')
        assert res.status_code == 200
