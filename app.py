"""GET /jobs?city=Pune&q=analyst[&fresher_only=false]  ->  JSON, newest first."""
import os
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "jobs.json")
JOBS = load(DATA)

@app.get("/")
def index():
    return jsonify(message="Job feed API. Try /jobs?city=Pune&q=analyst")

@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
    results = search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q"),
                     fresher_only=fresher_only)
    return jsonify(count=len(results), jobs=results)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))