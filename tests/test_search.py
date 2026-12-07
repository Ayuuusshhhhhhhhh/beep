from copy import deepcopy
import json

import pytest

import app
from jobfeed.feed import dedupe, fresher_feed, min_years, search


def job(job_id, *, company="Acme", title="Data Analyst", city="Mumbai",
        experience="Fresher", posted_on="2026-11-01"):
    return {
        "id": job_id,
        "company": company,
        "title": title,
        "city": city,
        "experience": experience,
        "posted_on": posted_on,
        "url": f"https://jobs.example/{job_id}",
    }


def test_ineligible_duplicate_cannot_hide_first_eligible_listing():
    senior = job("senior", experience="3-5 years")
    junior = job("junior", experience="0-1 years")
    repost = job("repost", city="Navi Mumbai", posted_on="2026-11-30")

    assert fresher_feed([senior, junior]) == [junior]
    assert fresher_feed([senior, junior, repost]) == [junior]
    assert search([senior, junior, repost], fresher_only=False) == [senior]


def test_duplicate_identity_uses_canonical_city_but_preserves_first_record():
    first = job("first", city="navi MUMBAI")
    duplicate = job("second", company=" ACME ", title="data ANALYST ", city="Mumbai")
    other_city = job("third", city="Pune")
    assert dedupe([first, duplicate, other_city]) == [first, other_city]


@pytest.mark.parametrize(("experience", "expected"), [
    ("10 or 2 years", 2), ("Internship", 0), ("Freshers welcome", 0), ("Unspecified", None),
])
def test_minimum_experience(experience, expected):
    assert min_years(experience) == expected


def test_city_and_title_filters_combine_without_changing_input():
    rows = [
        job("match", city="BANGALORE"),
        job("wrong city", city="Pune"),
        job("wrong role", city="Bengaluru", title="Developer", company="Analyst Inc"),
    ]
    original = deepcopy(rows)
    expected = [dict(rows[0], city="Bengaluru")]
    assert search(rows, city=" bengaluru ", role_contains=" ANA ") == expected
    assert search(rows, city=" Bangalore ", role_contains="analyst") == expected
    assert rows == original


def test_blank_filters_and_stable_newest_first_order():
    older = job("older")
    newer = job("newer", company="Beta", posted_on="2026-11-20")
    tied = job("tied", company="Delta", posted_on="2026-11-20")
    unknown = job("unknown", company="Gamma", experience="Unspecified")
    rows = [older, newer, tied, unknown]
    assert search(rows, city=" ", role_contains=" ") == [newer, tied, older]
    assert search(rows, fresher_only=False) == [newer, tied, older, unknown]
    assert search(rows, city="Delhi") == []
    assert search([]) == []


def test_http_route_returns_filtered_json(tmp_path, monkeypatch):
    match = job("match", city=" gurgaon ")
    rows = [match, job("wrong city"), job("wrong title", city="Gurugram", title="Engineer")]
    data_file = tmp_path / "jobs.json"
    data_file.write_text(json.dumps(rows), encoding="utf-8")
    monkeypatch.setattr(app, "JOBS_PATH", data_file)
    client = app.app.test_client()

    response = client.get("/jobs", query_string={"city": "GURUGRAM", "q": "aNa"})
    assert response.status_code == 200
    assert response.mimetype == "application/json"
    assert response.get_json() == [dict(match, city="Gurugram")]
    empty = client.get("/jobs?q=missing")
    assert empty.status_code == 200
    assert empty.get_json() == []


def test_root_describes_the_api_and_links_to_a_working_search():
    client = app.app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.is_json
    info = response.get_json()
    assert "Welcome" in info["message"]
    assert {"GET /", "GET /jobs"} <= info["endpoints"].keys()
    assert info["example"] == "/jobs?city=Pune&q=analyst"
    example = client.get(info["example"])
    assert example.status_code == 200
    assert isinstance(example.get_json(), list)
