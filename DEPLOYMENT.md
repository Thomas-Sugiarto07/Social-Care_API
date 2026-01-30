# Panduan Deployment ke Railway

## Langkah-langkah Detail

### 1. Persiapan Akun Railway

1. Buka https://railway.app
2. Sign up menggunakan GitHub account
3. Verifikasi email Anda

### 2. Setup Project di Railway

#### A. Buat Project Baru
1. Klik "New Project"
2. Pilih "Empty Project"
3. Beri nama project: "social-care-api"

#### B. Tambahkan PostgreSQL Database
1. Di project dashboard, klik "New"
2. Pilih "Database" → "Add PostgreSQL"
3. Railway akan otomatis provision database
4. Database URL akan tersedia di environment variables sebagai `DATABASE_URL`

#### C. Tambahkan Redis
1. Klik "New" lagi
2. Pilih "Database" → "Add Redis"
3. Redis URL akan tersedia sebagai `REDIS_URL`

### 3. Deploy API Service

#### Opsi A: Deploy dari GitHub (Recommended)

1. Push code Anda ke GitHub repository
2. Di Railway project, klik "New"
3. Pilih "GitHub Repo"
4. Authorize Railway untuk akses GitHub
5. Pilih repository `social-care-api`
6. Railway akan otomatis detect Python project

#### Opsi B: Deploy Manual via CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Link project
railway link

# Deploy
railway up
```

### 4. Configure Environment Variables

Di Railway dashboard, buka service yang baru dibuat, lalu ke tab "Variables":

```bash
# Database (Auto-generated, jangan ubah)
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}

# JWT Configuration
SECRET_KEY=<generate-random-string-here>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
API_V1_PREFIX=/api/v1
PROJECT_NAME=Social Care Daily Check-in API
DEBUG=False

# Monitoring Rules
MAX_CHECKIN_DELAY_HOURS=6
MAX_MISSED_DAYS=2

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60

# Optional: Notification
WEBHOOK_URL=
EMAIL_GATEWAY_URL=
```

**Generate SECRET_KEY:**
```python
import secrets
print(secrets.token_urlsafe(32))
```

### 5. Configure Build & Start Command

Di tab "Settings" → "Deploy":

**Build Command** (optional):
```bash
pip install -r requirements.txt
```

**Start Command**:
```bash
python init_db.py && uvicorn main:app --host 0.0.0.0 --port $PORT
```

### 6. Deploy Celery Worker (Optional - untuk Background Tasks)

Jika Anda ingin menggunakan background monitoring tasks:

1. Klik "New" di project
2. Pilih "Empty Service"
3. Beri nama "celery-worker"
4. Link ke repository yang sama
5. Set environment variables yang sama
6. Set start command:
   ```bash
   celery -A app.tasks.celery_app worker --loglevel=info
   ```

7. Buat service lagi untuk beat scheduler:
   - Nama: "celery-beat"
   - Start command:
     ```bash
     celery -A app.tasks.celery_app beat --loglevel=info
     ```

### 7. Verifikasi Deployment

Setelah deployment selesai:

1. Railway akan memberikan public URL (contoh: `https://social-care-api-production.up.railway.app`)
2. Test health check:
   ```bash
   curl https://your-app.up.railway.app/health
   ```
3. Akses API documentation:
   ```
   https://your-app.up.railway.app/api/v1/docs
   ```

### 8. Setup Custom Domain (Optional)

1. Di Railway dashboard, buka service
2. Ke tab "Settings" → "Domains"
3. Klik "Generate Domain" untuk subdomain gratis
4. Atau "Custom Domain" untuk domain sendiri

### 9. Monitoring & Logs

#### View Logs
1. Di Railway dashboard, buka service
2. Klik tab "Deployments"
3. Pilih deployment yang aktif
4. View logs real-time

#### Metrics
- Railway menyediakan metrics otomatis (CPU, Memory, Network)
- Akses di tab "Metrics"

