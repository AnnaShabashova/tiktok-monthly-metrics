from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


INPUT_PATH = Path("data/tiktok_snapshots.csv")
OUTPUT_PATH = Path("data/tiktok_monthly_report.xlsx")
METRICS = ["view_count", "like_count", "comment_count", "share_count"]


def parse_int(value: str) -> int:
    if value in ("", None):
        return 0
    return int(value)


def month_key(snapshot_date: str) -> str:
    return datetime.strptime(snapshot_date, "%Y-%m-%d").strftime("%Y-%m")


def load_snapshots(input_path: Path = INPUT_PATH) -> list[dict[str, str]]:
    if not input_path.exists():
        raise FileNotFoundError(f"Snapshot file not found: {input_path}")

    with input_path.open(newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def latest_snapshot_per_video_month(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    grouped: dict[tuple[str, str], dict[str, str]] = {}

    for row in rows:
        video_id = row["video_id"]
        month = month_key(row["snapshot_date"])
        key = (video_id, month)
        existing = grouped.get(key)
        if existing is None or row["snapshot_date"] > existing["snapshot_date"]:
            grouped[key] = row

    return sorted(
        grouped.values(),
        key=lambda row: (row["video_id"], row["snapshot_date"]),
    )


def build_report_rows(rows: list[dict[str, str]]) -> list[dict[str, str | int]]:
    monthly_rows = latest_snapshot_per_video_month(rows)
    rows_by_video: dict[str, list[dict[str, str]]] = defaultdict(list)

    for row in monthly_rows:
        rows_by_video[row["video_id"]].append(row)

    report_rows: list[dict[str, str | int]] = []

    for video_id, video_rows in rows_by_video.items():
        previous: dict[str, str] | None = None
        for row in video_rows:
            report_row: dict[str, str | int] = {
                "month": month_key(row["snapshot_date"]),
                "snapshot_date": row["snapshot_date"],
                "video_id": video_id,
                "create_time": row["create_time"],
                "share_url": row["share_url"],
                "title": row["title"],
                "video_description": row["video_description"],
            }

            for metric in METRICS:
                value = parse_int(row[metric])
                previous_value = parse_int(previous[metric]) if previous else 0
                report_row[metric] = value
                report_row[f"{metric}_delta"] = value - previous_value if previous else value

            report_rows.append(report_row)
            previous = row

    return report_rows


def write_workbook(report_rows: list[dict[str, str | int]], output_path: Path = OUTPUT_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Monthly Deltas"

    headers = [
        "month",
        "snapshot_date",
        "video_id",
        "create_time",
        "share_url",
        "title",
        "video_description",
        "view_count",
        "view_count_delta",
        "like_count",
        "like_count_delta",
        "comment_count",
        "comment_count_delta",
        "share_count",
        "share_count_delta",
    ]

    worksheet.append(headers)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)

    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font

    for row in report_rows:
        worksheet.append([row.get(header, "") for header in headers])

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions

    for column_cells in worksheet.columns:
        column_letter = get_column_letter(column_cells[0].column)
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        worksheet.column_dimensions[column_letter].width = min(max(max_length + 2, 12), 60)

    workbook.save(output_path)


def main() -> None:
    snapshots = load_snapshots()
    report_rows = build_report_rows(snapshots)
    write_workbook(report_rows)
    print(f"Created monthly report at {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
