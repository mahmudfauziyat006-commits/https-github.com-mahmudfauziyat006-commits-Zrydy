from app import app

app.config['TESTING'] = True
app.config['RATELIMIT_ENABLED'] = False


def test_legacy_submit_data_endpoint_is_disabled():
    client = app.test_client()
    response = client.post('/submit-data', data={
        'name': 'Jane Doe',
        'username': 'janedoe',
        'email': 'jane@example.com',
        'user_input': 'Welcome',
    })
    assert response.status_code == 410


def test_state_changing_requests_require_same_origin(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', False)
    client = app.test_client()
    rejected = client.post('/submit-data', data={})
    assert rejected.status_code == 403
    accepted = client.post('/submit-data', data={}, headers={'Origin': 'http://localhost'})
    assert accepted.status_code == 410
