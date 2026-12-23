#!/usr/bin/env python3
"""Turn the archived Statistics Canada tables into data/*.csv. Stops if a table changes shape or its totals don't add up."""
import csv
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["REF_DATE", "GEO", "DGUID", None, "UOM", "UOM_ID", "SCALAR_FACTOR", "SCALAR_ID", "VECTOR", "COORDINATE",
           "VALUE", "STATUS", "SYMBOL", "TERMINATED", "DECIMALS"]
PROVINCES = {"10": "Newfoundland and Labrador", "11": "Prince Edward Island", "12": "Nova Scotia", "13": "New Brunswick",
             "24": "Quebec", "35": "Ontario", "46": "Manitoba", "47": "Saskatchewan", "48": "Alberta", "59": "British Columbia"}
OLD_NWT = "Northwest Territories including Nunavut"
TERRITORIES = ["Yukon", OLD_NWT, "Northwest Territories", "Nunavut"]
METHODS = {"Shooting": "Shooting", "Stabbing": "Stabbing", "Beating": "Beating", "Strangulation": "Strangulation",
           "Fire (burns or suffocation)": "Fire", "Other methods used": "Other", "Methods used unknown": "Unknown"}
COUNT, RATE = "Number of homicide victims", "Homicide rates per 100,000 population"
YOY = "Year-over-year percentage change in homicide rates"
CITY_TOTAL_DIFFERS = {1983: (682, 684)}  # the source's city table and main table disagree on this one year


def stop(why):
    sys.exit(f"STOP: {why}")


def load(pid, dimension):
    """{(year, geography, member): text value}, leaving out cells marked not available."""
    with zipfile.ZipFile(ROOT / "archive" / f"{pid}-eng.zip") as z:
        rows = list(csv.reader(io.StringIO(z.read(f"{pid}.csv").decode("utf-8-sig"))))
    if rows[0] != [c or dimension for c in COLUMNS]:
        stop(f"{pid}: columns changed to {rows[0]}")
    out = {}
    for r in rows[1:]:
        r = dict(zip(rows[0], r))
        if r["SCALAR_FACTOR"].strip() != "units":
            stop(f"{pid}: scale is {r['SCALAR_FACTOR']!r}")
        if r["STATUS"] not in ("", "..", "p", "r"):
            stop(f"{pid}: status {r['STATUS']!r} in {r['REF_DATE']} {r['GEO']}")
        if (r["VALUE"] == "") != (r["STATUS"] == ".."):
            stop(f"{pid}: value {r['VALUE']!r} with status {r['STATUS']!r} in {r['REF_DATE']} {r['GEO']}")
        key = (int(r["REF_DATE"]), r["GEO"], r[dimension])
        if key in out:
            stop(f"{pid}: {key} appears twice")
        out[key] = r["VALUE"]
    return {k: v for k, v in out.items() if v != ""}


def years(table, first, name):
    found = sorted({k[0] for k in table})
    if found != list(range(first, found[-1] + 1)):
        stop(f"{name}: years are {found}")
    return found


def write(name, header, rows):
    if len({tuple(r[:2]) for r in rows}) != len(rows):
        stop(f"{name}: a key repeats")
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# Main table: Canada, provinces, territories
main = load("35100068", "Homicides")
all_years = years(main, 1961, "35100068")
last = all_years[-1]
regions = [("Canada", "country")] + [(p, "province") for p in PROVINCES.values()] + [(t, "territory") for t in TERRITORIES]
if {k[1] for k in main} != {r for r, _ in regions}:
    stop(f"regions changed: {sorted({k[1] for k in main} ^ {r for r, _ in regions})}")
