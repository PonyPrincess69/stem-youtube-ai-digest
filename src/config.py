"""
config.py

The channels this tool tracks. Handles must include the leading @,
matching how they appear in the channel's YouTube URL
(e.g. youtube.com/@MarkRober -> "@MarkRober").
"""

CHANNELS = [
    "@MarkRober",
    "@veritasium",
    "@kurzgesagt",
    "@SmarterEveryDay",
    "@NileRed",
]

# How many of each channel's most recent uploads to pull stats for
RECENT_VIDEOS_PER_CHANNEL = 5
