"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    name = city.strip()
    return CITY_ALIASES.get(name.casefold(), name.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    return min((int(n) for n in re.findall(r"\d+", e)), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Keep the first input record for each company, title and canonical city."""
    seen = set()
    unique = []
    for job in jobs:
        key = (
            job["company"].strip().casefold(),
            job["title"].strip().casefold(),
            normalize_city(job["city"]),
        )
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique


def _clean_feed(jobs, fresher_only):
    if fresher_only:
        jobs = (job for job in jobs if is_fresher(job))
    return [dict(job, city=normalize_city(job["city"])) for job in dedupe(jobs)]


def fresher_feed(jobs):
    return _clean_feed(jobs, fresher_only=True)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter by canonical city and title substring, then return newest posts first."""
    target_city = normalize_city(city or "")
    title_fragment = (role_contains or "").strip().casefold()
    matches = (
        job for job in _clean_feed(jobs, fresher_only)
        if (not target_city or job["city"] == target_city)
        and title_fragment in job["title"].casefold()
    )
    return sorted(matches, key=lambda job: job["posted_on"], reverse=True)
