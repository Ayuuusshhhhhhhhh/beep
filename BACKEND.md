# Job search API

## Local setup

Run these PowerShell commands from the directory containing `app.py`. The example uses uv to create a Python 3.14 environment on Windows. If Python is already installed, `python -m venv .venv` also works.

```powershell
uv venv --seed --python 3.14 .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m flask --app app run
```

From a second terminal, run `curl.exe "http://127.0.0.1:5000/jobs?city=Pune&q=analyst"`. Flask handles HTTP, Waitress serves the app in production, and pytest is only needed for development. The feed module uses the Python standard library.

## Search behavior

`GET /jobs` returns a JSON array of fresher listings. Supply `city` for an exact canonical-city match and `q` for a case-insensitive substring of the job title. Both filters trim surrounding spaces and apply together. Missing or blank filters accept all values. A query with no matches returns HTTP 200 and `[]`.

Python callers can pass `fresher_only=False` to `jobfeed.feed.search(jobs, city=None, role_contains=None, fresher_only=True)` to include every experience level. The HTTP endpoint always serves the fresher feed. Eligibility uses the minimum stated year count (0 or 1 qualifies). Fresher and internship descriptions qualify, and unrecognized experience is excluded from the fresher feed.

Duplicate identity uses trimmed, case-insensitive company and title plus canonical city. Input order determines the representative. Fresher mode keeps the first eligible listing, and all-experience mode keeps the first listing. The retained record supplies the ID, URL and date. Search sorts these records newest first by the dataset's ISO `posted_on` dates, with stable input order for ties. Returned records display the canonical city and leave the source rows intact.

