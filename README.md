# STEM YouTube AI Digest

Pulls real performance data for five science and engineering YouTube
channels, computes engagement and trend metrics normalized for channel
size, then uses Claude to turn the numbers into a short, readable weekly
digest — the same "numbers in, insight out" pattern used for AI-assisted
competitive intelligence work, applied here to public content data.

## Channels tracked

Mark Rober, Veritasium, Kurzgesagt – In a Nutshell, SmarterEveryDay, NileRed.

## Stack

Python, requests, the YouTube Data API v3, and the Claude API (via the
`anthropic` SDK).

## How it works

```
config.py (channel list)
    -> youtube_client.py   (pull subscriber/view counts + recent video stats)
    -> metrics.py          (engagement rate, upload cadence, latest-vs-average)
    -> ai_digest.py        (Claude turns the metrics table into a written digest)
```

`run_pipeline.py` runs all three steps end to end. Each step also has its
own standalone script (`fetch_youtube_data.py`, `compute_metrics.py`,
`generate_digest.py`) for running and debugging one piece at a time.

## Metrics computed

Raw view counts mean very different things across channels of very
different sizes, so most metrics here are normalized:

- **Avg engagement rate**: (likes + comments) / views, averaged across recent uploads
- **Views per subscriber %**: how much of the subscriber base each video reaches on average
- **Upload cadence**: average days between recent uploads
- **Latest vs. average**: how the newest video's views compare to that channel's own recent baseline — the key signal for "what's working right now"

## A real digest this tool generated

```
# Science YouTube Weekly Digest

• Kurzgesagt and SmarterEveryDay are crushing it: Kurzgesagt's latest hit
  +225.1% above their baseline, while SmarterEveryDay saw +130.3%—both
  massive outliers in the positive direction. Given SmarterEveryDay's
  notoriously sparse 48.5-day upload schedule, this suggests their
  infrequent content drops hit hard when they land.

• NileRed's chemistry content tanked this week: Despite boasting the
  highest engagement rate (5.759%) and an eye-popping 45.94%
  views-per-subscriber ratio, their latest video underperformed by
  -74.6%—a red flag for a creator typically dependent on
  novelty-driven viewership.

• Veritasium is oddly quiet: The submarine navigation deep-dive came in
  43.8% below baseline despite their aggressive 3.5-day upload cadence
  and solid 2.929% engagement rate. Either the topic missed the mark or
  algorithm favoritism shifted elsewhere.

• Mark Rober trending neutral: A modest -23.2% dip on 'Lowest Heart Rate
  Wins!' is well within noise for a creator pulling 2.356M daily views
  from their 81M subscriber base—business as usual for the algorithm's
  heavyweight.

• Engagement rates correlate inversely with subscriber count: The
  smaller creators (SmarterEveryDay, NileRed, Kurzgesagt) are 1.5–2.5x
  more engaging than Mark Rober, suggesting niche audiences remain
  stickier than mass-market reach.
```

*Generated from live data — this is a real run, not a mocked example.*
*Numbers will differ every time you run it, since channel performance
changes day to day.*

## Cost to run this yourself

- **YouTube Data API**: free. No credit card required. This tool uses
  roughly 30-50 quota units per run against a 10,000/day free allowance.
- **Claude API**: not free, but close to it for this use case. Each
  digest generation costs a fraction of a cent. New Anthropic accounts
  get free trial credit that covers thousands of runs of a tool this size.
- If `ANTHROPIC_API_KEY` isn't set, the tool falls back to a simple
  rule-based digest instead of failing outright.

## Running it yourself

1. **YouTube API key**: console.cloud.google.com → new project → enable
   "YouTube Data API v3" → Credentials → Create API key.
2. **Claude API key**: console.anthropic.com → create account → API Keys → Create Key.
3. Set both as environment variables:
   ```bash
   export YOUTUBE_API_KEY="your-key-here"
   export ANTHROPIC_API_KEY="your-key-here"
   ```
4. Install and run:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python run_pipeline.py
   ```

## Status

Fully working end to end against live data — not a prototype. Built and
tested one stage at a time: data fetching, then metrics, then the AI
digest, verifying real output at each step before moving to the next.
