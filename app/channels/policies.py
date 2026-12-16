from ..servers.service import require_owner


def require_publisher(db, channel, uid):
    if channel.kind == "announcement":
        require_owner(db, channel.server_id, uid)