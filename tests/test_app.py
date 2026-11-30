import os
import tempfile
import unittest

from app import app
from database.db import init_db

class PulseAttendTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        os.environ["PULSEATTEND_DATABASE"] = os.path.join(self.temp_dir.name, "test.sqlite3")
        app.config.update(TESTING=True)
        init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()
        os.environ.pop("PULSEATTEND_DATABASE", None)

    def register(self, roll="A001"):
        return self.client.post("/api/students", json={
            "name": "Test Student", "roll_number": roll, "email": "test@example.com"
        })

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_register_student(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["roll_number"], "A001")

    def test_duplicate_roll_number_rejected(self):
        self.register()
        response = self.register()
        self.assertEqual(response.status_code, 409)

    def test_attendance_requires_registered_student(self):
        response = self.client.post("/api/attendance", json={"roll_number": "missing"})
        self.assertEqual(response.status_code, 404)

    def test_duplicate_attendance_rejected(self):
        self.register()
        first = self.client.post("/api/attendance", json={"roll_number": "A001"})
        second = self.client.post("/api/attendance", json={"roll_number": "A001"})
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)

    def test_invalid_status_rejected(self):
        self.register()
        response = self.client.post("/api/attendance", json={
            "roll_number": "A001", "status": "unknown"
        })
        self.assertEqual(response.status_code, 400)

    def test_dashboard_stats(self):
        self.register()
        self.client.post("/api/attendance", json={"roll_number": "A001"})
        response = self.client.get("/api/dashboard-stats")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["total_students"], 1)
        self.assertEqual(response.json["marked_today"], 1)

if __name__ == "__main__":
    unittest.main()
