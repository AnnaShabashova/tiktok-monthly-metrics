from __future__ import annotations

import csv
import os
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


API_URL = "https://open.tiktokapis.com/v2/video/list/"
FIELDS = (
    "id,create_time,share_url,video_description,title,"
    "view_count,like_count,comment_count,share_count"
)
OUTPUT_PATH = Path("data/tiktok_snapshots.csv")
PAGE_SIZE = 20

CSV_COLUMNS = [
    "snapshot_date",
    "video_id",
    "create_time",
    "share_url",
    "title",
    "video_description",
    "view_count",
    "like_count",
    "comment_count",
    "share_count",
]


def get_access_token() -> str:
    load_dotenv()
    token = os.getenv("TIKTOK_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("TIKTOK_ACCESS_TOKEN is not set. Add it to .env first.")
    return token


def normalize_create_time(value: Any) -> str:
    if value in (None, ""):
        return ""
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
    return str(value)


def fetch_videos(access_token: str) -> list[dict[str, Any]]:
    videos: list[dict[str, Any]] = []
    cursor = 0
    has_more = True

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    params = {"fields": FIELDS}

    while has_more:
        response = requests.post(
            API_URL,
            headers=headers,
            params=params,
            json={"max_count": PAGE_SIZE, "cursor": cursor},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()

        if "error" in payload and payload["error"].get("code") not in (None, "ok"):
            error = payload["error"]
            raise RuntimeError(
                f"TikTok API error: {error.get('code')} - {error.get('message')}"
            )

        data = payload.get("data", {})
        videos.extend(data.get("videos", []))
        cursor = data.get("cursor", cursor)
        has_more = bool(data.get("has_more", False))

    return videos


def append_snapshot(videos: list[dict[str, Any]], output_path: Path = OUTPUT_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = output_path.exists() and output_path.stat().st_size > 0
    snapshot_date = date.today().isoformat()

    with output_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        if not file_exists:
            writer.writeheader()

        for video in videos:
            writer.writerow(
                {
                    "snapshot_date": snapshot_date,
                    "video_id": video.get("id", ""),
                    "create_time": normalize_create_time(video.get("create_time")),
                    "share_url": video.get("share_url", ""),
                    "title": video.get("title", ""),
                    "video_description": video.get("video_description", ""),
                    "view_count": int(video.get("view_count") or 0),
                    "like_count": int(video.get("like_count") or 0),
                    "comment_count": int(video.get("comment_count") or 0),
                    "share_count": int(video.get("share_count") or 0),
                }
            )


def main() -> None:
    token = get_access_token()
    videos = fetch_videos(token)
    append_snapshot(videos)
    print(f"Appended {len(videos)} video snapshots to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
