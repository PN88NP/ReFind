from functools import lru_cache

from supabase import Client, create_client

from app.core.config import settings


@lru_cache(maxsize=1)
def get_database() -> Client:

    if not settings.SUPABASE_URL:
        raise RuntimeError("SUPABASE_URL is missing")

    if not settings.SUPABASE_SECRET_KEY:
        raise RuntimeError("SUPABASE_SECRET_KEY is missing")

    return create_client(settings.SUPABASE_URL, settings.SUPABASE_SECRET_KEY)


def get_auth_client() -> Client:

    if not settings.SUPABASE_PUBLISHABLE_KEY:
        raise RuntimeError("SUPABASE_PUBLISHABLE_KEY is missing")

    return create_client(settings.SUPABASE_URL, settings.SUPABASE_PUBLISHABLE_KEY)
