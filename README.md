# PulseAttend — Smart Attendance Dashboard

A local-first attendance management prototype built with Flask, SQLite and OpenCV. PulseAttend combines a clean dashboard with student registration, manual attendance, daily statistics and optional webcam-based face recognition. Experimental voice modules are included for learning and evaluation.

## Features
- Student registration and attendance records
- Daily attendance totals and percentage
- Manual attendance with duplicate protection
- Optional OpenCV face enrollment and recognition
- SQLite database; no external database server required
- Flask JSON API and browser dashboard

## Quick start

Python 3.10–3.12 is recommended.

```bash
git clone https://github.com/alankridhan/PulseAttend.git
cd PulseAttend
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then start the application:

```bash
python -m database.db
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health status |
| GET/POST | `/api/students` | List or register students |
| GET/POST | `/api/attendance` | View or mark attendance |
| GET | `/api/dashboard-stats` | Daily summary |
| GET | `/video_feed` | Webcam stream |

## Privacy and limitations
This is an educational prototype, not a production biometric identity system. Face recognition can make mistakes and the voice similarity module is experimental; neither should be used as the sole basis for consequential decisions. Obtain informed consent before collecting biometric samples, offer a non-biometric alternative, and comply with applicable privacy and education laws. Keep `.env`, databases and biometric samples out of version control.

## Tests
```bash
python -m unittest discover -s tests -v
```

See [ATTRIBUTION.md](ATTRIBUTION.md) for project attribution and source notes. Contributions and issue reports are welcome.
