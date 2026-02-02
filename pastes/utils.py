import os
from django.utils import timezone
from datetime import datetime

def get_now(request):
    if os.getenv("TEST_MODE") == "1":
        ms = request.headers.get("x-test-now-ms")
        if ms:
            return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc)
    return timezone.now()
