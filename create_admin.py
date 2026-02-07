"""Script to create an admin user directly."""
import sys
import getpass
from app import create_app, db
from app.models import User, Role

app = create_app('development')

with app.app_context():
    # Get or create admin role
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin', description='Administrator')
        db.session.add(admin_role)
        db.session.commit()
        print('Admin role created.')
    
    # Get user input from command line or prompt
    if len(sys.argv) >= 3:
        username = sys.argv[1]
        email = sys.argv[2]
        if len(sys.argv) >= 4:
            password = sys.argv[3]
        else:
            password = getpass.getpass('Password: ')
    else:
        username = input('Username: ')
        email = input('Email: ')
        password = getpass.getpass('Password: ')
    
    # Check if user already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        print(f'User with email {email} already exists. Updating to admin...')
        existing_user.role = admin_role
        existing_user.is_confirmed = True
        existing_user.is_active = True
        if password:
            existing_user.set_password(password)
        db.session.commit()
        print(f'User {username} updated to admin successfully!')
    else:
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
