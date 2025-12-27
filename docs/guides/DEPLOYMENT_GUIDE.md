# Deployment Guide

## Ludo Premium Digital Board Game
## Version: 1.0.0
## Date: December 26, 2025

---

## Overview

This guide provides comprehensive instructions for deploying Ludo Premium to production environments. The application supports multiple deployment strategies from simple containerized deployments to managed cloud platforms.

**Deployment Options:**
- **Quick Deploy**: Managed platforms (Vercel + Railway/Fly.io)
- **Container Deploy**: Docker with cloud providers
- **Full Infrastructure**: Kubernetes with comprehensive monitoring

---

## Prerequisites

### Required Tools
```bash
# Development tools
node --version    # >= 20.0.0
python --version  # >= 3.11
docker --version  # >= 24.0.0

# Cloud tools (choose based on deployment)
vercel --version  # Frontend deployment
railway --version # Backend deployment (alternative)
aws --version     # AWS deployment
terraform --version # Infrastructure as Code
kubectl --version # Kubernetes deployment
```

### Required Accounts
- **GitHub** account for code repository
- **Vercel** account for frontend hosting
- **Railway/Fly.io** account for backend hosting
- **Neon/PlanetScale** account for database (managed)
- **Upstash** account for Redis (managed)
- **AWS/GCP** account for full infrastructure

### Domain Requirements
- Custom domain name (optional but recommended for production)
- SSL certificate (automatically provided by most platforms)
- DNS management access

---

## Environment Configuration

### Environment Variables

Create environment files for each service:

#### Frontend (.env)
```bash
# API Configuration
VITE_API_URL=https://api.yourdomain.com
VITE_WS_URL=wss://api.yourdomain.com

# Feature Flags
VITE_ENABLE_SOUND=true
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_PWA=true

# Application
VITE_APP_NAME="Ludo Premium"
VITE_APP_VERSION=1.0.0
VITE_BUILD_VERSION=${GITHUB_SHA:0:7}

# Analytics (optional)
VITE_GA_MEASUREMENT_ID=G-XXXXXXXXXX
VITE_SENTRY_DSN=https://xxx@xxx.ingest.sentry.io/xxx

# Environment
NODE_ENV=production
```

#### Backend (.env)
```bash
# Application
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-super-secret-key-here
API_PREFIX=/api/v1

# Database
DATABASE_URL=postgresql://user:pass@host:5432/ludo_prod
REDIS_URL=redis://user:pass@host:6379/0

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30
JWT_REFRESH_EXPIRE_DAYS=30

# CORS
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60

# Security
SECURITY_PASSWORD_SALT=your-password-salt
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# Monitoring
SENTRY_DSN=https://xxx@xxx.ingest.sentry.io/xxx
LOG_LEVEL=INFO

# External Services
UPSTASH_REDIS_REST_URL=https://xxx.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token
```

### Secrets Management

**Required Secrets:**
- `JWT_SECRET_KEY`: 32+ character random string
- `SECRET_KEY`: Django-style secret key
- `DATABASE_URL`: Full PostgreSQL connection string
- `REDIS_URL`: Redis connection string with credentials

**Generate Secrets:**
```bash
# Generate JWT secret
openssl rand -base64 32

# Generate Django-style secret
python -c 'import secrets; print(secrets.token_urlsafe(50))'

# Generate password salt
openssl rand -base64 16
```

---

## Quick Deploy (Recommended)

### Option 1: Vercel + Railway

**Step 1: Deploy Database**
```bash
# Using Neon (PostgreSQL)
1. Visit neon.tech
2. Create new project: "ludo-production"
3. Copy connection string
4. Run initial schema:
   psql $DATABASE_URL -f src/database/schema/schema.sql
```

**Step 2: Deploy Backend**
```bash
# Using Railway
1. Connect GitHub repository
2. Create new project from repo
3. Set root directory: "src/backend"
4. Add environment variables
5. Deploy automatically triggers
```

**Step 3: Deploy Frontend**
```bash
# Using Vercel
1. Install Vercel CLI: npm i -g vercel
2. Login: vercel login
3. Navigate to frontend: cd src/frontend
4. Deploy: vercel --prod
5. Set environment variables in Vercel dashboard
```

