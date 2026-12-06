"""Make a content-free reproduction fixture from a WhatsApp text export."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re

DATE = r"[0-9]{1,4}[./-][0-9]{1,2}[./-][0-9]{1,4}"
TIME = r"[0-9]{1,2}:[0-9]{2}(?::[0-9]{2})?(?:\s*[AP]M)?"
STAMP = rf"{DATE}[, ]\s*{TIME}"
ANDROID = re.compile(rf"^{STAMP}\s+-\s+(.*)$", re.I)
IOS = re.compile(rf"^\[{STAMP}\]\s+(.*)$", re.I)
DIRECTION_MARKS = str.maketrans("", "", "\ufeff\u200e\u200f\u061c")


@dataclass
class Record:
    actor: str | None
    line_count: int = 1


def fixture(source: str) -> dict:
    """Return only sequence, sender order, event kind and line counts."""
    people = {}
    rows = []
    skipped_prefix = 0
    for original in source.splitlines():
        line = original.translate(DIRECTION_MARKS)
        match = IOS.fullmatch(line) or ANDROID.fullmatch(line)
        if match:
            payload = match[1]
            name, separator, _ = payload.partition(": ")
            actor = None
            if separator and name.strip():
                # Never emit the original sender or the alias map.
                key = name.strip()
                actor = people.setdefault(key, f"person-{len(people) + 1}")
            rows.append(Record(actor))
        elif rows:
            rows[-1].line_count += 1
        elif line.strip():
            skipped_prefix += 1
    if not rows:
        raise ValueError("no supported timestamped records found")
    return {
        "format": "chat-fixture/v1",
        "ignored_prefix_lines": skipped_prefix,
        "participants": len(people),
        "records": [
            {"seq": number, "kind": "message" if row.actor else "system",
             "actor": row.actor, "line_count": row.line_count}
            for number, row in enumerate(rows, 1)
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="UTF-8 text export, without media")
    args = parser.parse_args(argv)
    try:
        output = fixture(args.export.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        # Avoid reflecting private filenames or malformed input in logs.
        parser.exit(2, "chat-fixture: could not read a supported UTF-8 export\n")
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
