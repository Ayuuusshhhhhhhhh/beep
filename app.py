from pathlib import Path

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
JOBS_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs():
    jobs = search(
        load(JOBS_PATH),
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
    )
    return jsonify(jobs)