**Step 4: Configure Domain**
```bash
# Add custom domain in Vercel
1. Go to Project Settings > Domains
2. Add your domain: yourdomain.com
3. Configure DNS records as shown
4. SSL certificate auto-generated
```

### Option 2: Netlify + Fly.io

**Database Setup:**
```bash
# Using PlanetScale
1. Create account at planetscale.com
2. Create database: "ludo-prod"
3. Import schema via dashboard or CLI
4. Get connection string
```

**Backend Deployment:**
```bash
# Using Fly.io
1. Install flyctl: curl -L https://fly.io/install.sh | sh
2. Login: flyctl login
3. Navigate to backend: cd src/backend
4. Initialize: flyctl launch
5. Configure fly.toml:

app = "ludo-backend"
primary_region = "ord"

[build]
  builder = "paketobuildpacks/builder:base"

[env]
  PORT = "8000"
  ENVIRONMENT = "production"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true

6. Set secrets: flyctl secrets set DATABASE_URL=xxx JWT_SECRET_KEY=xxx
7. Deploy: flyctl deploy
```

**Frontend Deployment:**
```bash
# Using Netlify
1. Connect GitHub repository
2. Set build directory: "src/frontend"
3. Build command: "npm run build"
4. Publish directory: "dist"
5. Add environment variables
6. Deploy automatically
```

---

## Container Deployment

### Docker Production Setup

**Frontend Dockerfile:**
```dockerfile
# Multi-stage build for production
FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production --silent

COPY . .
RUN npm run build

# Production image
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost || exit 1

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**Backend Dockerfile:**
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN adduser --disabled-password --gecos '' appuser

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:$PORT/health || exit 1

EXPOSE $PORT

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Production Docker Compose:**
```yaml
version: '3.8'

services:
  frontend:
    build:
      context: ./src/frontend
      dockerfile: Dockerfile.prod
    restart: unless-stopped
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.frontend.rule=Host(`yourdomain.com`)"
      - "traefik.http.routers.frontend.tls.certresolver=letsencrypt"

  backend:
    build:
      context: ./src/backend
    restart: unless-stopped
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    depends_on:
      - db
      - redis
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.backend.rule=Host(`api.yourdomain.com`)"
      - "traefik.http.routers.backend.tls.certresolver=letsencrypt"

  db:
    image: postgres:15-alpine
    restart: unless-stopped
    environment:
      - POSTGRES_DB=ludo_prod
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5

  traefik:
    image: traefik:v3.0
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./traefik.yml:/traefik.yml
      - ./acme.json:/acme.json
    environment:
      - CLOUDFLARE_EMAIL=${CLOUDFLARE_EMAIL}
      - CLOUDFLARE_API_KEY=${CLOUDFLARE_API_KEY}

volumes:
  postgres_data:
  redis_data:

networks:
  default:
    name: ludo-network
```

### AWS ECS Deployment

**Task Definition (JSON):**
```json
{
  "family": "ludo-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "ludo-backend",
      "image": "ACCOUNT.dkr.ecr.REGION.amazonaws.com/ludo-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "/ludo/prod/database-url"
        },
        {
          "name": "JWT_SECRET_KEY",
          "valueFrom": "/ludo/prod/jwt-secret"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ludo-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": [
          "CMD-SHELL",
          "curl -f http://localhost:8000/health || exit 1"
        ],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

---

## Infrastructure as Code

### Terraform Configuration

