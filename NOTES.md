# Notes

- **What broke:** `normalize_city` checked `CITY_ALIASES` before lowercasing (`"Bangalore"` missed); `min_years` took `nums[-1]` instead of the smallest year (`"0-2 yrs"` returned 2); `dedupe` was case-sensitive and kept `?utm_source=feed` duplicates.
- **What changed:** Fixed all three bugs in `jobfeed/feed.py` (without touching `tests/test_feed.py`), added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest first, built `GET /jobs` in `app.py` (Flask), and added a mobile-first `index.html` frontend with city filter + search box plus `tests/test_search.py`.
- **What I threw away / skipped:** Switched from FastAPI to Flask for synchronous `test_client()` compatibility and zero-config WSGI serving; skipped live cloud deployment and GitHub push here since remote credentials/accounts are outside this local workspace.
