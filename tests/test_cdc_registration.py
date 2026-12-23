"""Unit tests for the Kafka Connect registration/status race."""
import io
import json
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

REGISTER = Path(__file__).resolve().parents[1] / "ops" / "register_debezium.py"


def response(payload, status=200):
    result = io.BytesIO(json.dumps(payload).encode())
    result.status = status
    return result


def plugins():
    return response([{"class": "io.debezium.connector.postgresql.PostgresConnector"}])


class CDCRegistrationTests(unittest.TestCase):
    def run_register(self, replies):
        with (
            patch.dict("os.environ", {"PGUSER": "lab", "PGPASSWORD": "demo-test"}),
            patch("urllib.request.urlopen", side_effect=replies) as request,
            patch("time.sleep"),
            patch("builtins.print"),
        ):
            runpy.run_path(str(REGISTER), run_name="__main__")
        return request.call_count

    def test_status_404_then_running(self):
        replies = [
            plugins(),
            response({}, 201),
            HTTPError("http://connect/status", 404, "Not Found", {}, None),
            response({"connector": {"state": "RUNNING"}, "tasks": [{"state": "RUNNING"}]}),
        ]
        self.assertEqual(self.run_register(replies), 4)

    def test_failed_task_is_not_success(self):
        with self.assertRaisesRegex(RuntimeError, "FAILED"):
            self.run_register([
                plugins(),
                response({}, 201),
                response({"connector": {"state": "RUNNING"}, "tasks": [{"state": "FAILED"}]}),
            ])
