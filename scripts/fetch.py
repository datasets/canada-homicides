#!/usr/bin/env python3
"""Download the three Statistics Canada homicide tables (zipped CSVs, no key) into archive/."""
import datetime
import hashlib
import io
import json
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
TABLES = {
    "35100068": "Number, rate and percentage changes in rates of homicide victims",
    "35100069": "Number of homicide victims, by method used to commit the homicide",
    "35100071": "Number and rate of homicide victims, by Census Metropolitan Areas",
}
ARCHIVE = Path(__file__).resolve().parent.parent / "archive"


def stop(why):
    sys.exit(f"STOP: {why}")


def get(url):
    err = None
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            err = e
        time.sleep(10 * attempt)
    stop(f"{url}: {err}")


ARCHIVE.mkdir(exist_ok=True)
today = datetime.date.today().isoformat()
files = []
for pid, title in TABLES.items():
    url = f"https://www150.statcan.gc.ca/n1/tbl/csv/{pid}-eng.zip"
    body = get(url)
    try:
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            names = set(z.namelist())
            made = max(i.date_time for i in z.infolist())
    except zipfile.BadZipFile:
        stop(f"{url} is not a ZIP; it starts {body[:80]!r}")
    if names != {f"{pid}.csv", f"{pid}_MetaData.csv"}:
        stop(f"{url} holds {sorted(names)}")
    (ARCHIVE / f"{pid}-eng.zip").write_bytes(body)
    files.append({"name": f"{pid}-eng.zip", "title": title, "url": url, "retrieved": today, "madeBySource": "%04d-%02d-%02d" % made[:3],
                  "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    time.sleep(2)
(ARCHIVE / "sources.json").write_text(json.dumps(
    {"retrieved": today, "userAgent": UA, "licence": "https://www.statcan.gc.ca/en/terms-conditions/open-licence", "files": files}, indent=2) + "\n")
print("fetched", ", ".join(f"{f['name']} ({f['bytes']} bytes)" for f in files))
