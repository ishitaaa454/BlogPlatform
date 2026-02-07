# Blog Platform

A full-featured blog platform built with Flask, featuring user authentication, post management, comments, and admin functionality.

## Features

- **User Authentication**: Registration, login, logout, password reset
- **Post Management**: Create, edit, delete posts with Markdown support
- **Comments System**: Nested comments with replies
- **Admin Dashboard**: User and post management
- **Role-Based Access**: Admin, moderator, and user roles
- **Tag System**: Categorize posts with tags
- **SEO Friendly**: Clean URLs with slugs

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd "Blog Platform"
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Initialize the database:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask init-db
```

6. Create an admin user:
```bash
flask create-admin
```

7. Run the application:
```bash
python run.py
```

Or use Flask's development server:
```bash
flask run
```

## Configuration

The application uses environment variables for configuration. Key settings:

- `SECRET_KEY`: Flask secret key for sessions
- `DATABASE_URL`: Database connection string
- `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`: Email configuration
- `ADMIN_EMAIL`: Admin email address

## Project Structure

```
Blog Platform/
├── app/
│   ├── __init__.py          # Application factory
│   ├── models.py            # Database models
│   ├── forms.py             # WTForms
│   ├── utils.py             # Utility functions
│   ├── auth/                # Authentication blueprint
│   ├── main/                # Main routes blueprint
│   ├── posts/               # Posts blueprint
│   ├── comments/            # Comments blueprint
│   ├── admin/               # Admin blueprint
│   ├── errors/              # Error handlers
│   ├── templates/           # Jinja2 templates
│   └── static/              # Static files (CSS, JS)
├── tests/                   # Test suite
├── config.py                # Configuration
├── run.py                   # Application entry point
└── requirements.txt         # Python dependencies
```

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app tests/
```

## Deployment

### Using Gunicorn

1. Install gunicorn:
```bash
pip install gunicorn
```

2. Run with gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 "run:app"
```

### Using Docker (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "run:app"]
```

## Development

### Database Migrations

Create a new migration:
```bash
flask db migrate -m "Description of changes"
```

Apply migrations:
```bash
flask db upgrade
```

### Code Standards

- Follow PEP 8 style guide
- Use type hints for all functions
- Add docstrings for classes and public methods
- Use Flask Blueprints for routing
- Follow PRG (Post-Redirect-Get) pattern

## License

MIT License
