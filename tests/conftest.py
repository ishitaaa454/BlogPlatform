"""Pytest configuration and fixtures."""
import pytest
from app import create_app, db
from app.models import User, Role, Post


@pytest.fixture
def app():
    """Create application for testing."""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        
        # Create default roles
        roles = ['admin', 'moderator', 'user']
        for role_name in roles:
            role = Role.query.filter_by(name=role_name).first()
            if not role:
                role = Role(name=role_name)
                db.session.add(role)
        db.session.commit()
        
        yield app
        
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def test_user(app):
    """Create a test user."""
    user_role = Role.query.filter_by(name='user').first()
    user = User(
        username='testuser',
        email='test@example.com',
        is_confirmed=True,
        is_active=True
    )
    user.set_password('Password123')
    user.role = user_role
    
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def logged_in_user(client, test_user):
    """Log in a test user and return the user."""
    client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'Password123',
        'remember_me': False
    })
    return test_user


@pytest.fixture
def admin_user(app):
    """Create an admin user."""
    admin_role = Role.query.filter_by(name='admin').first()
    admin = User(
        username='admin',
        email='admin@example.com',
        is_confirmed=True,
        is_active=True
    )
    admin.set_password('AdminPassword123')
    admin.role = admin_role
    
    db.session.add(admin)
    db.session.commit()
    return admin


@pytest.fixture
def test_post(app, test_user):
    """Create a test post."""
    post = Post(
        title='Test Post',
        slug='test-post',
        content='This is a test post content.',
        excerpt='Test excerpt',
        author_id=test_user.id,
        status='published'
    )
    db.session.add(post)
    db.session.commit()
    return post
