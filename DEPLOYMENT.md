# Deployment Guide — ShortLink URL Shortener

Deploy to **Render** or **Railway** with PostgreSQL, WhiteNoise, and Gunicorn.

---

## Pre-deployment checklist

- [ ] Code pushed to GitHub/GitLab
- [ ] `SECRET_KEY` generated (50+ random characters)
- [ ] `DEBUG=False` in production
- [ ] `ALLOWED_HOSTS` set to your domain
- [ ] PostgreSQL database provisioned
- [ ] `DATABASE_URL` configured
- [ ] `CSRF_TRUSTED_ORIGINS` set to your HTTPS URL(s)
- [ ] `python manage.py collectstatic` runs in build
- [ ] `python manage.py migrate` runs on deploy
- [ ] Superuser created for admin access

---

## Environment variables (production)

| Variable | Example | Required |
|----------|---------|----------|
| `DEBUG` | `False` | Yes |
| `SECRET_KEY` | long random string | Yes |
| `ALLOWED_HOSTS` | `myapp.onrender.com` | Yes |
| `DATABASE_URL` | `postgres://...` | Yes (production) |
| `CSRF_TRUSTED_ORIGINS` | `https://myapp.onrender.com` | Recommended |

Copy from `.env.example` and adjust values.

---

## Deploy on Render

### 1. Push code to GitHub

```bash
git init
git add .
git commit -m "Production-ready URL shortener"
git remote add origin https://github.com/YOUR_USER/url-shortener.git
git push -u origin main
```

### 2. Create PostgreSQL database

1. [Render Dashboard](https://dashboard.render.com) → **New** → **PostgreSQL**
2. Note the **Internal Database URL** (or External for testing)

### 3. Create Web Service

1. **New** → **Web Service** → Connect your repository
2. Settings:

| Setting | Value |
|---------|-------|
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` |
| **Start Command** | `gunicorn config.wsgi --log-file -` |

3. **Environment variables**:

```
DEBUG=False
SECRET_KEY=<generate-a-secure-key>
ALLOWED_HOSTS=myapp.onrender.com
DATABASE_URL=<paste-from-render-postgres>
CSRF_TRUSTED_ORIGINS=https://myapp.onrender.com
```

Replace `myapp.onrender.com` with your actual Render hostname.

### 4. Deploy

Render builds and deploys automatically. Visit `https://myapp.onrender.com`.

### 5. Create admin user

Open **Shell** in Render dashboard (or use one-off job):

```bash
python manage.py createsuperuser
```

---

## Deploy on Railway

### 1. Push code to GitHub

Same as Render step 1.

### 2. Create project

1. [Railway](https://railway.app) → **New Project** → **Deploy from GitHub repo**
2. Select your repository

### 3. Add PostgreSQL

1. Project → **New** → **Database** → **PostgreSQL**
2. Railway injects `DATABASE_URL` automatically into your service

### 4. Configure service

**Settings → Deploy**:

| Setting | Value |
|---------|-------|
| **Start Command** | `gunicorn config.wsgi --log-file -` |

**Settings → Build** (or `railway.toml` / Nixpacks):

```bash
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
```

### 5. Environment variables

In **Variables** tab:

```
DEBUG=False
SECRET_KEY=<generate-a-secure-key>
ALLOWED_HOSTS=your-app.up.railway.app
CSRF_TRUSTED_ORIGINS=https://your-app.up.railway.app
```

`DATABASE_URL` is set automatically when you link PostgreSQL.

### 6. Generate domain

**Settings → Networking → Generate Domain** → copy hostname into `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

### 7. Create superuser

```bash
railway run python manage.py createsuperuser
```

---

## Local production simulation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env: DEBUG=False, set ALLOWED_HOSTS=127.0.0.1,localhost

python manage.py collectstatic --noinput
python manage.py migrate
gunicorn config.wsgi --bind 0.0.0.0:8000
```

---

## How absolute URLs work in production

Short links are built with:

```python
request.build_absolute_uri(reverse('shortener:redirect', kwargs={'short_code': code}))
```

Behind Render/Railway, `SECURE_PROXY_SSL_HEADER` and `USE_X_FORWARDED_HOST` ensure:

- Development: `http://127.0.0.1:8000/abc12345/`
- Production: `https://myapp.onrender.com/abc12345/`

Share links from the **deployed domain** so other devices can open them.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `DisallowedHost` | Add domain to `ALLOWED_HOSTS` |
| CSRF verification failed | Set `CSRF_TRUSTED_ORIGINS=https://your-domain` |
| Static files 404 | Run `collectstatic` in build step |
| Short links show `http` not `https` | Ensure `DEBUG=False` and proxy headers are set |
| Database errors | Verify `DATABASE_URL` and run `migrate` |
