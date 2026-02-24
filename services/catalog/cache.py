from typing import Optional
import json
import os
try:
    import redis.asyncio as redis
except Exception:
    redis = None

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")
CACHE_TTL = int(os.environ.get("CACHE_TTL_SECONDS", "90"))

_redis_client: Optional[redis.Redis] = None

def _ensure_client():
    global _redis_client
    if _redis_client is None and redis is not None:
        _redis_client = redis.from_url(REDIS_URL)
    return _redis_client

async def get(key: str):
    client = _ensure_client()
    if client is None:
        return None
    val = await client.get(key)
    if not val:
        return None
    try:
        return json.loads(val)
    except Exception:
        return None

async def set(key: str, value, ttl: int = CACHE_TTL):
    client = _ensure_client()
    if client is None:
        return
    await client.set(key, json.dumps(value, default=str), ex=ttl)

def make_key(criteria: dict) -> str:
    # deterministic key: join sorted items
    parts = []
    for k in sorted(criteria.keys()):
        parts.append(f"{k}={criteria[k]}")
    return "search:" + "|".join(parts)