#### Custom Metrics
- Akses Prometheus metrics di: `https://your-app.up.railway.app/metrics`

### 10. Database Migration (Jika Diperlukan)

Jika Anda update database schema:

```bash
# Via Railway CLI
railway run alembic revision --autogenerate -m "description"
railway run alembic upgrade head
```

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | Yes | - | PostgreSQL connection string |
| REDIS_URL | Yes | - | Redis connection string |
| SECRET_KEY | Yes | - | JWT secret key |
| ALGORITHM | No | HS256 | JWT algorithm |
| ACCESS_TOKEN_EXPIRE_MINUTES | No | 30 | Access token expiry |
| REFRESH_TOKEN_EXPIRE_DAYS | No | 7 | Refresh token expiry |
| API_V1_PREFIX | No | /api/v1 | API prefix |
| PROJECT_NAME | No | Social Care API | Project name |
| DEBUG | No | False | Debug mode |
| MAX_CHECKIN_DELAY_HOURS | No | 6 | Max delay for check-in |
| MAX_MISSED_DAYS | No | 2 | Max missed days before escalation |
| RATE_LIMIT_PER_MINUTE | No | 60 | Rate limit per IP |
| WEBHOOK_URL | No | - | Webhook for notifications |
| EMAIL_GATEWAY_URL | No | - | Email gateway URL |

## Troubleshooting

### Build Failed
- Cek `requirements.txt` untuk dependency issues
- Pastikan Python version compatible (3.11+)
- View build logs untuk error details

### Database Connection Error
- Pastikan PostgreSQL service running
- Cek DATABASE_URL format: `postgresql://user:pass@host:port/db`
- Verify database service linked ke API service

### Redis Connection Error
- Pastikan Redis service running
- Cek REDIS_URL format: `redis://host:port/db`
- Verify Redis service linked ke API service

### Application Crash
- View logs di Railway dashboard
- Cek environment variables
- Verify start command correct

### Rate Limit Issues
- Increase RATE_LIMIT_PER_MINUTE
- Atau implement IP whitelist

## Scaling

### Vertical Scaling
1. Di Railway dashboard, buka service
2. Ke tab "Settings" → "Resources"
3. Adjust memory/CPU limits

### Horizontal Scaling
Railway Pro plan mendukung multiple replicas:
1. Settings → "Replicas"
2. Set desired replica count

## Cost Estimation

Railway pricing (as of 2024):
- **Hobby Plan**: $5/month
  - 500 hours execution time
  - $0.000231/GB-hour for memory
  - $0.000463/vCPU-hour
  
- **Pro Plan**: $20/month
  - Unlimited execution time
  - Same resource pricing
  - Priority support

Estimasi untuk Social Care API:
- API Service: ~$5-10/month
- PostgreSQL: ~$5/month
- Redis: ~$3/month
- Celery Workers (optional): ~$5-10/month

**Total**: ~$13-28/month tergantung traffic

## Security Checklist

- [ ] Change default admin password
- [ ] Set strong SECRET_KEY
- [ ] Enable HTTPS (Railway provides by default)
- [ ] Configure CORS properly
- [ ] Set appropriate rate limits
- [ ] Regular backup database
- [ ] Monitor logs for suspicious activity
- [ ] Keep dependencies updated
- [ ] Use environment variables for secrets

## Backup & Recovery

### Database Backup
```bash
# Via Railway CLI
railway run pg_dump $DATABASE_URL > backup.sql
```

### Restore Database
```bash
railway run psql $DATABASE_URL < backup.sql
```

## Support

Jika mengalami masalah:
1. Cek Railway documentation: https://docs.railway.app
2. Railway Discord community: https://discord.gg/railway
3. GitHub issues untuk project ini

## Next Steps

Setelah deployment berhasil:
1. Test semua endpoints
2. Setup monitoring alerts
3. Configure backup schedule
4. Setup CI/CD pipeline
5. Implement additional features sesuai kebutuhan