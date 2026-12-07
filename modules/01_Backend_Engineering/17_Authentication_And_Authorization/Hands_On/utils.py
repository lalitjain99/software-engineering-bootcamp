from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_claims(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if not credentials or not credentials.scheme == "Bearer":
        raise HTTPException(
            status_code=401,
            detail="Missing Bearer token"
        )
    token = credentials.credentials
    token = token.strip()
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )
    
    validated_claims = decode_access_token(token)
    if validated_claims is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token",
            )
    return validated_claims