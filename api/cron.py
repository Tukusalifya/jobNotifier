
"""Vercel cron endpoint for running the job notifier."""

import os
import hmac
import logging
from http.server import BaseHTTPRequestHandler

from src.main import main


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
