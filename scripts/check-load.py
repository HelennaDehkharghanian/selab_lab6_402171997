"""Run the lab's short, local Nginx checks using only the Python standard library."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import time
from urllib.error import HTTPError
from urllib.request import urlopen


def request(delay_ms=0):
    url = f"http://127.0.0.1:{args.port}/api/whoami?delayMs={delay_ms}"
    try:
        with urlopen(url, timeout=10) as response:
            return response.status, json.load(response)["instance"]
    except HTTPError as error:
        error.close()
        return error.code, None


def summarize(results):
    print("HTTP", dict(sorted(Counter(status for status, _ in results).items())))
    print("Instances", dict(sorted(Counter(host for _, host in results if host).items())))


def run(mode):
    if mode == "rate":
        with ThreadPoolExecutor(max_workers=30) as pool:
            results = list(pool.map(request, [0] * 100))
        summarize(results)
        return

    if mode == "balance":
        # Keep one upstream busy while the fast requests arrive.
        with ThreadPoolExecutor(max_workers=1) as pool:
            slow = pool.submit(request, 4000)
            time.sleep(0.3)
            results = paced_requests(18)
            print("Slow request", slow.result())
    else:
        results = paced_requests(15)
    summarize(results)


def paced_requests(count):
    results = []
    for _ in range(count):
        results.append(request())
        time.sleep(0.13)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["rate", "count", "balance"])
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    run(args.mode)
