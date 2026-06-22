from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_HEADINGS = [
    "## Proposed Edit",
    "## Train Cases",
    "## Held-Out Cases",
    "## Acceptance Gate",
    "## Preflight Result",
    "## Train Result",
    "## Held-Out Result",
    "## Decision",
    "## Rollback Plan",
]

REQUIRED_PHRASES = [
    "Source SkillLens audit:",
    "Target files:",
]

FORBIDDEN_WEAKENING = [
    "disable leakage",
    "ignore leakage",
    "skip baseline",
    "promote without gate",
    "remove held-out",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a SkillOpt experiment note before accepting skill edits.")
    parser.add_argument("path")
    args = parser.parse_args()

    path = Path(args.path)
    if not path.exists():
        print(f"Missing SkillOpt note: {path}")
        return 1

    text = path.read_text(encoding="utf-8", errors="ignore")
    lower = text.lower()

    missing_headings = [heading for heading in REQUIRED_HEADINGS if heading not in text]
    missing_phrases = [phrase for phrase in REQUIRED_PHRASES if phrase not in text]
    forbidden = [phrase for phrase in FORBIDDEN_WEAKENING if phrase in lower]

    if missing_headings or missing_phrases or forbidden:
        print("SkillOpt preflight FAILED")
        if missing_headings:
            print("Missing headings:")
            for heading in missing_headings:
                print(f"  - {heading}")
        if missing_phrases:
            print("Missing required phrases:")
            for phrase in missing_phrases:
                print(f"  - {phrase}")
        if forbidden:
            print("Forbidden weakening phrases:")
            for phrase in forbidden:
                print(f"  - {phrase}")
        return 1

    if "TBD" in text:
        print("SkillOpt preflight WARNING: note still contains TBD markers")
        return 2

    print("SkillOpt preflight OK")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