**Main Infrastructure:**
```hcl
# main.tf
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC and Networking
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name        = "ludo-vpc"
    Environment = var.environment
  }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "ludo-igw"
  }
}

# Public subnets
resource "aws_subnet" "public" {
  count = 2

  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.${count.index + 1}.0/24"
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "ludo-public-subnet-${count.index + 1}"
    Type = "Public"
  }
}

# Private subnets
resource "aws_subnet" "private" {
  count = 2

  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.${count.index + 10}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name = "ludo-private-subnet-${count.index + 1}"
    Type = "Private"
  }
}

# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "ludo-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }

  tags = {
    Environment = var.environment
  }
}

# Application Load Balancer
resource "aws_lb" "main" {
  name               = "ludo-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id

  enable_deletion_protection = false

  tags = {
    Environment = var.environment
  }
}

# RDS PostgreSQL Database
resource "aws_db_instance" "main" {
  identifier     = "ludo-db"
  engine         = "postgres"
  engine_version = "15.4"
  instance_class = "db.t3.micro"

  allocated_storage     = 20
  max_allocated_storage = 100
  storage_type          = "gp2"
  storage_encrypted     = true

  db_name  = "ludo_prod"
  username = var.db_username
  password = var.db_password

  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  skip_final_snapshot = var.environment != "production"
  deletion_protection = var.environment == "production"

  tags = {
    Environment = var.environment
  }
}

# ElastiCache Redis
resource "aws_elasticache_subnet_group" "main" {
  name       = "ludo-cache-subnet"
  subnet_ids = aws_subnet.private[*].id
}

resource "aws_elasticache_cluster" "main" {
  cluster_id           = "ludo-redis"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.main.name
  security_group_ids   = [aws_security_group.redis.id]

  tags = {
    Environment = var.environment
  }
}
```

**Variables:**
```hcl
# variables.tf
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
}

variable "db_username" {
  description = "Database username"
  type        = string
  default     = "ludo_admin"
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
}
```

### Deployment Commands

**Infrastructure Deployment:**
```bash
# Initialize Terraform
cd infrastructure/terraform
terraform init

# Plan deployment
terraform plan -var-file=environments/production.tfvars

# Apply infrastructure
terraform apply -var-file=environments/production.tfvars

# Get outputs
terraform output
```

---

## CI/CD Pipeline

### GitHub Actions Workflow

```yaml
name: Production Deployment

on:
  push:
    branches: [ main ]
    tags: [ 'v*' ]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: src/frontend/package-lock.json

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          cd src/frontend && npm ci
          cd ../backend && pip install -r requirements.txt

      - name: Run tests
        run: |
          cd src/frontend && npm run test:coverage
          cd ../backend && pytest --cov=. --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./src/frontend/coverage/lcov.info,./src/backend/coverage.xml

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write

    steps:
      - uses: actions/checkout@v4

      - name: Log in to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push backend image
        uses: docker/build-push-action@v5
        with:
          context: ./src/backend
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/backend:latest
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/backend:${{ github.sha }}

      - name: Build and push frontend image
        uses: docker/build-push-action@v5
        with:
          context: ./src/frontend
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/frontend:latest
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}/frontend:${{ github.sha }}

  deploy-frontend:
    needs: [test, build-and-push]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'
          working-directory: src/frontend

  deploy-backend:
    needs: [test, build-and-push]
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Railway
        uses: railway-cli/railway-action@v1
        with:
          api-token: ${{ secrets.RAILWAY_TOKEN }}
          working-directory: src/backend
        env:
          RAILWAY_PROJECT_ID: ${{ secrets.RAILWAY_PROJECT_ID }}
          RAILWAY_ENVIRONMENT: production

  deploy-infrastructure:
    needs: [test]
    if: github.ref_type == 'tag'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1

      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: 1.6.0

      - name: Terraform Apply
        run: |
          cd infrastructure/terraform
          terraform init
          terraform plan -var-file=environments/production.tfvars
          terraform apply -auto-approve -var-file=environments/production.tfvars
```

---

## Database Management

### Initial Schema Setup

**Run Database Migrations:**
```bash
# Connect to database
psql $DATABASE_URL

# Create schema
\i src/database/schema/schema.sql

# Create indexes
\i src/database/schema/indexes.sql

# Insert sample data (optional)
\i src/database/seeds/sample_games.sql
```

### Production Database Setup

