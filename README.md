# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it as a JSON API (Backend track).

## Run the tests
```
pip install -r requirements.txt
pytest -q
```
Expected: `8 passed`.

## Run the API (local only, not deployed)
```
python app.py
```
Then open:
- `http://127.0.0.1:5000/jobs` : fresher feed, newest first
- `http://127.0.0.1:5000/jobs?city=Pune&q=analyst` : filter by city and a word in the title
- `http://127.0.0.1:5000/jobs?fresher_only=false` : include non-fresher posts

Response shape: `{"count": N, "jobs": [...]}`.

## Notes
See `NOTES.md` for what broke, what changed and what was thrown away.