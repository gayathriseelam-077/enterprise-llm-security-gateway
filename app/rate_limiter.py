import time
from fastapi import HTTPException

request_history = {}

MAX_REQUESTS = 3
TIME_WINDOW = 60


def check_rate_limit(api_key: str):
    current_time = time.time()

    if api_key not in request_history:
        request_history[api_key] = []

    # Keep only requests from the last 60 seconds
    request_history[api_key] = [
        timestamp
        for timestamp in request_history[api_key]
        if current_time - timestamp < TIME_WINDOW
    ]

    print("Current Requests:", len(request_history[api_key]))

    if len(request_history[api_key]) >= MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )

    # Add the current request
    request_history[api_key].append(current_time)

    print(request_history)