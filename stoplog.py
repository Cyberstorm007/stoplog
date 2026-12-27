# Cyberstorm007 | github.com/Cyberstorm007
"""Compute availability from incident intervals without double counting."""
import argparse
import csv
import json
from datetime import datetime, timezone


def utc(text):
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        raise ValueError("include timezone offsets")
    return dt.astimezone(timezone.utc)


def concurrent(equipment, minimum):
    """Sweep already merged, clipped intervals so each asset counts once."""
    if minimum < 1:
        raise ValueError("minimum affected assets must be positive")
    changes = {}
    for record in equipment.values():
        for a, b in record["intervals_utc"]:
            for t, delta in [(utc(a), 1), (utc(b), -1)]:
                changes[t] = changes.get(t, 0) + delta
    count = peak = 0
    elapsed = 0.0
    previous = None
    for stamp, delta in sorted(changes.items()):
        if previous is not None and count >= minimum:
            elapsed += (stamp - previous).total_seconds()
        count += delta
        peak = max(peak, count)
        previous = stamp
    return dict(minimum=minimum, affected_seconds=elapsed, peak_assets=peak)


def summarize(rows, start, end, assets=()):
    left, right = utc(start), utc(end)
    window = (right - left).total_seconds()
    if window <= 0:
        raise ValueError("window end must follow start")
    machines = {name: [] for name in assets}
    for name, a, b in rows:
        name = name.strip()
        if not name:
            raise ValueError("empty equipment identifier")
        a, b = utc(a), utc(b)
        if b <= a:
            raise ValueError("incident end must follow start")
        intervals = machines.setdefault(name, [])
        if a < right and b > left:
            intervals.append((max(a, left), min(b, right)))
    if not machines:
        raise ValueError("provide incidents or at least one --asset")
    result = {}
    for name, periods in sorted(machines.items()):
        merged = []
        for a, b in sorted(periods):
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        down = sum((b-a).total_seconds() for a, b in merged)
        result[name] = dict(outages=len(merged), downtime_seconds=down,
                            availability_percent=round(100 * (window-down) / window, 6),
                            intervals_utc=[[a.isoformat(), b.isoformat()] for a, b in merged])
    return dict(window_seconds=window, equipment=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--asset", action="append", default=[])
    parser.add_argument("--concurrent", type=int, metavar="MINIMUM")
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream, strict=True)
            if next(rows, []) != ["asset", "start", "end"]:
                raise ValueError("expected asset,start,end header")
            result = summarize(rows, args.start, args.end, args.asset)
            if args.concurrent is not None:
                result["concurrent"] = concurrent(result["equipment"], args.concurrent)
            print(json.dumps(result, indent=2))
    except (OSError, ValueError, OverflowError, csv.Error) as error:
        parser.error(str(error))
