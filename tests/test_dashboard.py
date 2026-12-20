import unittest
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.database import get_db
from app.main import app
from app.services.freshness_service import connection, freshness


class TestDashboard(unittest.TestCase):
    def test_time_limits(self):
        now = datetime.now(timezone.utc)
        self.assertEqual(connection(None, now), "WAIT")
        self.assertEqual(connection(now - timedelta(seconds=90), now), "ON")
        self.assertEqual(connection(now - timedelta(seconds=300), now), "LATE")
        self.assertEqual(connection(now - timedelta(seconds=301), now), "OFF")
        self.assertEqual(freshness(None, now, 60), "WAIT")
        self.assertEqual(freshness(now - timedelta(seconds=60), now, 60), "FRESH")
        self.assertEqual(freshness(now - timedelta(seconds=61), now, 60), "OLD")

    def test_database_unavailable(self):
        class OfflineDatabase:
            async def execute(self, query, params):
                raise ConnectionError()

        app.dependency_overrides[get_db] = OfflineDatabase
        self.addCleanup(app.dependency_overrides.pop, get_db)
        response = TestClient(app).get("/api/v1/dashboard")
        self.assertEqual(response.status_code, 503)

    def test_machine_without_reports(self):
        from app.services.dashboard_service import build_machines

        row = {
            "id": 1, "hostname": "debian", "last_seen": None,
            "config": {"check_id": "ssh", "target": "ssh.service"},
            "type": "systemd", "timestamp": None, "status": None, "comment": None,
        }
        machines = build_machines([row], datetime.now(timezone.utc))
        self.assertEqual(machines[0].connection, "WAIT")
        self.assertIsNone(machines[0].checks[0].status)
        self.assertEqual(machines[0].checks[0].freshness, "WAIT")