rows = []
for y in all_years:
    for region, kind in regions:
        expected = y < 1999 if region == OLD_NWT else y >= 1999 if region in ("Northwest Territories", "Nunavut") else True
        n, rate = main.get((y, region, COUNT)), main.get((y, region, RATE))
        if (n is not None) != expected or (rate is not None) != expected:
            stop(f"{region} {y}: count {n}, rate {rate}")
        if not expected:
            continue
        if not n.isdigit() or not re.fullmatch(r"\d+\.\d\d", rate) or (n == "0") != (float(rate) == 0):
            stop(f"{region} {y}: count {n} with rate {rate}")
        rows.append([y, region, kind, n, rate])
    parts = sum(int(r[3]) for r in rows if r[0] == y and r[2] != "country")
    if parts != int(main[y, "Canada", COUNT]):
        stop(f"{y}: provinces and territories add to {parts}, Canada is {main[y, 'Canada', COUNT]}")
    # The source's own yearly change must follow from its rounded rates (each good to 0.005)
    if y > 1961 and y != 1974:  # it gives no change for 1974, when the survey took in manslaughter and infanticide
        a, b, change = float(main[y - 1, "Canada", RATE]), float(main[y, "Canada", RATE]), float(main[y, "Canada", YOY])
        if not ((b - .005) / (a + .005) - 1) * 100 - .01 <= change <= ((b + .005) / (a - .005) - 1) * 100 + .01:
            stop(f"{y}: rates {a} to {b} don't match the published change of {change}%")
canada = {y: int(main[y, "Canada", COUNT]) for y in all_years}
write("homicides.csv", ["year", "region", "region_type", "homicides", "rate_per_100k"], rows)

# By method, Canada only
method = load("35100069", "Methods used to commit homicide")
if {k[2] for k in method} != set(METHODS) | {"Total methods used"} or {k[1] for k in method} != {"Canada"}:
    stop("35100069: methods or places changed")
if years(method, 1974, "35100069")[-1] != last:
    stop("35100069 ends in a different year from the main table")
rows = []
for y in range(1974, last + 1):
    got = [[y, short, method[y, "Canada", long]] for long, short in METHODS.items()]
    if not sum(int(r[2]) for r in got) == int(method[y, "Canada", "Total methods used"]) == canada[y]:
        stop(f"{y}: the methods don't add up to Canada's total")
    rows += got
write("by-method.csv", ["year", "method", "homicides"], rows)

# By census metropolitan area
city = load("35100071", "Homicides")
if years(city, 1981, "35100071")[-1] != last:
    stop("35100071 ends in a different year from the main table")
rows, seen = [], {}
places = sorted({k[1] for k in city})
for y in range(1981, last + 1):
    total = 0
    for place in places:
        n, rate = city.get((y, place, COUNT)), city.get((y, place, RATE))
        if (n is None) != (rate is None):
            stop(f"{place} {y}: count {n}, rate {rate}")
        if place == "Canada":
            continue
        if n is None:
            if place in seen:
                stop(f"{place} has no figure for {y}")
            continue
        seen[place] = True
        total += int(n)
        if place == "Non-Census metropolitan area":
            name, province = "Rest of Canada", ""
        else:
            m = re.fullmatch(r"(.+), ([^,\[]+) \[(\d{2})\d{3}\]", place)
            if not m:
                stop(f"cannot read the place name {place!r}")
            name, province = m[1], PROVINCES[m[3]]
            if m[2].endswith(" part"):
                name = f"{name} ({m[2]})"
        rows.append([y, name, province, n, rate])
    if total != int(city[y, "Canada", COUNT]):
        stop(f"{y}: the cities add to {total}, their table says {city[y, 'Canada', COUNT]}")
    if total != canada[y] and CITY_TOTAL_DIFFERS.get(y) != (total, canada[y]):
        stop(f"{y}: the cities add to {total}, Canada is {canada[y]}")
write("by-city.csv", ["year", "city", "province", "homicides", "rate_per_100k"], rows)
print(f"1961 to {last}; {len(seen) - 1} cities; Canada {last}: {canada[last]} at {main[last, 'Canada', RATE]}")
