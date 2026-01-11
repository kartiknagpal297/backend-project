from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import settings

bearer_scheme = HTTPBearer(auto_error=False)

def create_access_token(*, client_id: str, expires_minutes: int = 60) -> str:
    """
    Creates a JWT token.
    In real systems, you'd usually issue this from a separate auth service.
    For this project, we generate a dev token for testing.
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": client_id,                          # subject = client_id
        "iat": int(now.timestamp()),               # issued at
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),  # expiry
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

def require_auth(creds: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> str:
    """
    FastAPI dependency that:
    - reads Authorization: Bearer <token>
    - validates JWT signature + expiry
    - returns client_id (from token subject)
    """
    if creds is None or not creds.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
        )

    token = creds.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
        client_id = payload.get("sub")
        if not client_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing subject",
            )
        return client_id
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
