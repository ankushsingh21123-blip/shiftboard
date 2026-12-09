# ShiftBoard

Full-stack shift scheduler: Flask API + SQLite + single-page frontend. Add staff shifts by day and hour, reject overlapping shifts for the same person, and see a weekly coverage summary (shifts, hours and people per day).

AI-assisted practice project with synthetic data only. Built for a full-stack internship application.

API: `GET /api/health`, `GET/POST /api/shifts`, `DELETE /api/shifts/<id>`.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
