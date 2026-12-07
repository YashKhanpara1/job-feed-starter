"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    # BUG 2 (fixed): the alias lookup was case-sensitive ("Bangalore" missed the "bangalore" key),
    # so the same city appeared under different names. Now whitespace is collapsed and the
    # lookup uses lowercase.
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # BUG 1 (fixed): this used nums[-1] (the LAST number), so "0-2 yrs" -> 2 and "1-3 years" -> 3,
    # and those fresher posts were rejected by is_fresher(). A range's minimum is what we want.
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _norm_text(s):
    return " ".join(s.split()).casefold()

def _clean_url(url):
    # ignore ?utm_... tracking params and #fragments
    p = urlsplit((url or "").strip())
    return (p.netloc + p.path).lower().rstrip("/")

def dedupe(jobs):
    # BUG 3 (fixed): the key was (company, title, city) compared exactly, so "Data Analyst" vs
    # "DATA ANALYST" or "Pune" vs "pune" were kept as two posts, and tracking-param URLs
    # (?utm_source=feed) were never recognised as repeats. Now the key is normalised.
    # Judgement call: the cleaned URL is also in the key so different postings by the same
    # company/title/city (e.g. a Fresher and a 5+ yrs role) are not merged. See NOTES.md.
    """Remove the same post listed twice (same company + title + city + url, ignoring
    case and tracking params). Different postings by one company stay separate."""
    seen, out = set(), []
    for j in jobs:
        k = (_norm_text(j["company"]), _norm_text(j["title"]), _norm_text(normalize_city(j["city"])), _clean_url(j.get("url")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and/or a word in the title. Newest first (by posted_on).

    city           -- matched after normalising, so "bangalore" finds "Bengaluru" posts
    role_contains  -- case-insensitive substring of the job title
    fresher_only   -- True (default) keeps only posts that accept 0-1 years
    """
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        q = role_contains.strip().casefold()
        out = [j for j in out if q in j["title"].casefold()]
    return sorted(out, key=lambda j: j.get("posted_on", ""), reverse=True)