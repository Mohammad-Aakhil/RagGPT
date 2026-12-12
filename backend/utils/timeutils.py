from datetime import datetime, timezone


def iso_utc(value: datetime) -> str:
    """ISO-8601 with an explicit UTC offset.

    SQLite does not store time zones, so datetimes read back are naive even though they were
    written in UTC. Without the offset, browsers parse them as *local* time.
    """
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()
