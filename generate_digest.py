"""
generate_digest.py

Step 4: reads the real metrics computed in step 3 and generates a digest —
using Claude if ANTHROPIC_API_KEY is set, otherwise a simple rule-based
fallback.

Usage:
    export ANTHROPIC_API_KEY="your-key-here"
    python generate_digest.py
"""

import json
from src import ai_digest


def main():
    with open("outputs/channel_metrics.json") as f:
        metrics = json.load(f)

    print("Generating digest...\n")
    digest = ai_digest.generate_digest(metrics)

    print(digest)

    with open("outputs/digest.txt", "w") as f:
        f.write(digest)

    print("\n\nSaved to outputs/digest.txt")


if __name__ == "__main__":
    main()
