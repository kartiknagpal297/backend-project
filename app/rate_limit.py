import time
from fastapi import Depends, HTTPException, status, Response
from app.redis_client import get_redis
from app.auth import require_auth

def rate_limit(
    response: Response,
    client_id: str = Depends(require_auth),
    limit: int = 100,
    window_seconds: int = 60,
):
    """
    Sliding window counter:
    - Key: rl:{client_id}:{window_start}
    - INCR on each request
    - EXPIRE so Redis cleans it up
    """
    r = get_redis()

    now = int(time.time())
    window_start = now - (now % window_seconds)  # rounds down to start of minute
    key = f"rl:{client_id}:{window_start}"

    # atomic-ish enough for v1:
    count = r.incr(key)
    if count == 1:
        r.expire(key, window_seconds + 2)  # small buffer

    remaining = max(0, limit - count)
    reset_in = (window_start + window_seconds) - now

    # helpful headers 
    response.headers["X-RateLimit-Limit"] = str(limit)
    response.headers["X-RateLimit-Remaining"] = str(remaining)
    response.headers["X-RateLimit-Reset"] = str(reset_in)

    if count > limit:
        response.headers["Retry-After"] = str(reset_in)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded: {limit}/{window_seconds}s",
        )

    return client_id
