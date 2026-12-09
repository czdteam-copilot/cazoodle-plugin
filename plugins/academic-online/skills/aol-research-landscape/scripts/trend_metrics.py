#!/usr/bin/env python3
"""Growth metrics for an AOL `get_institution_trends` result.

Usage:
    python trend_metrics.py trends.json [--current-year 2026] [--min-count 20]
    cat trends.json | python trend_metrics.py -

The input may be the tool's object ({"years", "is_forecast", "series", ...}), that object
wrapped as {"result": {...}}, or a list of MCP content blocks whose text is that JSON.

Growth uses complete years only: the current (partial) calendar year and every year flagged
`is_forecast` are excluded from CAGR and window averages, and reported separately.
Standard library only.
"""

import argparse
import datetime as dt
import json
import sys


def load(path: str) -> dict:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    data = json.loads(raw)
    if isinstance(data, list):  # MCP content blocks
        for block in data:
            text = block.get("text") if isinstance(block, dict) else None
            if text:
                try:
                    data = json.loads(text)
                    break
                except ValueError:
                    continue
    if isinstance(data, dict) and "result" in data and "series" not in data:
        data = data["result"]
    if not isinstance(data, dict) or "years" not in data or "series" not in data:
        sys.exit("Input is not a get_institution_trends result (needs 'years' and 'series').")
    return data


def fmt(value, pct=False):
    if value is None:
        return "n/a"
    if pct:
        return f"{value * 100:+.1f}%"
    return f"{value:,.0f}" if abs(value) >= 100 else f"{value:,.2f}".rstrip("0").rstrip(".")


def analyse(years, flags, values, current_year, min_count):
    complete, partial, forecast = [], [], []
    for i, year in enumerate(years):
        value = values[i] if i < len(values) else None
        if flags and i < len(flags) and flags[i]:
            forecast.append((year, value))
        elif year >= current_year:
            partial.append((year, value))
        elif value is not None:
            complete.append((year, value))
    row = {"complete": complete, "partial": partial, "forecast": forecast}
    if len(complete) >= 2:
        (y0, v0), (y1, v1) = complete[0], complete[-1]
        row["span"] = f"{y0}-{y1}"
        row["first"], row["last"] = v0, v1
        row["cagr"] = (v1 / v0) ** (1 / (y1 - y0)) - 1 if v0 > 0 and v1 >= 0 and y1 > y0 else None
        vals = [v for _, v in complete]
        if len(vals) >= 6:
            recent, prior = sum(vals[-3:]) / 3, sum(vals[-6:-3]) / 3
            row["window"] = (recent - prior) / prior if prior else None
        else:
            row["window"] = None
        row["peak"] = max(complete, key=lambda item: item[1])[0]
        row["noisy"] = sum(vals[-3:]) / min(3, len(vals)) < min_count
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", help="JSON file, or - for stdin")
    parser.add_argument("--current-year", type=int, default=dt.date.today().year)
    parser.add_argument("--min-count", type=float, default=20,
                        help="flag series whose recent yearly average is below this")
    args = parser.parse_args()

    data = load(args.path)
    years = [int(y) for y in data["years"]]
    flags = data.get("is_forecast") or []
    print(f"Metric: {data.get('metric', '?')} | period: {data.get('year_range', '?')} | "
          f"complete years end {args.current_year - 1}; {args.current_year} is partial\n")
    print("| Institution | Complete years | First | Last | CAGR | Last 3 vs prior 3 | Peak | "
          f"Partial {args.current_year} | Forecast |")
    print("|---|---|---|---|---|---|---|---|---|")
    notes = []
    rows = []
    for series in data["series"]:
        name = series.get("entity_name") or series.get("entity_id")
        values = series.get("values") or []
        row = analyse(years, flags, values, args.current_year, args.min_count)
        rows.append((name, row))
    rows.sort(key=lambda item: (item[1].get("cagr") is None, -(item[1].get("cagr") or 0)))
    for name, row in rows:
        partial = ", ".join(f"{y}: {fmt(v)}" for y, v in row["partial"]) or "-"
        forecast = ", ".join(f"{y}: {fmt(v)}" for y, v in row["forecast"]) or "-"
        if "span" not in row:
            print(f"| {name} | <2 complete years | n/a | n/a | n/a | n/a | n/a | {partial} | {forecast} |")
            continue
        print(f"| {name} | {row['span']} | {fmt(row['first'])} | {fmt(row['last'])} | "
              f"{fmt(row['cagr'], pct=True)} | {fmt(row['window'], pct=True)} | {row['peak']} | "
              f"{partial} | {forecast} |")
        if row.get("noisy"):
            notes.append(f"{name}: recent yearly values average below {args.min_count:g}; growth rates are noisy.")
        if row.get("cagr") is None:
            notes.append(f"{name}: CAGR undefined (zero or missing first value).")
    if notes:
        print("\nNotes:")
        for note in notes:
            print(f"- {note}")
    print("\nForecast years are model output, not data; the partial year is excluded from growth.")


if __name__ == "__main__":
    main()
