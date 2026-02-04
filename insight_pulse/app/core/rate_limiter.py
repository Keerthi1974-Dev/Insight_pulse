from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import HTTPException

RATE_LIMIT = 100   # requests
WINDOW = timedelta(minutes=1)

request_counts = defaultdict(list)


def rate_limit(project_id: str):
    now = datetime.utcnow()
    window_start = now - WINDOW

    # Keep only recent timestamps
    request_counts[project_id] = [
        ts for ts in request_counts[project_id] if ts > window_start
    ]

    if len(request_counts[project_id]) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later."
        )

    request_counts[project_id].append(now)
