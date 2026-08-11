"""
fetch_youtube_data.py

Standalone step: pulls real data for every configured channel and prints/saves
it. Run this on its own first to confirm your YOUTUBE_API_KEY works and the
data looks right, before the metrics and AI digest steps are added on top.

Usage:
    export YOUTUBE_API_KEY="your-key-here"
    python fetch_youtube_data.py
"""

import json
import os
from src import config, youtube_client


def main():
    os.makedirs("outputs", exist_ok=True)
    all_channels = []

    for handle in config.CHANNELS:
        print(f"Fetching {handle}...")
        try:
            data = youtube_client.get_channel_data(
                handle, recent_videos=config.RECENT_VIDEOS_PER_CHANNEL
            )
            print(
                f"  {data['title']}: {data['subscriber_count']:,} subscribers, "
                f"{len(data['recent_videos'])} recent videos fetched"
            )
            all_channels.append(data)
        except youtube_client.YouTubeAPIError as e:
            print(f"  ERROR: {e}")

    with open("outputs/youtube_data.json", "w") as f:
        json.dump(all_channels, f, indent=2)

    print(f"\nSaved data for {len(all_channels)} channels to outputs/youtube_data.json")


if __name__ == "__main__":
    main()
