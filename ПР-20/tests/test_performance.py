import requests
import statistics
import time

BASE = "https://www.demoblaze.com"

REPEAT = 10


def measure(url, n=REPEAT):

    values = []

    for _ in range(n):

        start = time.perf_counter()

        r = requests.get(url)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        values.append(elapsed)

    return {
        "mean": statistics.mean(values),
        "min": min(values),
        "max": max(values),
        "p95": sorted(values)[int(n * 0.95)]
    }


def test_homepage_latency():

    stats = measure(BASE)

    print(stats)

    assert stats["mean"] < 2000


def test_headers():

    r = requests.get(BASE)

    print(r.headers)

    assert r.status_code == 200


def test_endpoint_compare():

    urls = [
        "/",
        "/config.json"
    ]

    for url in urls:

        try:
            print(url, measure(BASE + url, 5))
        except Exception as e:
            print(e)