**Automated Setup Script:**
```bash
#!/bin/bash
# scripts/setup-production-db.sh

set -e

echo "🗄️ Setting up production database..."

# Check required environment variables
if [[ -z "$DATABASE_URL" ]]; then
    echo "❌ DATABASE_URL environment variable is required"
    exit 1
fi

# Run schema migration
echo "📋 Creating database schema..."
psql $DATABASE_URL -f src/database/schema/schema.sql

# Create indexes for performance
echo "⚡ Creating performance indexes..."
psql $DATABASE_URL -f src/database/schema/indexes.sql

# Set up database user permissions
echo "🔐 Configuring permissions..."
psql $DATABASE_URL << EOF
-- Create read-only user for analytics
CREATE USER analytics_reader WITH PASSWORD '${ANALYTICS_PASSWORD}';
GRANT CONNECT ON DATABASE $(echo $DATABASE_URL | sed 's/.*\///') TO analytics_reader;
GRANT USAGE ON SCHEMA public TO analytics_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO analytics_reader;

-- Create backup user
CREATE USER backup_user WITH PASSWORD '${BACKUP_PASSWORD}';
GRANT CONNECT ON DATABASE $(echo $DATABASE_URL | sed 's/.*\///') TO backup_user;
GRANT USAGE ON SCHEMA public TO backup_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO backup_user;
EOF

echo "✅ Database setup complete!"
```

### Backup Strategy

**Automated Backups:**
```bash
#!/bin/bash
# scripts/backup-database.sh

BACKUP_DIR="/backups/ludo"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ludo_backup_$DATE.sql"

# Create backup directory
mkdir -p $BACKUP_DIR

# Create backup
echo "📦 Creating database backup..."
pg_dump $DATABASE_URL > $BACKUP_FILE

# Compress backup
gzip $BACKUP_FILE

# Upload to S3 (optional)
if [[ -n "$AWS_S3_BUCKET" ]]; then
    aws s3 cp $BACKUP_FILE.gz s3://$AWS_S3_BUCKET/backups/
fi

# Clean up old backups (keep last 7 days)
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "✅ Backup created: $BACKUP_FILE.gz"
```

---

## Monitoring & Observability

### Application Monitoring Setup

**Sentry Configuration:**
```python
# backend/utils/monitoring.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

def setup_sentry(dsn: str, environment: str):
    sentry_sdk.init(
        dsn=dsn,
        integrations=[
            FastApiIntegration(auto_enabling_integrations=False),
            SqlalchemyIntegration(),
        ],
        environment=environment,
        traces_sample_rate=0.1,
        send_default_pii=False,
    )
```

**Frontend Monitoring:**
```typescript
// frontend/src/lib/monitoring.ts
import * as Sentry from '@sentry/browser'
import { BrowserTracing } from '@sentry/tracing'

export function initMonitoring() {
  if (import.meta.env.PROD && import.meta.env.VITE_SENTRY_DSN) {
    Sentry.init({
      dsn: import.meta.env.VITE_SENTRY_DSN,
      environment: import.meta.env.MODE,
      integrations: [
        new BrowserTracing(),
      ],
      tracesSampleRate: 0.1,
    })
  }
}
```

### Health Checks

**Comprehensive Health Check:**
```python
# backend/api/routes/health.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from redis import Redis

router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@router.get("/health/deep")
async def deep_health_check(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    """Deep health check with dependencies"""
    checks = {
        "database": False,
        "redis": False,
        "disk_space": False
    }

    try:
        # Database check
        result = await db.execute(text("SELECT 1"))
        checks["database"] = result.scalar() == 1

        # Redis check
        checks["redis"] = redis.ping()

        # Disk space check
        import shutil
        total, used, free = shutil.disk_usage("/")
        checks["disk_space"] = (free / total) > 0.1  # 10% free space

    except Exception as e:
        logger.error(f"Health check failed: {e}")

    status = "healthy" if all(checks.values()) else "unhealthy"
    status_code = 200 if status == "healthy" else 503

    return JSONResponse(
        status_code=status_code,
        content={
            "status": status,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

### Logging Configuration

**Structured Logging:**
```python
# backend/utils/logger.py
import logging
import sys
from typing import Any, Dict
import json

class StructuredLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.setup_logging()

    def setup_logging(self):
        handler = logging.StreamHandler(sys.stdout)
        formatter = StructuredFormatter()
        handler.setFormatter(formatter)

        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(handler)

    def info(self, message: str, extra: Dict[str, Any] = None):
        self.logger.info(message, extra=extra or {})

class StructuredFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if hasattr(record, 'extra'):
            log_data.update(record.extra)

        return json.dumps(log_data)
