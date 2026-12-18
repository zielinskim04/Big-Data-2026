"""Pomiary ze stacji synoptycznej IMGW Warszawa.

IMGW odświeża dane co godzinę; skrypt sprawdza co 10 minut i zapisuje tylko nowy pomiar.
Zapis: DATA_DIR/raw/imgw/date=RRRR-MM-DD.jsonl (data pobrania w UTC)
Uruchomienie: python collector/collect_weather.py   (--once: jedno pobranie)
"""
import json
import sys
import time
import urllib.request

from common import USER_AGENT, append_jsonl, data_dir, iso, load_env, now_utc

URL = "https://danepubliczne.imgw.pl/api/data/synop/station/warszawa"
INTERVAL_S = 10 * 60


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main():
    load_env()
    out = data_dir()
    print(f"Zapis do {out}. Zatrzymanie: Ctrl+C")
    last_obs = None
    while True:
        ts = now_utc()
        try:
            status, data = fetch()
            obs = f"{data['data_pomiaru']} {data['godzina_pomiaru']}:00"
            if obs != last_obs:
                record = {"ingest_ts": iso(ts), "http_status": status, "response": data}
                append_jsonl(out / "raw/imgw" / f"date={ts:%Y-%m-%d}.jsonl", record)
                print(f"{iso(ts)} nowy pomiar {obs}: {data['temperatura']} °C")
                last_obs = obs
        except Exception as e:  # brak sieci, timeout, nieoczekiwana odpowiedź
            print(f"{iso(ts)} błąd {type(e).__name__}: {e}")
        if "--once" in sys.argv:
            break
        time.sleep(INTERVAL_S)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Zatrzymano.")
