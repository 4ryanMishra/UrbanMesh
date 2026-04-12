# UrbanMesh Deployment Guide

## Prerequisites

### System Requirements
- **OS**: Windows 10/11, Ubuntu 20.04+, or macOS 11+
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 2GB free space
- **Network**: Internet connection for initial setup

### Software Requirements
- **Python**: 3.11 or higher
- **Node.js**: 18.0 or higher
- **npm**: 9.0 or higher (comes with Node.js)
- **Git**: For cloning repository

## Installation Steps

### 1. Clone Repository
```bash
git clone <repository-url>
cd urbanmesh
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Verify Installation
```bash
python -c "import fastapi; import uvicorn; print('Backend dependencies OK')"
```

### 3. Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

#### Verify Installation
```bash
npm run build
```

### 4. Environment Configuration

#### Backend (.env file - optional)
```bash
# backend/.env
PORT=8000
HOST=0.0.0.0
DEMO_MODE=false
LOG_LEVEL=INFO
```

#### Frontend (.env file - optional)
```bash
# frontend/.env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Running the Application

### Option 1: Automated Startup (Recommended)

#### Windows
```bash
start.bat
```

#### Linux/Mac
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Manual Startup

#### Terminal 1 - Backend
```bash
cd backend
python main.py
```

#### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

### Option 3: Demo Mode

#### Windows
```bash
start_demo.bat
```

#### Linux/Mac
```bash
chmod +x start_demo.sh
./start_demo.sh
```

## Verification

### 1. Check Backend Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy", "version": "1.0.0"}
```

### 2. Check Frontend
Open browser to `http://localhost:5173`

You should see:
- Dark theme map centered on Tambaram
- 22 waste bins visible
- Simulation controls in top-right
- Alert feed in top-right corner

### 3. Check WebSocket Connection
Open browser console (F12) and look for:
```
WebSocket connected to ws://localhost:8000
```

## Testing

### Run All Tests
```bash
cd backend
pytest -v
```

### Run Specific Test Suites
```bash
# Unit tests only
pytest tests/test_*.py -v

# Property-based tests
pytest tests/test_*_properties.py -v

# Integration tests
pytest tests/test_*_integration.py -v
```

### Expected Results
- All tests should pass
- Total test count: 100+
- Execution time: <30 seconds

## Troubleshooting

### Backend Issues

#### Port 8000 Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

#### Python Module Not Found
```bash
pip install -r requirements.txt --force-reinstall
```

#### Import Errors
```bash
# Ensure you're in backend directory
cd backend
python -c "import sys; print(sys.path)"
```

### Frontend Issues

#### Port 5173 Already in Use
Edit `frontend/vite.config.ts`:
```typescript
export default defineConfig({
  server: {
    port: 5174  // Change port
  }
})
```

#### npm Install Fails
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

#### WebSocket Connection Failed
Check backend is running:
```bash
curl http://localhost:8000/health
```

Update frontend WebSocket URL in `src/hooks/useWebSocket.ts`:
```typescript
const socket = io('http://localhost:8000', {
  transports: ['websocket', 'polling']
});
```

### Map Not Loading

#### Tiles Not Appearing
- Check internet connection
- CartoDB tiles require internet access
- Fallback to OpenStreetMap if CartoDB fails

#### Map Blank/White
- Check browser console for errors
- Verify Leaflet CSS is loaded
- Clear browser cache

## Production Deployment

### Backend (Production Server)

#### Using Gunicorn
```bash
cd backend
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Using Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t urbanmesh-backend .
docker run -p 8000:8000 urbanmesh-backend
```

### Frontend (Production Build)

#### Build for Production
```bash
cd frontend
npm run build
```

Output in `frontend/dist/`

#### Serve with Nginx
```nginx
server {
    listen 80;
    server_name urbanmesh.example.com;
    
    root /var/www/urbanmesh/dist;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

#### Serve with Apache
```apache
<VirtualHost *:80>
    ServerName urbanmesh.example.com
    DocumentRoot /var/www/urbanmesh/dist
    
    <Directory /var/www/urbanmesh/dist>
        Options -Indexes +FollowSymLinks
        AllowOverride All
        Require all granted
    </Directory>
    
    ProxyPass /api http://localhost:8000/api
    ProxyPassReverse /api http://localhost:8000/api
</VirtualHost>
```

## Performance Optimization

### Backend
- Use Redis for state caching
- Enable gzip compression
- Use connection pooling
- Implement rate limiting

### Frontend
- Enable code splitting
- Lazy load components
- Use service workers for caching
- Optimize bundle size

## Security Considerations

### Backend
- Enable CORS only for trusted origins
- Use HTTPS in production
- Implement authentication/authorization
- Validate all input data
- Rate limit API endpoints

### Frontend
- Sanitize user input
- Use Content Security Policy
- Enable HTTPS
- Implement CSRF protection

## Monitoring

### Backend Metrics
- Request latency
- Error rate
- WebSocket connections
- Simulation tick time
- Memory usage

### Frontend Metrics
- Page load time
- FPS (frames per second)
- WebSocket latency
- Bundle size
- Error tracking

## Backup and Recovery

### Database Backup (if using persistence)
```bash
# Backup
pg_dump urbanmesh > backup_$(date +%Y%m%d).sql

# Restore
psql urbanmesh < backup_20240313.sql
```

### Configuration Backup
```bash
# Backup all config files
tar -czf config_backup.tar.gz backend/.env frontend/.env
```

### Code Backup
```bash
# Create release tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

## Scaling

### Horizontal Scaling
- Use load balancer (Nginx, HAProxy)
- Run multiple backend instances
- Use Redis for shared state
- Implement sticky sessions for WebSocket

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Optimize database queries
- Use caching (Redis, Memcached)
- Enable CDN for static assets

## Support

For issues and questions:
- Check logs: `backend/logs/` and browser console
- Review documentation: `README.md` and `DEMO_SCRIPT.md`
- Run diagnostics: `pytest -v`

---

**Deployment Checklist:**
- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Dependencies installed (backend + frontend)
- [ ] Backend health check passes
- [ ] Frontend loads in browser
- [ ] WebSocket connection established
- [ ] All tests pass
- [ ] Demo mode works
- [ ] Map tiles load correctly
- [ ] Simulation runs smoothly at 60x speed
