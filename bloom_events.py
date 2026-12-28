"""Annual summaries of coastal chlorophyll-a events, by satellite product."""
import argparse
import csv
import io
import math
import statistics
import sys
from collections import defaultdict

FIELDS = "resolution,start_year,tile_id,event_id,duration_days,area_days_km2,peak_chl"
DEMO = FIELDS + """
300m,2022,A,1,2,3,7
300m,2022,A,2,6,7,11
4km,2022,A,1,4,64,5
"""


def summarize(stream):
    reader = csv.DictReader(stream, strict=True)
    headers = reader.fieldnames or []
    if not set(FIELDS.split(",")).issubset(headers) or len(headers) != len(set(headers)):
        raise ValueError("Expected unique columns including " + FIELDS)
    groups = defaultdict(list)
    seen = set()
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError("wrong column count")
            product = row["resolution"].strip()
            year = int(row["start_year"])
            tile, event = row["tile_id"].strip(), row["event_id"].strip()
            days = int(row["duration_days"])
            area, chl = float(row["area_days_km2"]), float(row["peak_chl"])
            if product not in {"300m", "4km"} or not 1 <= year <= 9999:
                raise ValueError("invalid product or year")
            if not tile or not event or days < 1:
                raise ValueError("invalid ID or duration")
            if not all(math.isfinite(x) and x >= 0 for x in (area, chl)):
                raise ValueError("invalid area or chlorophyll concentration")
            key = product, year, tile, event
            if key in seen:
                raise ValueError("duplicate event")
            seen.add(key)
            groups[year, product].append((tile, days, area, chl))
        except ValueError as error:
            raise ValueError(f"line {reader.line_num}: {error}") from error
    if not groups:
        raise ValueError("no events")
    for (year, product), records in sorted(groups.items()):
        tiles, days, areas, peaks = zip(*records)
        count = len(set(tiles))
        total = math.fsum(areas)
        yield dict(
            start_year=year, resolution=product, n_events=len(records), n_tiles=count,
            mean_duration_days=statistics.mean(days),
            median_duration_days=statistics.median(days), max_duration_days=max(days),
            total_area_days_km2=total, mean_area_days_km2=total / len(records),
            mean_peak_chl=statistics.mean(peaks), max_peak_chl=max(peaks),
            events_per_tile=len(records) / count, area_days_per_tile=total / count,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="use synthetic events")
    source.add_argument("input", nargs="?", help="event CSV")
    args = parser.parse_args()
    try:
        with (io.StringIO(DEMO) if args.demo else open(
                args.input, encoding="utf-8-sig", newline="")) as stream:
            rows = list(summarize(stream))
    except (ValueError, OSError, csv.Error, OverflowError) as error:
        parser.error(str(error))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
