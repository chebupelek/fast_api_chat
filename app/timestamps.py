from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso(value):
    return value.replace(
        tzinfo=timezone.utc
    ).isoformat() if value else None