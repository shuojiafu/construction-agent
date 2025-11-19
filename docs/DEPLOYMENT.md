# Deployment Guide

## Production Deployment

### Prerequisites

- Ubuntu 20.04+ or similar Linux distribution
- PostgreSQL 14+
- Python 3.11+
- Nginx (for reverse proxy)
- SSL certificate (Let's Encrypt recommended)

### 1. Server Setup

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and PostgreSQL
sudo apt install python3.11 python3.11-venv postgresql postgresql-contrib nginx -y
```

### 2. Database Setup

```bash
# Create database and user
sudo -u postgres psql
```

```sql
CREATE DATABASE construction_db;
CREATE USER construction_user WITH PASSWORD 'your_secure_password';
ALTER ROLE construction_user SET client_encoding TO 'utf8';
ALTER ROLE construction_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE construction_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE construction_db TO construction_user;
\q
```

### 3. Application Setup

```bash
# Create application directory
sudo mkdir -p /var/www/construction-agent
sudo chown $USER:$USER /var/www/construction-agent
cd /var/www/construction-agent

# Clone repository
git clone <your-repo-url> .

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
nano .env  # Edit with your production settings
```

### 4. Environment Configuration

Edit `/var/www/construction-agent/.env`:

```env
# Application
APP_NAME="Capital Infrastructure Management"
DEBUG=False
ENVIRONMENT=production

# Security - CHANGE THESE!
SECRET_KEY=your-very-secure-random-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=postgresql://construction_user:your_secure_password@localhost:5432/construction_db
ASYNC_DATABASE_URL=postgresql+asyncpg://construction_user:your_secure_password@localhost:5432/construction_db

# CORS - Add your frontend domains
BACKEND_CORS_ORIGINS=["https://yourdomain.com"]

# File Storage
STORAGE_TYPE=local
STORAGE_PATH=/var/www/construction-agent/storage
MAX_UPLOAD_SIZE_MB=100

# Email (configure for production)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=noreply@yourdomain.com
```

### 5. Initialize Database

```bash
# Run database initialization
source venv/bin/activate
python scripts/init_db.py

# Run migrations
alembic upgrade head
```

### 6. Configure Gunicorn

Create `/etc/systemd/system/construction-agent.service`:

```ini
[Unit]
Description=Construction Agent API
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/construction-agent
Environment="PATH=/var/www/construction-agent/venv/bin"
ExecStart=/var/www/construction-agent/venv/bin/gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 127.0.0.1:8000

[Install]
WantedBy=multi-user.target
```

```bash
# Set permissions
sudo chown -R www-data:www-data /var/www/construction-agent

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable construction-agent
sudo systemctl start construction-agent
sudo systemctl status construction-agent
```

### 7. Configure Nginx

Create `/etc/nginx/sites-available/construction-agent`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    client_max_body_size 100M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/construction-agent/static;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/construction-agent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 8. SSL Configuration (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com

# Certbot will automatically configure Nginx for HTTPS
```

### 9. Firewall Configuration

```bash
# Configure UFW firewall
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

## Docker Deployment

### Dockerfile

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: construction_db
      POSTGRES_USER: construction_user
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  app:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    volumes:
      - .:/app
      - ./storage:/app/storage
    ports:
      - "8000:8000"
    depends_on:
      - db
    environment:
      DATABASE_URL: postgresql://construction_user:secure_password@db:5432/construction_db

volumes:
  postgres_data:
```

Deploy with Docker:

```bash
docker-compose up -d
```

## Monitoring and Logging

### Application Logs

```bash
# View application logs
sudo journalctl -u construction-agent -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Health Checks

Set up monitoring for:
- Application health: `GET /health`
- Database connectivity
- Disk space
- Memory usage

## Backup Strategy

### Database Backup

Create `/usr/local/bin/backup-construction-db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/construction-db"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

pg_dump -U construction_user construction_db | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep only last 30 days of backups
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete
```

Add to crontab:
```bash
0 2 * * * /usr/local/bin/backup-construction-db.sh
```

## Security Checklist

- [ ] Change default admin password
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Database backups configured
- [ ] Monitor application logs
- [ ] Rate limiting configured
- [ ] File upload validation enabled

## Scaling

For high-traffic scenarios:

1. **Horizontal Scaling**: Deploy multiple app instances behind a load balancer
2. **Database**: Use read replicas for read-heavy workloads
3. **Caching**: Implement Redis for session management and caching
4. **CDN**: Use CDN for static assets and file storage
5. **Queue**: Add Celery for background tasks

## Troubleshooting

### Application won't start

```bash
# Check logs
sudo journalctl -u construction-agent -n 50

# Check if port is already in use
sudo lsof -i :8000
```

### Database connection issues

```bash
# Test database connection
psql -U construction_user -d construction_db -h localhost
```

### Permission errors

```bash
# Fix file permissions
sudo chown -R www-data:www-data /var/www/construction-agent
sudo chmod -R 755 /var/www/construction-agent
```
