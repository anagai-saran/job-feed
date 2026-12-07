from app import app
from jobfeed.feed import dedupe, fresher_feed, load, search

client = app.test_client()


def test_fresher_feed_on_dataset():
    jobs = load("data/jobs.json")
    feed = fresher_feed(jobs)
    assert len(feed) > 0
    assert all(j["city"] not in {"bangalore", "Gurgaon", "Delhi", "Navi Mumbai", "PUNE"} for j in feed)


def test_dedupe_handles_url_tracking_params_and_missing_url():
    a = {"company": "Acme", "title": "Dev", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme", "title": "Developer", "city": "Pune", "url": "https://x/1?utm_source=feed&ref=x"}
    c = {"company": "Beta", "title": "Analyst", "city": "Mumbai"}
    d = {"company": "Beta", "title": "ANALYST", "city": "Navi Mumbai"}
    assert len(dedupe([a, b, c, d])) == 2


def test_search_filters_and_sorts_newest_first():
    sample = [
        {"id": "1", "company": "A", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "https://x/1"},
        {"id": "2", "company": "B", "title": "Senior Data Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-20", "url": "https://x/2"},
        {"id": "3", "company": "C", "title": "Business Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-15", "url": "https://x/3"},
        {"id": "4", "company": "D", "title": "Data Analyst", "city": "bangalore", "experience": "1-3 years", "posted_on": "2026-11-25", "url": "https://x/4"},
    ]
    pune_analysts = search(sample, city="pune", role_contains="analyst")
    assert [j["id"] for j in pune_analysts] == ["3", "1"]
    assert all(j["city"] == "Pune" for j in pune_analysts)

    all_pune_analysts = search(sample, city="Pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in all_pune_analysts] == ["2", "3", "1"]

    blr = search(sample, city="Bengaluru")
    assert [j["id"] for j in blr] == ["4"]
    assert blr[0]["city"] == "Bengaluru"


def test_api_get_jobs_pune_analyst():
    resp = client.get("/jobs?city=Pune&q=analyst")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert all(j["city"] == "Pune" for j in data)
    assert all("analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)


def test_api_get_jobs_city_alias_and_fresher_flag():
    fresher_resp = client.get("/jobs?city=bangalore")
    all_resp = client.get("/jobs?city=bangalore&fresher_only=false")
    assert fresher_resp.status_code == 200
    assert all_resp.status_code == 200
    fresher_jobs = fresher_resp.get_json()
    all_jobs = all_resp.get_json()
    assert len(all_jobs) > len(fresher_jobs) > 0
    assert all(j["city"] == "Bengaluru" for j in all_jobs)


def test_frontend_and_health_routes():
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.get_json() == {"status": "ok"}

    index_resp = client.get("/")
    assert index_resp.status_code == 200
    assert b"Pehla Kadam" in index_resp.data

    data_resp = client.get("/data/jobs.json")
    assert data_resp.status_code == 200
    assert len(data_resp.get_json()) == 325
