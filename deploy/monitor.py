"""Measure the public route throughout a stop-first replacement."""
import csv
import time
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone


class Monitor:
    interval = 0.5
    timeout = 0.4

    def __init__(self, url, file):
        self.url, self.file = url, file
        self.rows = []
        self.stop = threading.Event()

    def run(self):
        tick = time.monotonic()
        with self.file.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["utc", "start_s", "status", "duration_ms"])
            while not self.stop.is_set():
                start = time.monotonic()
                now = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                try:
                    with urllib.request.urlopen(self.url, timeout=self.timeout) as r:
                        r.read()
                        status = r.status
                except urllib.error.HTTPError as e:
                    status = e.code
                    e.close()
                except (OSError, TimeoutError) as e:
                    status = type(getattr(e, "reason", e)).__name__
                elapsed = (time.monotonic() - start) * 1000
                row = (now, round(start - self.start, 3), status, round(elapsed, 2))
                writer.writerow(row)
                f.flush()
                self.rows.append(row)
                tick = max(tick + self.interval, time.monotonic())
                self.stop.wait(tick - time.monotonic())

    def __enter__(self):
        self.start = time.monotonic()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        time.sleep(self.interval * 2)
        return self

    def __exit__(self, *args):
        time.sleep(self.interval * 3)
        self.stop.set()
        self.thread.join()
        failed = [row for row in self.rows if row[2] != 200]
        total = len(self.rows)
        print(f"2 req/s timeout={self.timeout}s total={total} failures={len(failed)} "
              f"({100*len(failed)/max(1,total):.2f}%) sampled={time.monotonic()-self.start:.2f}s")
        start = None
        duration = 0
        for now, t, status, _ in self.rows:
            if status != 200 and start is None:
                start = (now, t)
            if status == 200 and start is not None:
                duration += t - start[1]
                print(f"First failure {start[0]}, next success {now}, gap={t-start[1]:.3f}s")
                start = None
        print("Unfinished outage" if start else f"Estimated downtime {duration:.3f}s")
