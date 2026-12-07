from pathlib import Path

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
JOBS_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


@app.get("/")
def welcome():
    return jsonify(
        message="Welcome to the EventBeep Job Feed API.",
        endpoints={
            "GET /": "View API information.",
            "GET /jobs": "List fresher jobs. Filter by city or search job titles with q.",
        },
        example="/jobs?city=Pune&q=analyst",
    )


@app.get("/jobs")
def get_jobs():
    jobs = search(
        load(JOBS_PATH),
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
    )
    return jsonify(jobs)
