from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, search

ROOT_DIR = Path(__file__).resolve().parent
DATA_PATH = ROOT_DIR / "data" / "jobs.json"

app = Flask(__name__)


@app.get("/")
def index():
    """Serve the mobile-first frontend page."""
    return send_from_directory(ROOT_DIR, "index.html")


@app.get("/data/<path:filename>")
def data_file(filename):
    """Serve static data files so the frontend also works identically in static mode."""
    return send_from_directory(ROOT_DIR / "data", filename)


@app.get("/health")
def health():
    """Simple healthcheck endpoint."""
    return jsonify({"status": "ok"})


@app.get("/jobs")
def get_jobs():
    """Return filtered jobs as JSON sorted newest first."""
    city = request.args.get("city")
    q = request.args.get("q")
    fresher_raw = request.args.get("fresher_only", "true").strip().lower()
    fresher_only = fresher_raw not in {"false", "0", "no"}

    jobs = load(str(DATA_PATH))
    results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
    return jsonify(results)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
