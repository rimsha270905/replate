import sys
import os
from unittest.mock import patch, MagicMock, call

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

import pytest
from app import app as flask_app

@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    flask_app.config['WTF_CSRF_ENABLED'] = False
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(autouse=True)
def mock_db():
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    # Track which query was last executed and return appropriate data
    last_query = {}
    def smart_fetchone():
        q = last_query.get('q', '')
        if 'id, name, email, phone, role' in q:
            return None  # login fails = 401
        if 'COUNT(*)' in q:
            return (0,)  # analytics counts
        return (1, 'Test', 'test@test.com', '123', 'customer')

    def track_execute(query, *args):
        last_query['q'] = query

    mock_cursor.execute.side_effect = track_execute
    mock_cursor.fetchone.side_effect = smart_fetchone
    mock_cursor.fetchall.return_value = []

    with patch('routes.get_connection', return_value=mock_conn):
        yield mock_conn
