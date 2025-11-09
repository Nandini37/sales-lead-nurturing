# Deployment Guide

## Render Deployment

### Prerequisites
1. Render account (free tier available)
2. GitHub repository (optional, can use Render's Git integration)
3. Environment variables configured

### Deployment Steps

1. **Connect Repository to Render**
   - Go to Render Dashboard
   - Click "New" → "Web Service"
   - Connect your Git repository or upload code

2. **Configure Web Service**
   - **Build Command**: (auto-detected from Dockerfile)
   - **Start Command**: (auto-detected from Dockerfile)
   - **Environment**: Docker
   - **Dockerfile Path**: `./backend/Dockerfile`
   - **Docker Context**: `./backend`

3. **Set Environment Variables**
   ```
   DJANGO_SETTINGS_MODULE=app.settings
   DB_ENGINE=postgresql
   SECRET_KEY=<generate-secure-key>
   ANTHROPIC_API_KEY=<your-anthropic-key>
   JWT_SECRET_KEY=<generate-secure-key>
   DEBUG=False
   ALLOWED_HOSTS=your-app.onrender.com
   CHROMA_DB_PATH=/app/chroma_db
   ```

4. **Create PostgreSQL Database**
   - In Render Dashboard, create a new PostgreSQL database
   - Render will automatically inject DB connection variables

5. **Deploy**
   - Click "Create Web Service"
   - Render will build and deploy automatically

### Post-Deployment

1. **Run Initial Setup**
   ```bash
   # SSH into Render instance or use Render Shell
   python manage.py migrate
   python manage.py createsuperuser
   ```

2. **Initialize ChromaDB and Vanna**
   ```python
   from core.vanna_setup import VannaSetup
   VannaSetup.setup_training_data()
   ```

3. **Upload Brochure Documents**
   - Use the `/api/documents/upload` endpoint
   - Or use Django admin interface

## Local Docker Deployment

### Using Docker Compose

```bash
# Start services
docker-compose up --build

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Initialize Vanna
docker-compose exec backend python manage.py shell
>>> from core.vanna_setup import VannaSetup
>>> VannaSetup.setup_training_data()
```

### Manual Docker Build

```bash
# Build image
cd backend
docker build -t lead-nurturing-agent .

# Run container
docker run -p 8000:8000 \
  -e DB_HOST=localhost \
  -e DB_NAME=lead_nurturing_db \
  -e DB_USER=postgres \
  -e DB_PASSWORD=postgres \
  -e ANTHROPIC_API_KEY=your-key \
  lead-nurturing-agent
```

## Environment Variables

Required environment variables (see `.env.example`):

- `SECRET_KEY` - Django secret key
- `DEBUG` - Set to False in production
- `ALLOWED_HOSTS` - Comma-separated list of allowed hosts
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` - PostgreSQL config
- `ANTHROPIC_API_KEY` - Anthropic API key for Claude
- `JWT_SECRET_KEY` - JWT signing key
- `CHROMA_DB_PATH` - Path for ChromaDB storage

## Health Checks

The application exposes:
- API Documentation: `https://your-app.onrender.com/api/docs`
- Admin Panel: `https://your-app.onrender.com/admin`

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check environment variables are set correctly
- Ensure database exists and user has permissions

### ChromaDB Issues
- Ensure `CHROMA_DB_PATH` is writable
- Check disk space on deployment server

### Static Files
- Static files are collected during build
- Ensure `STATIC_ROOT` is set correctly

## Monitoring

- Check Render logs for application errors
- Monitor database connection pool
- Track API response times in Render dashboard

