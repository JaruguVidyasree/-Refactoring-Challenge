import pytest
from app.main import app, url_map

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    res = client.get('/')
    assert res.status_code == 200

def test_shorten_and_redirect(client):
    res = client.post('/api/shorten', json={"url": "https://example.com"})
    assert res.status_code == 201
    short_code = res.get_json()['short_code']

    # redirect test
    res2 = client.get(f'/{short_code}', follow_redirects=False)
    assert res2.status_code == 302

def test_invalid_url(client):
    res = client.post('/api/shorten', json={"url": "example.com"})
    assert res.status_code == 400

def test_stats(client):
    res = client.post('/api/shorten', json={"url": "https://example.com"})
    short_code = res.get_json()['short_code']

    # call redirect to increase clicks
    client.get(f'/{short_code}')
    stats = client.get(f'/api/stats/{short_code}').get_json()

    assert stats['url'] == "https://example.com"
    assert stats['clicks'] == 1

def test_404_redirect(client):
    res = client.get('/noexist')
    assert res.status_code == 404
