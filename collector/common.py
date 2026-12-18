import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

REPO_ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = "bigdata-datacollector-MWMZ"


def load_env():
    env = REPO_ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def data_dir():
    path = Path(os.environ.get("DATA_DIR") or Path.home() / "bigdata-data")
    path.mkdir(parents=True, exist_ok=True)
    return path


def now_utc():
    return datetime.now(timezone.utc)


def iso(ts):
    return ts.isoformat(timespec="seconds").replace("+00:00", "Z")


def append_jsonl(path, record, compress=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False) + "\n"
    opener = gzip.open if compress else open
    with opener(path, "at", encoding="utf-8") as f:
        f.write(line)
