"""Rozkład jazdy GTFS (WarsawGTFS), zapis tylko przy zmianie pliku.

Co 6 godzin sprawdza nagłówek ETag; przy zmianie pobiera archiwum (ok. 100 MB)
i porównuje skrót SHA-256 z ostatnią zapisaną wersją.
Zapis: DATA_DIR/raw/gtfs/warsaw_RRRRMMDDTHHMMSSZ_<skrót>.zip
Uruchomienie: python collector/collect_gtfs.py   (--once: jedno sprawdzenie)
"""
import hashlib
import sys
import time
import urllib.request

from common import USER_AGENT, data_dir, iso, load_env, now_utc

URL = "https://mkuran.pl/gtfs/warsaw.zip"
INTERVAL_S = 6 * 60 * 60


def get_etag():
    req = urllib.request.Request(URL, method="HEAD", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.headers.get("ETag")


def download():
    req = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def main():
    load_env()
    out = data_dir() / "raw/gtfs"
    out.mkdir(parents=True, exist_ok=True)
    print(f"Zapis do {out}. Stop - Ctrl+C")
    last_etag = None
    while True:
        ts = now_utc()
        try:
            etag = get_etag()
            if etag is None or etag != last_etag:
                content = download()
                digest = hashlib.sha256(content).hexdigest()[:12]
                if list(out.glob(f"warsaw_*_{digest}.zip")):
                    print(f"{iso(ts)} rozkład bez zmian ({digest})")
                else:
                    path = out / f"warsaw_{ts:%Y%m%dT%H%M%SZ}_{digest}.zip"
                    tmp = path.with_suffix(".tmp")
                    tmp.write_bytes(content)
                    tmp.replace(path)
                    print(f"{iso(ts)} nowa wersja rozkładu: {path.name} ({len(content) / 1e6:.0f} MB)")
                last_etag = etag
            else:
                print(f"{iso(ts)} rozkład bez zmian (ETag)")
        except Exception as e:  # brak sieci albo timeout
            print(f"{iso(ts)} błąd {type(e).__name__}: {e}")
        if "--once" in sys.argv:
            break
        time.sleep(INTERVAL_S)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Zatrzymano.")
