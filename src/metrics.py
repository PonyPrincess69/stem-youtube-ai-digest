"""
metrics.py

Turns raw YouTube numbers into comparable signals across channels of very
different sizes. A raw "5M views" means something completely different for
Mark Rober (81M subscribers) than for NileRed (10.8M subscribers), so most
of these metrics normalize for channel size rather than reporting raw counts.

Metrics computed per channel:
  - avg_engagement_rate: (likes + comments) / views, averaged across recent videos
  - views_per_subscriber_pct: how much of the subscriber base each recent
    video reaches on average — a rough proxy for reach efficiency
  - upload_cadence_days: average days between the channel's recent uploads
  - latest_vs_average_pct: how the most recent video's views compare to
    that channel's own recent average — is the newest upload over- or
    under-performing relative to the channel's own baseline
"""

from datetime import datetime


def _parse_date(iso_string: str) -> datetime:
    return datetime.fromisoformat(iso_string.replace("Z", "+00:00"))


def video_engagement_rate(video: dict) -> float:
    views = video["view_count"]
    if views == 0:
        return 0.0
    return (video["like_count"] + video["comment_count"]) / views


def compute_channel_metrics(channel: dict) -> dict:
    videos = channel["recent_videos"]
    subscriber_count = channel["subscriber_count"]

    if not videos:
        return {
            "handle": channel["handle"],
            "title": channel["title"],
            "subscriber_count": subscriber_count,
            "avg_engagement_rate": None,
            "views_per_subscriber_pct": None,
            "upload_cadence_days": None,
            "latest_vs_average_pct": None,
        }

    engagement_rates = [video_engagement_rate(v) for v in videos]
    avg_engagement_rate = sum(engagement_rates) / len(engagement_rates)

    avg_views = sum(v["view_count"] for v in videos) / len(videos)
    views_per_subscriber_pct = (
        (avg_views / subscriber_count) * 100 if subscriber_count else None
    )

    # Upload cadence: average days between consecutive recent uploads
    dates = sorted([_parse_date(v["published_at"]) for v in videos], reverse=True)
    if len(dates) >= 2:
        gaps = [(dates[i] - dates[i + 1]).days for i in range(len(dates) - 1)]
        upload_cadence_days = sum(gaps) / len(gaps)
    else:
        upload_cadence_days = None

    # Latest video's views vs. the average of the OTHER recent videos
    videos_sorted = sorted(videos, key=lambda v: v["published_at"], reverse=True)
    latest = videos_sorted[0]
    others = videos_sorted[1:]
    if others:
        others_avg = sum(v["view_count"] for v in others) / len(others)
        latest_vs_average_pct = (
            ((latest["view_count"] - others_avg) / others_avg) * 100
            if others_avg else None
        )
    else:
        latest_vs_average_pct = None

    return {
        "handle": channel["handle"],
        "title": channel["title"],
        "subscriber_count": subscriber_count,
        "avg_engagement_rate": round(avg_engagement_rate * 100, 3),  # as a %
        "views_per_subscriber_pct": round(views_per_subscriber_pct, 2) if views_per_subscriber_pct else None,
        "upload_cadence_days": round(upload_cadence_days, 1) if upload_cadence_days else None,
        "latest_vs_average_pct": round(latest_vs_average_pct, 1) if latest_vs_average_pct is not None else None,
        "latest_video_title": latest["title"],
    }


def compute_all_metrics(channels: list) -> list:
    return [compute_channel_metrics(c) for c in channels]
