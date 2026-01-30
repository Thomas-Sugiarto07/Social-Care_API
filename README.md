# Social Care Daily Check-in API

Backend service berbasis FastAPI untuk sistem pemantauan preventif bagi individu yang hidup sendiri.

## Fitur Utama

- ✅ Autentikasi JWT dengan refresh token
- ✅ Role-based access control (USER, EMERGENCY_CONTACT, ADMIN)
- ✅ Daily check-in tracking
- ✅ Rule-based monitoring (tanpa AI/ML)
- ✅ Emergency contact management
- ✅ Notification system
- ✅ Escalation mechanism
- ✅ Audit logging
- ✅ Rate limiting
- ✅ Prometheus metrics
- ✅ Health check endpoint
- ✅ Redis caching
- ✅ Background tasks dengan Celery

## Tech Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **ORM**: SQLAlchemy
- **Auth**: JWT + OAuth2
- **Task Queue**: Celery
- **Monitoring**: Prometheus

## Setup Lokal

### 1. Install Dependencies

```bash
cd social-care-api
pip install -r requirements.txt
```

### 2. Setup Environment Variables

Copy `.env.example` ke `.env` dan sesuaikan konfigurasi:

```bash
cp .env.example .env
```

Edit `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/socialcare
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-this
```

### 3. Initialize Database

```bash
python init_db.py
```

### 4. Run Application

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Run Celery Worker (Optional - untuk background tasks)

```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

### 6. Run Celery Beat (Optional - untuk scheduled tasks)

```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

## Deployment ke Railway

### 1. Persiapan

1. Buat akun di [Railway.app](https://railway.app)
2. Install Railway CLI (optional):
   ```bash
   npm install -g @railway/cli
   ```

### 2. Setup Database & Redis di Railway

1. Buat project baru di Railway
2. Tambahkan PostgreSQL database:
   - Klik "New" → "Database" → "PostgreSQL"
3. Tambahkan Redis:
   - Klik "New" → "Database" → "Redis"

### 3. Deploy API

1. Klik "New" → "GitHub Repo" atau "Empty Service"
2. Jika menggunakan GitHub, connect repository Anda
3. Jika manual, upload folder `social-care-api`

### 4. Configure Environment Variables

Di Railway dashboard, tambahkan environment variables:

```
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
SECRET_KEY=your-production-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
API_V1_PREFIX=/api/v1
PROJECT_NAME=Social Care Daily Check-in API
DEBUG=False
MAX_CHECKIN_DELAY_HOURS=6
MAX_MISSED_DAYS=2
RATE_LIMIT_PER_MINUTE=60
```

### 5. Configure Start Command

Di Railway settings, set start command:

```bash
python init_db.py && uvicorn main:app --host 0.0.0.0 --port $PORT
```

### 6. Deploy Celery Worker (Optional)

Untuk background tasks, buat service terpisah dengan command:

```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

Dan satu lagi untuk beat scheduler:

```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

## API Documentation

Setelah aplikasi berjalan, akses dokumentasi interaktif di:

- Swagger UI: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register user baru
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh access token

### Users
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update current user profile
- `GET /api/v1/users/{user_id}` - Get user by ID

### Check-ins
- `POST /api/v1/checkins/` - Create daily check-in
- `GET /api/v1/checkins/` - Get my check-ins
- `GET /api/v1/checkins/stats` - Get check-in statistics

### Emergency Contacts
- `POST /api/v1/emergency-contacts/` - Create emergency contact
- `GET /api/v1/emergency-contacts/` - List emergency contacts
- `GET /api/v1/emergency-contacts/{id}` - Get emergency contact
- `PUT /api/v1/emergency-contacts/{id}` - Update emergency contact
- `DELETE /api/v1/emergency-contacts/{id}` - Delete emergency contact

### Notifications
- `GET /api/v1/notifications/` - List notifications
- `PUT /api/v1/notifications/{id}/read` - Mark as read
- `PUT /api/v1/notifications/read-all` - Mark all as read

### Admin (Requires ADMIN role)
- `GET /api/v1/admin/users` - List all users
- `GET /api/v1/admin/users/{id}/activity` - Get user activity
- `GET /api/v1/admin/missed-checkins` - Get missed check-ins
- `POST /api/v1/admin/users/{id}/suspend` - Suspend user
- `POST /api/v1/admin/users/{id}/activate` - Activate user
- `POST /api/v1/admin/users/{id}/escalate` - Manual escalation

### System
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics

## Default Admin Account

```
Email: admin@socialcare.com
Password: admin123
```

**PENTING**: Ganti password admin setelah deployment!

## Monitoring & Observability

### Health Check
```bash
curl http://localhost:8000/health
```

### Metrics
```bash
curl http://localhost:8000/metrics
```

## Rule-Based Monitoring

Sistem menggunakan aturan berbasis waktu untuk monitoring:

1. **NORMAL**: User sudah check-in hari ini
2. **LATE**: User belum check-in > 6 jam dari waktu preferred
3. **MISSED**: User tidak check-in >= 2 hari

### Escalation Flow

1. **Delay > 6 jam**: Kirim reminder ke user
2. **Missed 1 hari**: Kirim warning ke user
3. **Missed >= 2 hari**: Kirim emergency notification + notify emergency contacts

## Security Features

- Password hashing dengan bcrypt
- JWT token authentication
- Refresh token mechanism
- Rate limiting (Redis-based)
- CORS configuration
- Role-based access control
- Audit logging untuk semua critical events

## Testing

Gunakan Postman atau curl untuk testing:

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "full_name": "John Doe",
    "is_living_alone": true
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password123"

# Check-in (dengan token)
curl -X POST http://localhost:8000/api/v1/checkins/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "OK",
    "note": "Feeling great today!"
  }'
```

## Troubleshooting

### Database Connection Error
- Pastikan PostgreSQL running
- Cek DATABASE_URL di .env
- Pastikan database sudah dibuat

### Redis Connection Error
- Pastikan Redis running
- Cek REDIS_URL di .env

### Rate Limit Error
- Tunggu 1 menit
- Atau tingkatkan RATE_LIMIT_PER_MINUTE di .env

## Support

Untuk pertanyaan atau issue, silakan buat issue di repository atau hubungi tim development.

## License

Proprietary - All rights reserved