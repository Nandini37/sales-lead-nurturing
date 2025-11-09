# Render Deployment - Manual Steps (Single Dockerfile Path)

Since Render only allows one Dockerfile path at a time, deploy services separately.

## Step 1: Deploy Backend Service

### Create PostgreSQL Database
1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New"** → **"PostgreSQL"**
3. Configure:
   - **Name**: `lead-nurturing-db`
   - **Database**: `lead_nurturing_db`
   - **User**: `lead_nurturing_user`
   - **Plan**: Free (or paid)
4. Click **"Create Database"**
5. **Save the connection details** (you'll need them)

### Create Backend Web Service
1. Click **"New"** → **"Web Service"**
2. Connect your GitHub repository
3. Configure:
   - **Name**: `lead-nurturing-agent-api`
   - **Environment**: **Docker**
   - **Dockerfile Path**: `./backend/Dockerfile` ⬅️ **This is the single path**
   - **Docker Context**: `./backend`
   - **Plan**: Free (or paid)

4. **Add Environment Variables**:
   ```
   DJANGO_SETTINGS_MODULE=app.settings
   DB_ENGINE=postgresql
   DB_HOST=<from database - copy from PostgreSQL service>
   DB_PORT=<from database>
   DB_NAME=<from database>
   DB_USER=<from database>
   DB_PASSWORD=<from database>
   SECRET_KEY=<generate random string - see below>
   JWT_SECRET_KEY=<generate random string - see below>
   ANTHROPIC_API_KEY=<your Anthropic API key>
   DEBUG=False
   ALLOWED_HOSTS=lead-nurturing-agent-api.onrender.com
   CHROMA_DB_PATH=/app/chroma_db
   ```

5. **Generate Secret Keys** (run these commands):
   ```bash
   # SECRET_KEY
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   
   # JWT_SECRET_KEY
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

6. Click **"Create Web Service"**
7. Wait for deployment to complete
8. **Note the service URL** (e.g., `https://lead-nurturing-agent-api.onrender.com`)

---

## Step 2: Deploy Frontend Service

### Create Frontend Web Service
1. In Render Dashboard, click **"New"** → **"Web Service"**
2. Connect the **same** GitHub repository
3. Configure:
   - **Name**: `lead-nurturing-agent-frontend`
   - **Environment**: **Docker**
   - **Dockerfile Path**: `./frontend/Dockerfile` ⬅️ **This is the second path**
   - **Docker Context**: `./frontend`
   - **Plan**: Free (or paid)

4. **Add Environment Variables**:
   ```
   VITE_API_BASE_URL=https://lead-nurturing-agent-api.onrender.com/api
   ```
   (Replace with your actual backend URL from Step 1)

5. Click **"Create Web Service"**
6. Wait for deployment to complete
7. **Note the frontend URL** (e.g., `https://lead-nurturing-agent-frontend.onrender.com`)

---

## Step 3: Update Backend CORS

After frontend is deployed, update backend environment variable:

1. Go to **Backend Service** → **Environment**
2. Add/Update:
   ```
   FRONTEND_URL=https://lead-nurturing-agent-frontend.onrender.com
   ```
   (Replace with your actual frontend URL)

3. **Redeploy** the backend service (Render will auto-redeploy)

---

## Alternative: Use Docker Compose (Not for Render)

If you want to test locally with both services, use the existing `docker-compose.yml`:

```bash
docker-compose up
```

This runs:
- PostgreSQL database
- Backend service

For frontend, run separately:
```bash
cd frontend
npm run dev
```

---

## Quick Reference: Dockerfile Paths

- **Backend**: `./backend/Dockerfile`
- **Frontend**: `./frontend/Dockerfile`

Both are relative to the repository root.

---

## Troubleshooting

### Backend won't start
- Check database connection variables
- Verify PostgreSQL is running
- Check logs in Render dashboard

### Frontend can't connect to API
- Verify `VITE_API_BASE_URL` is correct
- Check backend CORS settings include frontend URL
- Ensure backend service is running

### CORS errors
- Add frontend URL to backend `FRONTEND_URL` environment variable
- Redeploy backend after adding

