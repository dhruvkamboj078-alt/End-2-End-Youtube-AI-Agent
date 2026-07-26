"""Command-line entry point for the YouTube AI Agent.

Examples:
    # Full run: generate everything and upload to YouTube
    python main.py "5 habits of highly successful people"

    # Generate the video locally without uploading
    python main.py "The history of coffee" --no-upload

    # Vertical (Shorts-style) footage, 6 clips
    python main.py "Morning routine tips" --clips 6 --orientation portrait --no-upload
"""
from __future__ import annotations

import argparse
import json
import sys

import config


def main() -> int:
    parser = argparse.ArgumentParser(
        description="End-to-End YouTube AI Agent: topic -> uploaded video."
    )
    parser.add_argument("topic", help="The video topic / idea.")
    parser.add_argument("--clips", type=int, default=4,
                        help="Number of stock clips to use (default 4).")
    parser.add_argument("--orientation", default="landscape",
                        choices=["landscape", "portrait", "square"],
                        help="Footage orientation (use portrait for Shorts).")
    parser.add_argument("--no-upload", action="store_true",
                        help="Build the video locally but skip the YouTube upload.")
    parser.add_argument("--check", action="store_true",
                        help="Only check that required API keys/config are present.")
    args = parser.parse_args()

    # Config sanity check ------------------------------------------------
    issues = config.missing_required()
    if args.check:
        if issues:
            print("❌ Configuration problems:")
            for msg in issues:
                print(f"   - {msg}")
            return 1
        print("✅ All required configuration looks good.")
        return 0

    # Block early only for keys needed before upload (LLM + footage).
    blocking = [m for m in issues if "OPENROUTER" in m or "PEXELS" in m]
    if blocking:
        print("❌ Missing required configuration:")
        for msg in blocking:
            print(f"   - {msg}")
        print("Fill in .env (see .env.example) and re-run.")
        return 1

    from agent import pipeline

    try:
        result = pipeline.run(
            topic=args.topic,
            num_clips=args.clips,
            orientation=args.orientation,
            upload=not args.no_upload,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"\n❌ Pipeline failed: {exc}")
        return 1

    print("\n================ RESULT ================")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
