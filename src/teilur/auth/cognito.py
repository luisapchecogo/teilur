"""AWS Cognito JWT validation for FastAPI."""

import os
from functools import lru_cache

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwk, jwt

security = HTTPBearer()

_COGNITO_REGION = os.environ.get("AWS_REGION", "us-east-1")
_COGNITO_POOL_ID = os.environ.get("COGNITO_USER_POOL_ID", "")
_COGNITO_CLIENT_ID = os.environ.get("COGNITO_APP_CLIENT_ID", "")


def _issuer_url() -> str:
    return f"https://cognito-idp.{_COGNITO_REGION}.amazonaws.com/{_COGNITO_POOL_ID}"


@lru_cache(maxsize=1)
def _get_jwks() -> dict:
    """Fetch and cache JWKS from Cognito."""
    jwks_url = f"{_issuer_url()}/.well-known/jwks.json"
    response = httpx.get(jwks_url, timeout=10)
    response.raise_for_status()
    return response.json()


def _get_signing_key(token: str) -> dict:
    """Find the correct signing key for the token."""
    headers = jwt.get_unverified_headers(token)
    kid = headers.get("kid")

    jwks = _get_jwks()
    for key in jwks.get("keys", []):
        if key["kid"] == kid:
            return jwk.construct(key).to_dict()

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unable to find matching signing key",
    )


def validate_token(token: str) -> dict:
    """Validate a Cognito JWT and return decoded claims."""
    try:
        _get_signing_key(token)

        claims = jwt.decode(
            token,
            _get_jwks(),
            algorithms=["RS256"],
            audience=_COGNITO_CLIENT_ID,
            issuer=_issuer_url(),
            options={"verify_at_hash": False},
        )

        if claims.get("token_use") not in ("id", "access"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token_use",
            )

        return claims

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {e}",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """FastAPI dependency that validates the Bearer token and returns user claims."""
    return validate_token(credentials.credentials)
