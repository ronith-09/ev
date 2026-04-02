# Docker Setup Guide for Carbonate Backend

## Prerequisites
- Docker Desktop installed ([download here](https://www.docker.com/products/docker-desktop))
- Running on Windows, Mac, or Linux

## Quick Start

### Step 1: Start the Docker containers
```bash
cd carbonate-app
docker-compose up -d
```

This will:
- ✅ Start PostgreSQL database on port 5432
- ✅ Build and start FastAPI backend on port 8000
- ✅ Set up all necessary volumes for data persistence
- ✅ PaddleOCR will work perfectly in the Linux container

### Step 2: Verify it's running
```bash
docker-compose logs -f backend
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Initial database setup (first time only)
```bash
docker-compose exec backend python create_db.py
```

### Step 4: Test the API
```bash
curl http://localhost:8000/docs
```

Or visit in browser: `http://localhost:8000/docs`

---

## Common Commands

### Stop containers
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f backend     # Follow backend logs
docker-compose logs -f postgres    # Follow database logs
docker-compose logs                # Show all logs
```

### Restart the backend
```bash
docker-compose restart backend
```

### Access the database
```bash
docker-compose exec postgres psql -U postgres -d carbonate_db
```

### Rebuild the image (after code changes)
```bash
docker-compose build backend
docker-compose up -d backend
```

---

## Important Notes

✅ **PaddleOCR works perfectly** on Linux in Docker - no OneDNN compatibility issues

✅ **Code changes auto-reload** - editing Python files updates the running container automatically (thanks to `--reload`)

✅ **Database persists** - data saved in `postgres_data` volume survives container restarts

✅ **Ports exposed**: 
- Backend: `http://localhost:8000`
- Database: `localhost:5432` (for local tools like pgAdmin)

---

## Troubleshooting

### Port 5432/8000 already in use?
```bash
# Stop conflicting services
docker-compose down
# Or change ports in docker-compose.yml
```

### Container won't start?
```bash
docker-compose logs backend
# Check the error message
```

### Need to rebuild after major changes?
```bash
docker-compose build --no-cache backend
docker-compose up -d backend
```

### Access uploaded screenshots
```
./backend/uploads/screenshots/
```

---

## Production Deployment

When deploying to production:
1. Remove `--reload` flag from command
2. Use a production-grade ASGI server (Gunicorn with Uvicorn workers)
3. Set `POSTGRES_PASSWORD` to a secure value
4. Configure proper backup strategy for `postgres_data` volume

---

## Frontend Development

The frontend can call the API at:
```
http://localhost:8000
```

Or set `VITE_API_BASE_URL=http://localhost:8000` in frontend .env if needed.
