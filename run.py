"""Application entry point."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

from app import create_app, db
from app.models import User, Role

app = create_app(os.environ.get('FLASK_ENV', 'development'))


@app.shell_context_processor
def make_shell_context():
    """Make database models available in Flask shell."""
    return {'db': db, 'User': User, 'Role': Role}


@app.cli.command()
def init_db():
    """Initialize database with default roles."""
    db.create_all()
    
    # Create default roles
    roles = ['admin', 'moderator', 'user']
    for role_name in roles:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
    
    db.session.commit()
    print('Database initialized with default roles.')


@app.cli.command()
def create_admin():
    """Create an admin user."""
    import getpass
    username = input('Username: ')
    email = input('Email: ')
    password = getpass.getpass('Password: ')
    
    # Get or create admin role
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin', description='Administrator')
        db.session.add(admin_role)
        db.session.commit()
    
    # Create admin user
    admin = User(
        username=username,
        email=email,
        is_confirmed=True,
        is_active=True
    )
    admin.set_password(password)
    admin.role = admin_role
    
    db.session.add(admin)
    db.session.commit()
    print(f'Admin user {username} created successfully!')


if __name__ == '__main__':
    app.run(debug=True)
