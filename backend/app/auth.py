import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import APP_ACCESS_KEY


security = HTTPBearer(auto_error=False)


def verify_access_key(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
):
    if credentials is None or not secrets.compare_digest(
        credentials.credentials.encode("utf-8"),
        APP_ACCESS_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing access key",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return True
