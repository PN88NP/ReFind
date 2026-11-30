from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.database import get_auth_client, get_database

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        client = get_auth_client()

        response = client.auth.get_user(credentials.credentials)

        if response.user is None:
            raise ValueError("Invalid user")

        user = response.user

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.email_confirmed_at:
        raise HTTPException(status_code=403, detail="Email verification required")

    return user


def require_admin(user=Depends(get_current_user)):

    database = get_database()

    response = (
        database.table("user_roles")
        .select("role")
        .eq("user_id", str(user.id))
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=403, detail="Access denied")

    if response.data[0]["role"] != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")

    return user
