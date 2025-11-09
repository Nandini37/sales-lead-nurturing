# Production Deployment Guide

Complete guide for deploying the Lead Nurturing Agent application to production.

## Overview

The application consists of:
- **Backend**: Django REST API (Python)
- **Frontend**: React SPA (Node.js)
- **Database**: PostgreSQL
- **Vector Store**: ChromaDB (file-based)
- **Deployment Platform**: Render

## Prerequisites

1. **Render Account**: Sign up at [render.com](https://render.com)
2. **GitHub Repository**: Push code to GitHub
3. **Anthropic API Key**: Get from [console.anthropic.com](https://console.anthropic.com)

## Deployment Steps

### 1. Prepare Repository

Ensure your code is pushed to GitHub:

```bash
git add .
git commit -m "Ready for production deployment"
git push origin main
```

### 2. Deploy to Render

#### Option A: Using render.yaml (Recommended)

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New" → "Blueprint"
3. Connect your GitHub repository
4. Render will automatically detect `render.yaml` and create services

#### Option B: Manual Setup

**Create Database:**
1. Click "New" → "PostgreSQL"
2. Name: `lead-nurturing-db`
3. Database: `lead_nurturing_db`
4. User: `lead_nurturing_user`
5. Plan: Free (or paid for production)

**Create Backend Service:**
1. Click "New" → "Web Service"
2. Connect GitHub repository
3. Configure:
   - **Name**: `lead-nurturing-agent-api`
   - **Environment**: Docker
   - **Dockerfile Path**: `./backend/Dockerfile`
   - **Docker Context**: `./backend`
   - **Plan**: Free (or paid)

4. Add Environment Variables:
   ```
   DJANGO_SETTINGS_MODULE=app.settings
   DB_ENGINE=postgresql
   DB_HOST=<from database>
   DB_PORT=<from database>
   DB_NAME=<from database>
   DB_USER=<from database>
   DB_PASSWORD=<from database>
   SECRET_KEY=<generate random string>
   JWT_SECRET_KEY=<generate random string>
   ANTHROPIC_API_KEY=<your key>
   DEBUG=False
   ALLOWED_HOSTS=<your-api-url.onrender.com>
   FRONTEND_URL=<your-frontend-url.onrender.com>
   CHROMA_DB_PATH=/app/chroma_db
   ```

**Create Frontend Service:**
1. Click "New" → "Web Service"
2. Connect GitHub repository
3. Configure:
   - **Name**: `lead-nurturing-agent-frontend`
   - **Environment**: Docker
   - **Dockerfile Path**: `./frontend/Dockerfile`
   - **Docker Context**: `./frontend`
   - **Plan**: Free (or paid)

4. Add Environment Variables:
   ```
   VITE_API_BASE_URL=https://<your-api-url.onrender.com>/api
   ```

### 3. Configure Services

**Backend Service:**
- Build Command: (handled by Dockerfile)
- Start Command: (handled by Dockerfile)
- Health Check Path: `/api/` (optional)

**Frontend Service:**
- Build Command: (handled by Dockerfile)
- Start Command: (handled by Dockerfile)
- Health Check Path: `/` (optional)

### 4. Environment Variables

#### Backend Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DJANGO_SETTINGS_MODULE` | Django settings module | `app.settings` |
| `DB_ENGINE` | Database engine | `postgresql` |
| `DB_HOST` | Database host | (from Render DB) |
| `DB_PORT` | Database port | (from Render DB) |
| `DB_NAME` | Database name | (from Render DB) |
| `DB_USER` | Database user | (from Render DB) |
| `DB_PASSWORD` | Database password | (from Render DB) |
| `SECRET_KEY` | Django secret key | (generate) |
| `JWT_SECRET_KEY` | JWT signing key | (generate) |
| `ANTHROPIC_API_KEY` | Anthropic API key | (your key) |
| `DEBUG` | Debug mode | `False` |
| `ALLOWED_HOSTS` | Allowed hosts | `your-api.onrender.com` |
| `FRONTEND_URL` | Frontend URL | `https://your-frontend.onrender.com` |
| `CHROMA_DB_PATH` | ChromaDB path | `/app/chroma_db` |

#### Frontend Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API URL | `https://your-api.onrender.com/api` |

### 5. Generate Secret Keys

Generate secure random keys:

```bash
# Django SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(50))"

# JWT_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 6. Database Migrations

Migrations run automatically on container startup via the Dockerfile's `start.sh` script.

To run manually (if needed):
```bash
# SSH into Render service or use Render Shell
python manage.py migrate
```

### 7. Initialize Vanna Training Data

After first deployment, you may need to initialize Vanna training data:

```bash
# Via Render Shell or scheduled job
python manage.py shell
>>> from core.vanna_setup import VannaSetup
>>> VannaSetup.setup_training_data()
```

### 8. Static Files

Static files are collected automatically during container build.

### 9. Verify Deployment

**Backend Health Check:**
```bash
curl https://your-api.onrender.com/api/
```

**Frontend Health Check:**
```bash
curl https://your-frontend.onrender.com/
```

**Test Authentication:**
```bash
curl -X POST https://your-api.onrender.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"testpass123"}'
```

## Post-Deployment

### 1. Create Admin User

```bash
# Via Render Shell
python manage.py createsuperuser
```

### 2. Import CRM Data

Upload Excel file via admin panel or API:
```bash
curl -X POST https://your-api.onrender.com/api/documents/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@leads.xlsx"
```

### 3. Upload Brochure Documents

```bash
curl -X POST https://your-api.onrender.com/api/documents/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@brochure.pdf" \
  -F "project_name=Altura"
```

### 4. Monitor Logs

- View logs in Render Dashboard
- Set up alerts for errors
- Monitor API response times

## Troubleshooting

### Backend Issues

**Database Connection Errors:**
- Verify database credentials in environment variables
- Check database is running and accessible
- Verify network connectivity

**Migration Errors:**
- Check database permissions
- Verify migrations are up to date
- Review migration logs

**ChromaDB Errors:**
- Verify `CHROMA_DB_PATH` is writable
- Check disk space
- Review ChromaDB logs

### Frontend Issues

**API Connection Errors:**
- Verify `VITE_API_BASE_URL` is correct
- Check CORS settings in backend
- Verify backend is running

**Build Errors:**
- Check Node.js version (should be 18+)
- Review build logs
- Verify all dependencies are installed

### Common Issues

**CORS Errors:**
- Add frontend URL to `CORS_ALLOWED_ORIGINS` in backend settings
- Verify `FRONTEND_URL` environment variable is set

**JWT Token Errors:**
- Verify `JWT_SECRET_KEY` is set and consistent
- Check token expiration settings

**Static Files Not Loading:**
- Verify `collectstatic` ran during build
- Check `STATIC_ROOT` and `STATIC_URL` settings

## Scaling

### Horizontal Scaling

Render supports auto-scaling:
- Enable auto-scaling in service settings
- Set min/max instances
- Configure health checks

### Database Scaling

- Upgrade database plan for production
- Enable connection pooling
- Monitor query performance

### Performance Optimization

1. **Enable Caching:**
   - Add Redis for session storage
   - Cache frequently accessed data

2. **CDN for Static Files:**
   - Use Cloudflare or similar
   - Serve static files via CDN

3. **Database Optimization:**
   - Add indexes for frequently queried fields
   - Optimize slow queries

## Security Checklist

- [ ] `DEBUG=False` in production
- [ ] Strong `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] HTTPS enabled (automatic on Render)
- [ ] CORS properly configured
- [ ] Database credentials secured
- [ ] API keys stored in environment variables
- [ ] Regular security updates
- [ ] Rate limiting enabled (consider adding)
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (using ORM)

## Monitoring

### Render Metrics

- CPU usage
- Memory usage
- Request count
- Response times
- Error rates

### Application Monitoring

Consider adding:
- Sentry for error tracking
- Log aggregation (Logtail, Datadog)
- Performance monitoring (New Relic, AppDynamics)

## Backup Strategy

1. **Database Backups:**
   - Render provides automatic backups
   - Configure backup schedule
   - Test restore procedures

2. **ChromaDB Backups:**
   - Backup `/app/chroma_db` directory
   - Store in S3 or similar
   - Schedule regular backups

3. **Code Backups:**
   - Git repository is the source of truth
   - Tag releases
   - Maintain changelog

## Rollback Procedure

1. **Code Rollback:**
   - Revert to previous Git commit
   - Redeploy service

2. **Database Rollback:**
   - Restore from backup
   - Run migrations if needed

3. **Configuration Rollback:**
   - Revert environment variables
   - Redeploy service

## Support

- Render Documentation: https://render.com/docs
- Django Documentation: https://docs.djangoproject.com
- React Documentation: https://react.dev

## Cost Estimation (Free Tier)

- **Backend Service**: Free (with limitations)
- **Frontend Service**: Free (with limitations)
- **PostgreSQL Database**: Free (with limitations)
- **Total**: $0/month (for development/testing)

**Production Recommendations:**
- Upgrade to paid plans for better performance
- Estimated cost: $25-50/month for small-scale production

