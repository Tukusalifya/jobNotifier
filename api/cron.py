"""Vercel cron endpoint for running the job notifier."""
import os
import hmac

from src.main import main


def handler(request):
    if request.method != "GET":
        return ("Method not allowed", 405, {"Allow": "GET"})

    expected = os.getenv("CRON_SECRET", "")
    supplied = request.headers.get("authorization", "")
    if not expected or not hmac.compare_digest(supplied, f"Bearer {expected}"):
        return ("Unauthorized", 401)

    try:
        main()
    except Exception:
        return ("Job notifier run failed", 500)
    return ("Job notifier run completed", 200)
