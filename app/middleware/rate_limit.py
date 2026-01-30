from fastapi import Request, HTTPException, status
from app.db.redis_client import get_redis
from app.core.config import settings
import time


async def rate_limit_middleware(request: Request, call_next):
    redis = get_redis()
    
    # Get client IP
    client_ip = request.client.host
    
    # Create rate limit key
    current_minute = int(time.time() / 60)
    rate_limit_key = f"rate_limit:{client_ip}:{current_minute}"
    
    # Get current count
    current_count = redis.get(rate_limit_key)
    
    if current_count and int(current_count) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )
    
    # Increment counter
    pipe = redis.pipeline()
    pipe.incr(rate_limit_key)
    pipe.expire(rate_limit_key, 60)
    pipe.execute()
    
    response = await call_next(request)
    return response