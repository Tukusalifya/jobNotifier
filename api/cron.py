
"""Vercel cron endpoint for running the job notifier."""

import os
import sys
import hmac
import logging
from pathlib import Path
from http.server import BaseHTTPRequestHandler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        expected = os.getenv("CRON_SECRET", "")
        supplied = self.headers.get("Authorization", "")

        if not expected or not hmac.compare_digest(
            supplied, f"Bearer {expected}"
        ):
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b"Unauthorized")
            return

        try:
            from src.main import main
            main()
        except Exception:
            logging.exception("Job notifier execution failed")

            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Job notifier run failed")
            return

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Job notifier run completed")
