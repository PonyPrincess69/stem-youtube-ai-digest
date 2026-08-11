"""
compute_metrics.py

Step 3: reads the real data saved by fetch_youtube_data.py and computes
comparable engagement/trend metrics across all five channels.

Usage:
    python compute_metrics.py
"""

import json
from src import metrics


def main():
    with open("outputs/youtube_data.json") as f:
        channels = json.load(f)

    results = metrics.compute_all_metrics(channels)

    print(f"{'Channel':<25} {'Subs':>12} {'Engage %':>9} {'Views/Sub %':>12} {'Cadence (d)':>12} {'Latest vs Avg %':>16}")
    print("-" * 90)
    for r in results:
        print(
            f"{r['title']:<25} {r['subscriber_count']:>12,} "
            f"{r['avg_engagement_rate']:>9} {r['views_per_subscriber_pct']:>12} "
            f"{r['upload_cadence_days']:>12} {r['latest_vs_average_pct']:>16}"
        )

    with open("outputs/channel_metrics.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nSaved to outputs/channel_metrics.json")


if __name__ == "__main__":
    main()
