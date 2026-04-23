import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test the health check endpoint."""
    rv = client.get('/health')
    assert rv.status_code == 200
    assert b'healthy' in rv.data

def test_index_page(client):
    """Test if index page loads correctly."""
    rv = client.get('/')
    assert rv.status_code == 200
