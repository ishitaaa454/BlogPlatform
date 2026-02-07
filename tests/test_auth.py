"""Tests for authentication routes."""
import pytest
from app import db
from app.models import User


def test_register_new_user(client):
    """Test user registration."""
    response = client.post('/auth/register', data={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'Password123',
        'confirm_password': 'Password123'
    })
    assert response.status_code == 302  # Redirect after successful registration
    
    # Verify user was created
    user = User.query.filter_by(email='newuser@example.com').first()
    assert user is not None
    assert user.username == 'newuser'
    assert user.check_password('Password123')


def test_register_duplicate_email(client, test_user):
    """Test registration with duplicate email."""
    response = client.post('/auth/register', data={
        'username': 'differentuser',
        'email': 'test@example.com',  # Already exists
        'password': 'Password123',
        'confirm_password': 'Password123'
    })
    assert response.status_code == 200  # Form validation error
    assert b'Email already registered' in response.data


def test_login_success(client, test_user):
    """Test successful login."""
    response = client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'Password123',
        'remember_me': False
    })
    assert response.status_code == 302  # Redirect after login


def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    response = client.post('/auth/login', data={
        'email': 'nonexistent@example.com',
        'password': 'WrongPassword',
        'remember_me': False
    })
    assert response.status_code == 200
    assert b'Invalid email or password' in response.data


def test_logout(client, logged_in_user):
    """Test user logout."""
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'logged out' in response.data.lower()


def test_login_required_redirect(client):
    """Test that protected routes redirect to login."""
    response = client.get('/posts/new', follow_redirects=True)
    assert b'login' in response.data.lower()
