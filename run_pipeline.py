"""
run_pipeline.py

Runs the full pipeline end to end: fetch YouTube data -> compute metrics ->
generate an AI digest. Requires YOUTUBE_API_KEY; ANTHROPIC_API_KEY is
optional (falls back to a rule-based digest if not set).

For running/debugging one step at a time instead, use:
    fetch_youtube_data.py
    compute_metrics.py
    generate_digest.py

Usage:
    export YOUTUBE_API_KEY="your-key-here"
    export ANTHROPIC_API_KEY="your-key-here"   # optional
    python run_pipeline.py
"""

import json
import os
from src import config, youtube_client, metrics, ai_digest


def main():
    os.makedirs("outputs", exist_ok=True)

    print("Fetching YouTube data...")
    channels = []
    for handle in config.CHANNELS:
        try:
            data = youtube_client.get_channel_data(
                handle, recent_videos=config.RECENT_VIDEOS_PER_CHANNEL
            )
            channels.append(data)
            print(f"  {data['title']}: {data['subscriber_count']:,} subscribers")
        except youtube_client.YouTubeAPIError as e:
            print(f"  ERROR fetching {handle}: {e}")

    with open("outputs/youtube_data.json", "w") as f:
        json.dump(channels, f, indent=2)

    print("\nComputing metrics...")
    channel_metrics = metrics.compute_all_metrics(channels)
    with open("outputs/channel_metrics.json", "w") as f:
        json.dump(channel_metrics, f, indent=2)
    print(f"  Computed metrics for {len(channel_metrics)} channels")

    print("\nGenerating digest...")
    digest = ai_digest.generate_digest(channel_metrics)
    with open("outputs/digest.txt", "w") as f:
        f.write(digest)

    print("\n" + "=" * 60)
    print(digest)
    print("=" * 60)
    print("\nDone. Full results in outputs/")


if __name__ == "__main__":
    main()
