"""Redis checkpointer: saves the graph state after every step, per thread_id (one per call).

Needs Redis Stack running: `docker compose up -d`.

Usage:
    with redis_checkpointer() as cp:
        app = build_graph(cp)
"""

from collections.abc import Iterator
from contextlib import contextmanager

from langgraph.checkpoint.redis import RedisSaver

from assistant_sinistre_auto.config import get_settings


@contextmanager
def redis_checkpointer() -> Iterator[RedisSaver]:
    """Open a Redis checkpointer, create its indexes, and close it on exit."""
    s = get_settings()
    # TTL in minutes; refresh_on_read keeps an active call alive past the TTL.
    ttl = {"default_ttl": s.checkpoint_ttl_minutes, "refresh_on_read": True}
    with RedisSaver.from_conn_string(s.redis_url, ttl=ttl) as cp:
        cp.setup()  # creates the Redis indexes (safe to re-run)
        yield cp