```

---

## Security Hardening

### Production Security Checklist

**Application Security:**
- [ ] JWT secrets are randomly generated and stored securely
- [ ] Database credentials use strong passwords
- [ ] API rate limiting is configured
- [ ] HTTPS is enforced for all traffic
- [ ] CORS is configured with specific origins
- [ ] Input validation is implemented for all endpoints
- [ ] SQL injection protection via ORM
- [ ] XSS protection with CSP headers

**Infrastructure Security:**
- [ ] Database is not publicly accessible
- [ ] Redis is password-protected
- [ ] Load balancer has security groups configured
- [ ] SSL/TLS certificates are valid and auto-renewing
- [ ] Security updates are automated where possible
- [ ] Backup data is encrypted at rest
- [ ] Access logs are enabled and monitored

**Secrets Management:**
```bash
# Use AWS Secrets Manager
aws secretsmanager create-secret \
    --name "ludo/prod/database-url" \
    --description "Production database connection string" \
    --secret-string "$DATABASE_URL"

aws secretsmanager create-secret \
    --name "ludo/prod/jwt-secret" \
    --description "JWT signing secret" \
    --secret-string "$JWT_SECRET_KEY"
```

### Security Headers

**Nginx Security Configuration:**
```nginx
# nginx.conf security headers
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL configuration
    ssl_certificate /etc/ssl/certs/yourdomain.com.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.com.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' wss:;" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req zone=api burst=20 nodelay;

    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Performance Optimization

### CDN Configuration

**CloudFlare Setup:**
```yaml
# cloudflare-workers/cache-rules.js
export default {
  async fetch(request, env) {
    const url = new URL(request.url)

    // Cache static assets aggressively
    if (url.pathname.match(/\.(js|css|png|jpg|svg|woff2?)$/)) {
      return fetch(request, {
        cf: {
          cacheTtl: 31536000, // 1 year
          cacheEverything: true,
        }
      })
    }

    // Cache API responses briefly
    if (url.pathname.startsWith('/api/')) {
      return fetch(request, {
        cf: {
          cacheTtl: 300, // 5 minutes
        }
      })
    }

    // Default behavior
    return fetch(request)
  }
}
```

### Database Performance

**Connection Pooling:**
```python
# backend/database/connection.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

engine = create_async_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)

async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
```

**Query Optimization:**
```sql
-- Critical indexes for performance
CREATE INDEX CONCURRENTLY idx_games_status_created_at ON games(status, created_at DESC);
CREATE INDEX CONCURRENTLY idx_players_game_id_position ON players(game_id, position);
CREATE INDEX CONCURRENTLY idx_pieces_player_id_state ON pieces(player_id, state);
CREATE INDEX CONCURRENTLY idx_moves_game_id_executed_at ON moves(game_id, executed_at DESC);

-- Analyze query performance
ANALYZE;
```

---

## Disaster Recovery

### Backup and Restore Procedures

**Automated Backup:**
```bash
#!/bin/bash
# scripts/disaster-recovery.sh

BACKUP_RETENTION_DAYS=30
S3_BUCKET="ludo-backups"

# Full database backup
backup_database() {
    echo "📦 Creating database backup..."

    DATE=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="/tmp/ludo_backup_$DATE.sql"

    pg_dump $DATABASE_URL > $BACKUP_FILE
    gzip $BACKUP_FILE

    # Upload to S3
    aws s3 cp $BACKUP_FILE.gz s3://$S3_BUCKET/database/

    # Clean up local file
    rm $BACKUP_FILE.gz

    echo "✅ Database backup uploaded to S3"
}

# Application state backup
backup_redis() {
    echo "📦 Creating Redis backup..."

    DATE=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="/tmp/redis_backup_$DATE.rdb"

    redis-cli --rdb $BACKUP_FILE
    gzip $BACKUP_FILE

    aws s3 cp $BACKUP_FILE.gz s3://$S3_BUCKET/redis/
    rm $BACKUP_FILE.gz

    echo "✅ Redis backup uploaded to S3"
}

# Clean old backups
cleanup_old_backups() {
    echo "🧹 Cleaning up old backups..."

    CUTOFF_DATE=$(date -d "$BACKUP_RETENTION_DAYS days ago" +%Y%m%d)

    aws s3 ls s3://$S3_BUCKET/database/ | while read -r line; do
        BACKUP_DATE=$(echo $line | grep -oP '\d{8}_\d{6}')
        if [[ "$BACKUP_DATE" < "$CUTOFF_DATE" ]]; then
            BACKUP_NAME=$(echo $line | awk '{print $4}')
            aws s3 rm s3://$S3_BUCKET/database/$BACKUP_NAME
        fi
    done

    echo "✅ Cleanup complete"
}

# Run backup procedure
main() {
    backup_database
    backup_redis
    cleanup_old_backups
}

main "$@"
```

