#!/usr/bin/env python3
"""Check whether a calendar edit lost any parts of one RRULE."""
import argparse
import json
import re
import sys

KEYS = set("""FREQ UNTIL COUNT INTERVAL BYSECOND BYMINUTE BYHOUR BYDAY
    BYMONTHDAY BYYEARDAY BYWEEKNO BYMONTH BYSETPOS WKST""".split())
WEEKDAYS = {"MO", "TU", "WE", "TH", "FR", "SA", "SU"}


def parts(raw):
    if not raw.isascii() or "\r" in raw or "\n" in raw or len(raw) > 4096:
        raise ValueError("expected one unfolded ASCII RRULE of at most 4096 characters")
    rule = {}
    for part in raw.strip().upper().removeprefix("RRULE:").split(";"):
        name, sep, value = part.partition("=")
        if not sep or name not in KEYS or name in rule:
            raise ValueError("unsupported or duplicate rule part")
        values = value.split(",")
        if not all(re.fullmatch(r"[A-Z0-9+-]+", item) for item in values):
            raise ValueError("empty or unsupported rule value")
        if name.startswith("BY"):
            value = ",".join(sorted(set(values)))
        elif len(values) != 1:
            raise ValueError("multiple values in a scalar rule part")
        rule[name] = value
    if rule.get("FREQ") not in (
        "SECONDLY", "MINUTELY", "HOURLY", "DAILY", "WEEKLY", "MONTHLY", "YEARLY"
    ):
        raise ValueError("missing or unsupported FREQ")
    if rule.get("WKST", "MO") not in WEEKDAYS:
        raise ValueError("unsupported WKST")
    for key in ("INTERVAL", "COUNT"):
        if key in rule:
            if not rule[key].isdigit() or int(rule[key]) < 1:
                raise ValueError(f"{key} must be positive")
            rule[key] = str(int(rule[key]))
    if "COUNT" in rule and "UNTIL" in rule:
        raise ValueError("a rule cannot contain both COUNT and UNTIL")
    rule.setdefault("INTERVAL", "1")
    rule.setdefault("WKST", "MO")
    return rule


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", help="original RRULE value")
    cli.add_argument("after", help="RRULE value exported after the edit")
    args = cli.parse_args()
    try:
        old, new = parts(args.before), parts(args.after)
    except ValueError as exc:
        print(f"rrule-delta: {exc}", file=sys.stderr)
        return 2
    changes = {key: {"before": old.get(key), "after": new.get(key)}
               for key in sorted(old.keys() | new.keys()) if old.get(key) != new.get(key)}
    print(json.dumps(changes, indent=2))
    return int(bool(changes))


if __name__ == "__main__":
    sys.exit(main())
