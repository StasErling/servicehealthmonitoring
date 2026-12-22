from app.config import settings


def connection(last_seen, now):
    if last_seen is None:
        return "WAIT"

    age = (now - last_seen).total_seconds()
    if age > settings.OFFLINE_TIMEOUT:
        return "OFF"
    if age > settings.AGENT_TIMEOUT:
        return "LATE"
    return "ON"


def freshness(executed_at, now, timeout):
    if executed_at is None:
        return "WAIT"
    if (now - executed_at).total_seconds() > timeout:
        return "OLD"
    return "FRESH"
