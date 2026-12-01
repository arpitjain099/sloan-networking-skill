#!/usr/bin/env python3
"""LinkedIn invitation ledger for the sloan-networking skill.

Enforces the hard limit of 25 connection requests per calendar day (local
time), plus a rolling 7-day ceiling of 100 that keeps the account under
LinkedIn's own weekly limit. Standard library only; Python 3.8+.

Usage:
  ledger.py status  [--linkedin-today N]
  ledger.py claim   --name NAME --url PROFILE_URL [--linkedin-today N]
  ledger.py unclaim --url PROFILE_URL
  ledger.py log     [--days N]

Call `claim` BEFORE clicking Send. If it exits non-zero, do not send.
If the send then fails, call `unclaim` to give the slot back.

--linkedin-today is the number of invitations LinkedIn itself shows for
today (sent in the last 24 hours plus connected today). The ledger uses
whichever is higher, its own count or LinkedIn's, so invitations sent by
hand or from another device still count against the limit.

Exit codes: 0 ok, 2 bad usage, 3 limit reached, 4 already invited,
5 ledger file unreadable (nothing is sent until it is fixed).

Environment:
  SLOAN_NETWORKING_HOME  ledger directory (default ~/.sloan-networking)
  SLOAN_DAILY_LIMIT      lower the daily limit (it can never go above 25)
  SLOAN_NETWORKING_NOW   ISO timestamp to use as "now" (for tests)
"""

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta
from urllib.parse import urlsplit

HARD_DAILY_LIMIT = 25
WEEKLY_LIMIT = 100

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_LIMIT = 3
EXIT_DUPLICATE = 4
EXIT_CORRUPT = 5


class LedgerError(Exception):
    pass


def daily_limit():
    raw = os.environ.get("SLOAN_DAILY_LIMIT", "").strip()
    if not raw:
        return HARD_DAILY_LIMIT
    try:
        value = int(raw)
    except ValueError:
        return HARD_DAILY_LIMIT
    return max(0, min(value, HARD_DAILY_LIMIT))


def now():
    raw = os.environ.get("SLOAN_NETWORKING_NOW", "").strip()
    if raw:
        return datetime.fromisoformat(raw)
    return datetime.now()


def ledger_path():
    home = os.environ.get("SLOAN_NETWORKING_HOME") or os.path.join(
        os.path.expanduser("~"), ".sloan-networking"
    )
    return os.path.join(home, "linkedin-ledger.json")


def normalize_url(url):
    url = (url or "").strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/").lower()
    return host + path


def load():
    path = ledger_path()
    if not os.path.exists(path):
        return {"version": 1, "entries": []}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
            raise ValueError("unexpected structure")
        for entry in data["entries"]:
            datetime.fromisoformat(entry["ts"])
        return data
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise LedgerError(
            "Ledger file %s is unreadable (%s). Not sending anything until it is "
            "fixed or moved aside." % (path, exc)
        )


def save(data):
    path = ledger_path()
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".ledger-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def summarize(data, linkedin_today=0):
    current = now()
    today = current.date()
    week_start = current - timedelta(days=7)
    entries = data["entries"]
    ledger_today = sum(
        1 for e in entries if datetime.fromisoformat(e["ts"]).date() == today
    )
    last_7_days = sum(
        1 for e in entries if datetime.fromisoformat(e["ts"]) > week_start
    )
    limit = daily_limit()
    used_today = max(ledger_today, max(0, int(linkedin_today or 0)))
    remaining_today = max(0, limit - used_today)
    remaining_week = max(0, WEEKLY_LIMIT - last_7_days)
    return {
        "date": today.isoformat(),
        "daily_limit": limit,
        "ledger_today": ledger_today,
        "linkedin_today": max(0, int(linkedin_today or 0)),
        "used_today": used_today,
        "remaining_today": remaining_today,
        "last_7_days": last_7_days,
        "weekly_limit": WEEKLY_LIMIT,
        "remaining_week": remaining_week,
        "can_send": min(remaining_today, remaining_week),
    }


def emit(obj):
    print(json.dumps(obj, indent=2))


def cmd_status(args):
    emit(summarize(load(), args.linkedin_today))
    return EXIT_OK


def cmd_claim(args):
    data = load()
    key = normalize_url(args.url)
    if not key:
        emit({"ok": False, "error": "A LinkedIn profile URL is required."})
        return EXIT_USAGE
    for entry in data["entries"]:
        if entry.get("key") == key:
            emit({
                "ok": False,
                "error": "Already invited %s on %s. Not sending again."
                % (entry.get("name") or key, entry["ts"][:10]),
            })
            return EXIT_DUPLICATE
    summary = summarize(data, args.linkedin_today)
    if summary["remaining_today"] <= 0:
        emit(dict(summary, ok=False, error="Daily limit of %d reached. Stop for today."
                  % summary["daily_limit"]))
        return EXIT_LIMIT
    if summary["remaining_week"] <= 0:
        emit(dict(summary, ok=False, error="Rolling 7-day limit of %d reached. Wait a few days."
                  % WEEKLY_LIMIT))
        return EXIT_LIMIT
    data["entries"].append({
        "ts": now().isoformat(timespec="seconds"),
        "name": args.name,
        "url": args.url.strip(),
        "key": key,
    })
    save(data)
    after = summarize(data, args.linkedin_today)
    emit(dict(after, ok=True, claimed=args.name))
    return EXIT_OK


def cmd_unclaim(args):
    data = load()
    key = normalize_url(args.url)
    today = now().date()
    for i in range(len(data["entries"]) - 1, -1, -1):
        entry = data["entries"][i]
        if entry.get("key") == key and datetime.fromisoformat(entry["ts"]).date() == today:
            del data["entries"][i]
            save(data)
            emit(dict(summarize(data), ok=True, released=entry.get("name")))
            return EXIT_OK
    emit({"ok": False, "error": "No claim for that URL today."})
    return 1


def cmd_log(args):
    data = load()
    since = now() - timedelta(days=args.days)
    rows = [e for e in data["entries"] if datetime.fromisoformat(e["ts"]) > since]
    emit({"since": since.date().isoformat(), "count": len(rows),
          "entries": [{"ts": e["ts"], "name": e.get("name"), "url": e.get("url")} for e in rows]})
    return EXIT_OK


def build_parser():
    parser = argparse.ArgumentParser(description="LinkedIn invitation ledger (25 per day).")
    sub = parser.add_subparsers(dest="command")
    sub.required = True

    p = sub.add_parser("status", help="Show today's usage and what is left.")
    p.add_argument("--linkedin-today", type=int, default=0)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("claim", help="Reserve one invitation slot before sending.")
    p.add_argument("--name", required=True)
    p.add_argument("--url", required=True)
    p.add_argument("--linkedin-today", type=int, default=0)
    p.set_defaults(func=cmd_claim)

    p = sub.add_parser("unclaim", help="Give back a slot when a send failed.")
    p.add_argument("--url", required=True)
    p.set_defaults(func=cmd_unclaim)

    p = sub.add_parser("log", help="List recent invitations.")
    p.add_argument("--days", type=int, default=7)
    p.set_defaults(func=cmd_log)
    return parser


def main(argv=None):
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_USAGE if exc.code else EXIT_OK
    try:
        return args.func(args)
    except LedgerError as exc:
        emit({"ok": False, "error": str(exc)})
        return EXIT_CORRUPT


if __name__ == "__main__":
    sys.exit(main())
