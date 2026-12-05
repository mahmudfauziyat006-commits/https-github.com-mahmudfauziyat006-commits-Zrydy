import io

import pytest

from app import app


@pytest.fixture
def client(tmp_path):
    app.config['TESTING'] = True
    app.config['RATELIMIT_ENABLED'] = False
    app.config['DATABASE'] = str(tmp_path / 'users.db')
    app.config['SECRET_KEY'] = 'test-secret-key'
    from app import init_db
    init_db()
    with app.test_client() as client:
        yield client


def test_signup_and_login_flow(client):
    signup = client.post(
        '/signup',
        data={
            'full_name': 'Jane Doe',
            'username': 'janedoe',
            'email': 'jane@example.com',
            'password': 'secret123456',
            'confirm_password': 'secret123456',
        },
        follow_redirects=True,
    )

    assert signup.status_code == 200
    assert b'dashboard' in signup.data.lower()

    client.post('/logout')

    login = client.post(
        '/login',
        data={
            'username': 'janedoe',
            'password': 'secret123456',
        },
        follow_redirects=True,
    )

    assert login.status_code == 200
    assert b'dashboard' in login.data.lower()


def test_logout_then_login_accepts_username_case(client):
    client.post(
        '/signup',
        data={
            'full_name': 'Case User',
            'username': 'caseuser',
            'email': 'case@example.com',
            'password': 'secret123456',
            'confirm_password': 'secret123456',
        },
        follow_redirects=True,
    )
    logout = client.post('/logout')
    assert logout.status_code == 302

    login = client.post(
        '/login',
        data={'username': 'CaseUser', 'password': 'secret123456'},
        follow_redirects=True,
    )
    assert login.status_code == 200
    assert b'dashboard' in login.data.lower()


def test_stale_session_redirects_to_login_instead_of_server_error(client):
    with client.session_transaction() as session:
        session['user_id'] = 999999
        session['username'] = 'deleted-user'

    response = client.get('/dashboard', follow_redirects=True)
    assert response.status_code == 200
    assert b'session expired' in response.data.lower()


def test_new_accounts_are_not_admin(client):
    signup = client.post(
        '/signup',
        data={
            'full_name': 'Regular User',
            'username': 'regularuser',
            'email': 'regular@example.com',
            'password': 'strong-password-123',
            'confirm_password': 'strong-password-123',
        },
        follow_redirects=True,
    )
    assert signup.status_code == 200
    denied = client.get('/admin', follow_redirects=True)
    assert denied.status_code == 200
    assert b'Access denied' in denied.data



def test_profile_page_shows_user_data(client):
    client.post('/signup', data={
        'full_name': 'Profile User',
        'username': 'profileuser',
        'email': 'profile@example.com',
        'password': 'strong-password-123',
        'confirm_password': 'strong-password-123',
    }, follow_redirects=True)

    response = client.get('/profile')
    assert response.status_code == 200
    assert b'Profile' in response.data
    assert b'profileuser' in response.data.lower()


def test_forgot_password_is_disabled_until_verified_reset_is_available(client):
    response = client.post(
        '/forgot-password',
        data={
            'username': 'admin',
            'new_password': 'attacker-controlled-password',
            'confirm_password': 'attacker-controlled-password',
        },
    )
    assert response.status_code == 410

def test_user_can_create_post_in_feed(client):
    client.post(
        '/signup',
        data={
            'full_name': 'Social User',
            'username': 'socialuser',
            'email': 'social@example.com',
            'password': 'socialpass123',
            'confirm_password': 'socialpass123',
        },
        follow_redirects=True,
    )

    image = (io.BytesIO(b'fake-image-bytes'), 'profile.jpg')
    response = client.post(
        '/create-post',
        data={
            'caption': 'A new social post',
            'media': image,
        },
        content_type='multipart/form-data',
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b'A new social post' in response.data
    assert b'/uploads/' in response.data
