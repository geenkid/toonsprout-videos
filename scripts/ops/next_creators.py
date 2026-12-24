#!/usr/bin/env python3
"""Whose video goes next: approved creators in posting order.

usage: next_creators.py [--platform tiktok] [--count 10] [--gap-days 3]
                        [--inventory inventory.json] [--permissions records/permissions.json]

Creators who posted with us least recently come first (never used = first). Ties go to the higher measured
median views in the permission record, then to list order. Anyone used within --gap-days is left out.
"""
import argparse, datetime, json, re

LIVE = ("published", "scheduled", "sent")


def creator_of(ep):
    """Creator whose own video was reposted. Band edits only use @larpniverse's hook sound, so they don't count."""
    m = re.search(r"tiktok\.com/@([\w.]+)", str(ep.get("source", "")))
    return m.group(1).lower() if m else None


def when(ep, platform):
    p = ep.get(platform) or {}
    for k in ("due", "publish_at", "sent_at", "published_at"):
        if p.get(k):
            return datetime.datetime.fromisoformat(str(p[k]).replace("Z", "+00:00")).date()
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", choices=["tiktok", "youtube"], default="tiktok")
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--gap-days", type=int, default=3)
    ap.add_argument("--inventory", default="inventory.json")
    ap.add_argument("--permissions", default="records/permissions.json")
    a = ap.parse_args()
    last = {}
    for ep in json.load(open(a.inventory))["episodes"]:
        who, day = creator_of(ep), when(ep, a.platform)
        if who and day and str((ep.get(a.platform) or {}).get("status")).startswith(LIVE):
            last[who] = max(day, last.get(who, day))
    cutoff = datetime.date.today() - datetime.timedelta(days=a.gap_days)
    rows = [c for c in json.load(open(a.permissions))["creators"]
            if c["status"] == "authorized" and c["platforms"].get(a.platform) == "yes" and not c.get("paused")
            and last.get(c["handle"].lower(), datetime.date.min) < cutoff]
    rows.sort(key=lambda c: (last.get(c["handle"].lower(), datetime.date.min), -(c.get("median_views") or 0)))
    for c in rows[:a.count]:
        print(f"@{c['handle']}\t{c['profile']}\tlast used: {last.get(c['handle'].lower(), 'never')}\tmedian views: {c.get('median_views') or 'not measured'}")


if __name__ == "__main__":
    main()
