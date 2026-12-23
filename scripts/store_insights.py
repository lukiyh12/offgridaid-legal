"""Summarize public App Store listings and optional local store exports."""

import argparse
import csv
import gzip
import io
import json
import os
import re
from pathlib import Path
from urllib import parse, request

APP_ID = 6839970208
PLAY_PACKAGE = "com.offgridaid.app"
LOOKUP_URL = "https://itunes.apple.com/lookup"
DEFAULT_COUNTRIES = ("US", "KR", "GB", "CA", "AU", "JP", "DE", "FR")
EXPORTS = {
    "app_store_connect": {
        "id_columns": ("app apple identifier", "apple identifier"),
        "app_id": str(APP_ID),
        "metrics": (
            "units",
            "first-time downloads",
            "redownloads",
            "total downloads",
            "counts",
        ),
    },
    "play_console": {
        "id_columns": ("package name",),
        "app_id": PLAY_PACKAGE,
        "metrics": (
            "daily device installs",
            "daily device uninstalls",
            "daily user installs",
            "daily user uninstalls",
        ),
    },
}


def country_code(value):
    if not re.fullmatch(r"[A-Za-z]{2}", value):
        raise argparse.ArgumentTypeError("expected a two-letter country code")
    return value.upper()


def lookup_country(country):
    summary = {"country": country, "status": "lookup_error"}
    url = LOOKUP_URL + "?" + parse.urlencode({"id": APP_ID, "country": country})
    try:
        with request.urlopen(url, timeout=10) as response:
            payload = json.load(response)
    except (OSError, ValueError):
        return summary

    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        return summary
    results = payload["results"]
    if not results and payload.get("resultCount") == 0:
        return {"country": country, "status": "not_found"}
    for app in results:
        if not isinstance(app, dict) or app.get("trackId") != APP_ID:
            continue
        version = app.get("version")
        rating = app.get("averageUserRating")
        count = app.get("userRatingCount")
        return {
            "country": country,
            "status": "listed",
            "version": version
            if isinstance(version, str)
            and re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", version)
            else None,
            "average_rating": rating
            if type(rating) in (int, float) and 0 <= rating <= 5
            else None,
            "rating_count": count if type(count) is int and count >= 0 else None,
        }
    return summary


def summarize_export(path, source):
    spec = EXPORTS[source]
    opener = gzip.open if path.suffix.lower() == ".gz" else Path.open
    try:
        with opener(path, "rb") as raw:
            encoding = (
                "utf-16"
                if raw.peek(2)[:2] in (b"\xff\xfe", b"\xfe\xff")
                else "utf-8-sig"
            )
            with io.TextIOWrapper(raw, encoding=encoding, newline="") as report:
                return read_export(report, spec)
    except (csv.Error, UnicodeError, ValueError, EOFError):
        return {"status": "invalid_report"}
    except OSError:
        return {"status": "unreadable"}


def read_export(report, spec):
    header_line = report.readline()
    delimiter = "\t" if "\t" in header_line else ","
    header = next(csv.reader([header_line], delimiter=delimiter, strict=True), [])
    names = [name.strip().casefold() for name in header]
    metrics = {
        metric: names.index(metric) for metric in spec["metrics"] if metric in names
    }
    if not metrics or len(names) != len(set(names)):
        return {"status": "invalid_report"}
    if "counts" in metrics and "event" in names:
        return {"status": "invalid_report"}

    id_index = next(
        (names.index(column) for column in spec["id_columns"] if column in names), None
    )
    totals = {}
    rows = 0
    for row in csv.reader(report, delimiter=delimiter, strict=True):
        if not row:
            continue
        if len(row) != len(names):
            return {"status": "invalid_report"}
        if id_index is not None and row[id_index].strip() != spec["app_id"]:
            continue
        rows += 1
        for metric, index in metrics.items():
            value = row[index].strip()
            if not value:
                continue
            if not re.fullmatch(r"[+-]?[0-9]+", value):
                return {"status": "invalid_report"}
            totals[metric] = totals.get(metric, 0) + int(value)
    if not rows:
        return {"status": "no_matching_rows"}
    return {"status": "summarized", "rows": rows, "totals": totals}


def render_markdown(report):
    lines = ["# Off Grid Aid store health", "", "## Public App Store lookup", ""]
    if report["public_app_store"]:
        lines.extend(
            [
                "| Country | Status | Version | Average rating | Rating count |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for row in report["public_app_store"]:
            values = [
                row.get(field)
                for field in (
                    "country",
                    "status",
                    "version",
                    "average_rating",
                    "rating_count",
                )
            ]
            lines.append(
                "| "
                + " | ".join("—" if value is None else str(value) for value in values)
                + " |"
            )
    else:
        lines.append("Lookup skipped.")
    lines.extend(["", "## Local exports", ""])
    if not report["local_exports"]:
        lines.append("No exports provided.")
    for source, export in report["local_exports"].items():
        label = {
            "app_store_connect": "App Store Connect",
            "play_console": "Play Console",
        }[source]
        lines.append(f"- **{label}**: {export['status']}")
        if export["status"] == "summarized":
            lines.append(f"  - Rows: {export['rows']}")
            for metric, total in export["totals"].items():
                lines.append(f"  - {metric}: {total}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "Keep exports outside the site repository. Use a single-app export if no "
            "app identifier column is present, with non-overlapping rows. Totals cover "
            "the file's own period and dimensions and are not comparable across stores."
        ),
    )
    parser.add_argument(
        "--countries",
        nargs="+",
        type=country_code,
        default=DEFAULT_COUNTRIES,
        metavar="CC",
        help="iTunes storefronts (default: %(default)s)",
    )
    parser.add_argument(
        "--skip-lookup", action="store_true", help="use local files only (no network)"
    )
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument(
        "--app-store-connect-report",
        type=Path,
        default=os.environ.get("APP_STORE_CONNECT_REPORT") or None,
        help="local Apple CSV/TSV or .gz (Units or download counts); env: APP_STORE_CONNECT_REPORT",
    )
    parser.add_argument(
        "--play-console-report",
        type=Path,
        default=os.environ.get("PLAY_CONSOLE_REPORT") or None,
        help="local Google Play installs CSV/TSV or .gz; env: PLAY_CONSOLE_REPORT",
    )
    args = parser.parse_args(argv)

    lookups = (
        []
        if args.skip_lookup
        else [lookup_country(code) for code in dict.fromkeys(args.countries)]
    )
    paths = {
        "app_store_connect": args.app_store_connect_report,
        "play_console": args.play_console_report,
    }
    exports = {
        source: summarize_export(path, source) for source, path in paths.items() if path
    }
    report = {"public_app_store": lookups, "local_exports": exports}
    print(
        json.dumps(report, indent=2, allow_nan=False)
        if args.format == "json"
        else render_markdown(report)
    )
    return int(
        any(row["status"] == "lookup_error" for row in lookups)
        or any(
            export["status"] in {"invalid_report", "unreadable"}
            for export in exports.values()
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
