# ShortLink — Production-Ready Django URL Shortener

A Bitly-style URL shortener with authentication, analytics, and deployment support for Render and Railway.

## Features

- Dynamic absolute short URLs (`request.build_absolute_uri` + `reverse`)
- Environment-based configuration (`.env`)
- SQLite (dev) / PostgreSQL (production via `DATABASE_URL`)
- WhiteNoise static files + Gunicorn
- Production security headers (HTTPS, secure cookies)
- Atomic click analytics
- Custom 404 / 500 pages

## Quick Start (Development)

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

cp .env.example .env           # optional; defaults work locally

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Environment Variables

See `.env.example` for all options:

```env
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=127.0.0.1,localhost
# DATABASE_URL=postgres://...   # production only
```

## Testing

```bash
python manage.py test shortener
python manage.py check
python manage.py check --deploy   # production security checks
```

## Deployment

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for full Render and Railway instructions.

## Project Structure

```
├── config/              # Settings, root URLs, WSGI
├── shortener/           # App (models, views, forms, templates)
├── templates/           # 404.html, 500.html
├── manage.py
├── requirements.txt
├── Procfile             # Gunicorn (Render/Railway)
├── runtime.txt          # Python version
├── .env.example
└── DEPLOYMENT.md
```
