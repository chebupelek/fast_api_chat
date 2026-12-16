import json
from contextlib import suppress

from redis import Redis, RedisError
from redis.backoff import NoBackoff
from redis.retry import Retry

from ..config import backend, redis_host

client = Redis(
    host=redis_host,
    socket_timeout=0.4,
    socket_connect_timeout=0.4,
    retry=Retry(NoBackoff(), 0),
)


def key(sid):
    return f"{backend}:channels:{sid}"


def read(sid):
    with suppress(RedisError, ValueError):
        value = client.get(key(sid))
        if value is not None:
            return json.loads(value)
    return None


def store(sid, rows):
    with suppress(RedisError):
        client.set(key(sid), json.dumps(rows), ex=60)


def invalidate(sid):
    with suppress(RedisError):
        client.delete(key(sid))