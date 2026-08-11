"""
youtube_client.py

Pulls channel-level and recent-video-level stats from the YouTube Data
API v3, using only the cheap "read" endpoints (1 unit each) instead of
the expensive search endpoint (100 units) — the standard trick is to
read a channel's uploads playlist directly rather than searching for
its videos.

Three calls per channel:
  1. channels.list       -> subscriber/view/video counts + uploads playlist ID
  2. playlistItems.list  -> IDs of the N most recent uploads
  3. videos.list         -> view/like/comment counts for those videos

Requires the YOUTUBE_API_KEY environment variable to be set.
"""

import os
import requests

BASE_URL = "https://www.googleapis.com/youtube/v3"


class YouTubeAPIError(Exception):
    pass


def _get_api_key() -> str:
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        raise YouTubeAPIError(
            "YOUTUBE_API_KEY environment variable is not set. "
            "See README.md for setup instructions."
        )
    return key


def get_channel_stats(handle: str) -> dict:
    """Fetch a channel's title, subscriber/view/video counts, and its
    uploads playlist ID (needed to fetch recent videos)."""
    params = {
        "part": "snippet,statistics,contentDetails",
        "forHandle": handle.lstrip("@"),
        "key": _get_api_key(),
    }
    resp = requests.get(f"{BASE_URL}/channels", params=params, timeout=15)
    data = resp.json()

    if "error" in data:
        raise YouTubeAPIError(f"{handle}: {data['error'].get('message', 'unknown error')}")
    if not data.get("items"):
        raise YouTubeAPIError(f"{handle}: no channel found for this handle")

    item = data["items"][0]
    stats = item["statistics"]
    return {
        "handle": handle,
        "channel_id": item["id"],
        "title": item["snippet"]["title"],
        "subscriber_count": int(stats.get("subscriberCount", 0)),
        "view_count": int(stats.get("viewCount", 0)),
        "video_count": int(stats.get("videoCount", 0)),
        "uploads_playlist_id": item["contentDetails"]["relatedPlaylists"]["uploads"],
    }


def get_recent_video_ids(uploads_playlist_id: str, max_results: int = 5) -> list:
    """Fetch the IDs of the N most recent uploads from a channel's uploads playlist."""
    params = {
        "part": "contentDetails",
        "playlistId": uploads_playlist_id,
        "maxResults": max_results,
        "key": _get_api_key(),
    }
    resp = requests.get(f"{BASE_URL}/playlistItems", params=params, timeout=15)
    data = resp.json()

    if "error" in data:
        raise YouTubeAPIError(data["error"].get("message", "unknown error"))

    return [item["contentDetails"]["videoId"] for item in data.get("items", [])]


def get_video_stats(video_ids: list) -> list:
    """Fetch view/like/comment counts and titles for a list of video IDs.
    Up to 50 IDs per call; batches automatically if more than that."""
    if not video_ids:
        return []

    all_videos = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        params = {
            "part": "snippet,statistics",
            "id": ",".join(batch),
            "key": _get_api_key(),
        }
        resp = requests.get(f"{BASE_URL}/videos", params=params, timeout=15)
        data = resp.json()

        if "error" in data:
            raise YouTubeAPIError(data["error"].get("message", "unknown error"))

        for item in data.get("items", []):
            stats = item["statistics"]
            all_videos.append({
                "video_id": item["id"],
                "title": item["snippet"]["title"],
                "published_at": item["snippet"]["publishedAt"],
                "view_count": int(stats.get("viewCount", 0)),
                "like_count": int(stats.get("likeCount", 0)),
                "comment_count": int(stats.get("commentCount", 0)),
            })
    return all_videos


def get_channel_data(handle: str, recent_videos: int = 5) -> dict:
    """Full pull for one channel: channel stats + its recent videos' stats."""
    channel = get_channel_stats(handle)
    video_ids = get_recent_video_ids(channel["uploads_playlist_id"], recent_videos)
    videos = get_video_stats(video_ids)
    channel["recent_videos"] = videos
    return channel
