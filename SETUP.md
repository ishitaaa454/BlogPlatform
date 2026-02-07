# Setup Guide

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   - Copy `.env.example` to `.env` (if it exists) or create `.env` manually
   - Set at minimum: `SECRET_KEY` (generate a random string)

3. **Initialize database:**
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   flask init-db
   ```

4. **Create admin user:**
   ```bash
   flask create-admin
   ```

5. **Run the application:**
   ```bash
   python run.py
   ```
   Or:
   ```bash
   flask run
   ```

## Database Migrations

The application uses Flask-Migrate for database version control.

- **Create a migration:** `flask db migrate -m "Description"`
- **Apply migrations:** `flask db upgrade`
- **Rollback:** `flask db downgrade`

## Testing

Run tests with:
```bash
pytest
```

## Production Deployment

1. Set `FLASK_ENV=production` in your environment
2. Use a production WSGI server like Gunicorn:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 "run:app"
   ```
3. Use a reverse proxy like Nginx
4. Set up proper database (PostgreSQL recommended for production)
5. Configure email settings for password reset and confirmation

## Features Implemented

✅ User authentication (register, login, logout)
✅ Password reset (structure ready, email sending needs configuration)
✅ Post CRUD operations
✅ Markdown rendering with sanitization
✅ Slug generation
✅ Comments with nested replies
✅ Admin dashboard
✅ Role-based permissions (admin, moderator, user)
✅ Tag system
✅ RSS feed (`/rss`)
✅ Sitemap (`/sitemap.xml`)
✅ SEO meta tags
✅ Error pages (403, 404, 500)
✅ Test suite
✅ Responsive design

## Notes

- Email confirmation and password reset emails need to be implemented (structure is in place)
- Default roles are created automatically on database initialization
- All passwords are hashed using Werkzeug's password hashing
- Markdown content is sanitized using Bleach for security
