import os
from jobfeed.feed import load, search, fresher_feed

JOBS = load(os.path.join(os.path.dirname(__file__), "..", "data", "jobs.json"))

def test_search_defaults_to_freshers_newest_first():
    r = search(JOBS)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert len(r) == len(fresher_feed(JOBS))

def test_city_filter_handles_aliases_and_case():
    assert {j["city"] for j in search(JOBS, city="bangalore")} == {"Bengaluru"}
    assert {j["city"] for j in search(JOBS, city="PUNE")} == {"Pune"}

def test_role_filter_is_case_insensitive():
    r = search(JOBS, role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() for j in r)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_combined_and_empty():
    r = search(JOBS, city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" for j in r)
    assert search(JOBS, city="Atlantis") == []