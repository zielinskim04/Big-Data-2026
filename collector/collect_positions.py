"""Pozycje autobusów i tramwajów z API UM Warszawa, co 15 sekund.

Zapis: DATA_DIR/raw/ztm_positions/date=RRRR-MM-DD/hour=GG.jsonl.gz (czas UTC)
Błędne odpowiedzi: DATA_DIR/dlq/ztm_positions/date=RRRR-MM-DD.jsonl
Uruchomienie: python collector/collect_positions.py   (--once: jedno pobranie)
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from common import USER_AGENT, append_jsonl, data_dir, iso, load_env, now_utc

URL = "https://api.um.warszawa.pl/api/action/busestrams_get/"
RESOURCE_ID = "f2e5503e-927d-4ad3-9500-4ab9e55deb59"
TYPES = {1: "bus", 2: "tram"}
INTERVAL_S = 15


def fetch(api_key, type_code):
    query = urllib.parse.urlencode({"resource_id": RESOURCE_ID, "apikey": api_key, "type": type_code})
    req = urllib.request.Request(URL + "?" + query, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def poll(api_key, out):
    for type_code, vehicle_type in TYPES.items():
        ts = now_utc()
        record = {"ingest_ts": iso(ts), "vehicle_type": vehicle_type}
        try:
            status, data = fetch(api_key, type_code)
        except Exception as e:  # brak sieci, timeout, odpowiedź nie-JSON
            print(f"{iso(ts)} {vehicle_type}: błąd {type(e).__name__}: {e}")
            continue
        record.update(http_status=status, response=data)
        if isinstance(data, dict) and isinstance(data.get("result"), list):
            path = out / "raw/ztm_positions" / f"date={ts:%Y-%m-%d}" / f"hour={ts:%H}.jsonl.gz"
            append_jsonl(path, record, compress=True)
            print(f"{iso(ts)} {vehicle_type}: {len(data['result'])} pojazdów")
        else:
            # API przy błędzie zwraca HTTP 200 z {"result": "false", "error": "..."}
            append_jsonl(out / "dlq/ztm_positions" / f"date={ts:%Y-%m-%d}.jsonl", record)
            error = data.get("error") or data.get("result") if isinstance(data, dict) else data
            print(f"{iso(ts)} {vehicle_type}: błąd API: {error}")


def main():
    load_env()
    api_key = os.environ.get("UM_API_KEY", "")
    if not api_key or "<" in api_key:
        sys.exit("Ustaw UM_API_KEY w pliku .env")
    out = data_dir()
    print(f"Zapis do {out}. Zatrzymanie: Ctrl+C")
    while True:
        start = time.monotonic()
        poll(api_key, out)
        if "--once" in sys.argv:
            break
        time.sleep(max(0, INTERVAL_S - (time.monotonic() - start)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Zatrzymano.")
