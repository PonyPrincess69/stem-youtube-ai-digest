"""
ai_digest.py

Takes the computed channel metrics and asks Claude to turn them into a
short, readable digest — the same "numbers in, insight out" pattern as
the AI competitive-intelligence agent built for real client work, just
using public data instead.

Falls back to a simple rule-based summary if ANTHROPIC_API_KEY isn't set,
so the tool always produces *something* end to end.
"""

import os

MODEL = "claude-haiku-4-5-20251001"  # cost-efficient — this is a small summarization task


def _build_prompt(metrics: list) -> str:
    rows = []
    for m in metrics:
        rows.append(
            f"- {m['title']}: {m['subscriber_count']:,} subscribers, "
            f"{m['avg_engagement_rate']}% avg engagement rate, "
            f"{m['views_per_subscriber_pct']}% views-per-subscriber, "
            f"uploads every ~{m['upload_cadence_days']} days, "
            f"latest video ('{m['latest_video_title']}') is "
            f"{m['latest_vs_average_pct']:+.1f}% vs. that channel's own recent average"
        )
    table = "\n".join(rows)

    return f"""Here is this week's performance data across several science/engineering YouTube channels:

{table}

Write a short digest (3-5 bullet points) highlighting the most notable patterns \
this week — which channels are over- or under-performing relative to their own \
baseline, any engagement rate standouts, and interesting upload cadence patterns. \
Reference actual numbers. Write it like a quick, readable industry briefing, not \
a formal report."""


def generate_ai_digest(metrics: list) -> str:
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from environment
    prompt = _build_prompt(metrics)

    message = client.messages.create(
        model=MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def generate_rule_based_digest(metrics: list) -> str:
    """Fallback digest with no AI call — used if ANTHROPIC_API_KEY isn't set."""
    lines = ["This week's STEM YouTube digest (rule-based, no AI key set):\n"]

    best_engagement = max(metrics, key=lambda m: m["avg_engagement_rate"] or 0)
    lines.append(
        f"- {best_engagement['title']} has the highest average engagement rate "
        f"this week at {best_engagement['avg_engagement_rate']}%."
    )

    biggest_overperformer = max(
        metrics, key=lambda m: m["latest_vs_average_pct"] or float("-inf")
    )
    if biggest_overperformer["latest_vs_average_pct"] and biggest_overperformer["latest_vs_average_pct"] > 0:
        lines.append(
            f"- {biggest_overperformer['title']}'s latest video is outperforming its "
            f"own recent average by {biggest_overperformer['latest_vs_average_pct']:+.1f}%."
        )

    slowest_cadence = max(metrics, key=lambda m: m["upload_cadence_days"] or 0)
    lines.append(
        f"- {slowest_cadence['title']} has the slowest upload cadence tracked this week, "
        f"averaging one video every {slowest_cadence['upload_cadence_days']} days."
    )

    return "\n".join(lines)


def generate_digest(metrics: list) -> str:
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return generate_ai_digest(metrics)
        except Exception as e:
            return f"AI digest failed ({e}), falling back to rule-based:\n\n" + generate_rule_based_digest(metrics)
    return generate_rule_based_digest(metrics)