### Recovery Procedures

**Database Restore:**
```bash
#!/bin/bash
# scripts/restore-database.sh

set -e

if [[ -z "$1" ]]; then
    echo "Usage: $0 <backup-file-name>"
    echo "Available backups:"
    aws s3 ls s3://ludo-backups/database/ | tail -10
    exit 1
fi

BACKUP_NAME="$1"
TEMP_FILE="/tmp/restore_$(date +%s).sql"

echo "🔄 Restoring database from $BACKUP_NAME..."

# Download backup
aws s3 cp s3://ludo-backups/database/$BACKUP_NAME $TEMP_FILE.gz

# Decompress
gunzip $TEMP_FILE.gz

# Confirm before restore
read -p "⚠️  This will overwrite the current database. Continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Restore cancelled"
    rm $TEMP_FILE
    exit 1
fi

# Drop and recreate database (be careful!)
echo "🗄️ Recreating database..."
psql $DATABASE_URL << EOF
SELECT pg_terminate_backend(pid) FROM pg_stat_activity
WHERE datname = current_database() AND pid <> pg_backend_pid();
EOF

# Restore from backup
psql $DATABASE_URL < $TEMP_FILE

# Clean up
rm $TEMP_FILE

echo "✅ Database restored successfully"
echo "🔍 Verify the restore by checking key data"
```

---

## Troubleshooting

### Common Deployment Issues

**Container Issues:**
```bash
# Check container health
docker ps
docker logs ludo-backend
docker logs ludo-frontend

# Debug container
docker exec -it ludo-backend /bin/bash
ps aux
curl http://localhost:8000/health

# Resource usage
docker stats
```

**Database Connection Issues:**
```bash
# Test database connectivity
psql $DATABASE_URL -c "SELECT version();"

# Check connection pool
psql $DATABASE_URL -c "SELECT * FROM pg_stat_activity;"

# Verify schema
psql $DATABASE_URL -c "\dt"
```

**Performance Issues:**
```bash
# Check API response times
curl -w "@curl-format.txt" -s -o /dev/null https://api.yourdomain.com/health

# Monitor database performance
psql $DATABASE_URL -c "SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Check Redis performance
redis-cli --latency-history

# System resources
top
df -h
free -h
```

### Rollback Procedures

**Application Rollback:**
```bash
#!/bin/bash
# scripts/rollback.sh

PREVIOUS_VERSION="$1"

if [[ -z "$PREVIOUS_VERSION" ]]; then
    echo "Usage: $0 <previous-version-tag>"
    exit 1
fi

echo "🔄 Rolling back to version $PREVIOUS_VERSION..."

# Update image tags
docker pull ghcr.io/yourorg/ludo-backend:$PREVIOUS_VERSION
docker pull ghcr.io/yourorg/ludo-frontend:$PREVIOUS_VERSION

# Update running containers
docker-compose down
docker-compose up -d

# Verify rollback
sleep 30
curl -f http://localhost/health || {
    echo "❌ Rollback verification failed"
    exit 1
}

echo "✅ Rollback completed successfully"
```

### Emergency Procedures

**Service Degradation Response:**
```bash
#!/bin/bash
# scripts/emergency-response.sh

# Scale down non-essential services
docker-compose scale worker=0

# Enable maintenance mode
touch /tmp/maintenance-mode

# Redirect traffic to status page
# (Implement in load balancer configuration)

# Alert the team
curl -X POST $SLACK_WEBHOOK -d '{"text":"🚨 Ludo Premium is in emergency maintenance mode"}'

echo "🚨 Emergency maintenance mode activated"
```

---

This deployment guide provides comprehensive instructions for deploying Ludo Premium to production environments with proper security, monitoring, and disaster recovery procedures. Choose the deployment method that best fits your infrastructure requirements and operational capabilities.