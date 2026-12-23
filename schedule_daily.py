"""Optional blocking worker. Run one clean simulated partition at 07:00 Asia/Ho_Chi_Minh."""

import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

from generate import VN


def next_run(now):
    target = now.replace(hour=7, minute=0, second=0, microsecond=0)
    return target if now < target else target + timedelta(days=1)


if __name__ == "__main__":
    while True:
        target = next_run(datetime.now(VN))
        print("Next run", target, flush=True)
        while (delay := (target - datetime.now(VN)).total_seconds()) > 0:
            time.sleep(min(delay, 60))
        day = target.date() - timedelta(days=1)
        for attempt in range(3):
            rc = subprocess.call(
                [
                    sys.executable,
                    str(Path(__file__).with_name("run.py")),
                    "--date",
                    str(day),
                    "--scenario",
                    "clean",
                    *sys.argv[1:],
                ]
            )
            if rc == 0:
                break
            if attempt < 2:
                time.sleep(60)
        if rc:
            print("Failed after three attempts", day, file=sys.stderr, flush=True)
