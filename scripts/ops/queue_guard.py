#!/usr/bin/env python3
"""Find scheduled TikTok posts that don't follow Hunter's directions, whichever task made them.

usage: queue_guard.py QUEUE.json [--inventory inventory.json] [--permissions records/permissions.json]

QUEUE.json is the saved result of Buffer list_posts for toonsprout0 with status scheduled and first 100.
Every line starting with "DRAFT <post id>" must be moved to draft (edit_post saveToDraft true).
Exit code 0 = queue is clean, 1 = something to move, 2 = the list can't be trusted.
"""
import argparse, datetime, json, os, sys
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preflight import direction, order, rights

TOONSPROUT = "6b05c0f28541f09ecb8c900c"
SLOTS = {12: "original", 19: "any", 21: "creator"}  # ET hour -> what belongs there
ET = ZoneInfo("America/New_York")


def problems(post, episodes, perms, taken):
    video = next((a for a in post.get("assets") or [] if a.get("type") == "video"), None)
    if not video:
        return ["no video"]
    ep = next((e for e in episodes if (e.get("tiktok") or {}).get("buffer_post_id") == post["id"]), None) \
        or next((e for e in episodes if e.get("file_url") and e["file_url"] == video.get("source")), None)
    if not ep:
        return ["not in the inventory"]
    duration = ((video.get("video") or {}).get("durationMs") or 0) / 1000
    out = [m for level, m in direction(ep, duration, "tiktok") + rights(ep, "tiktok", perms)
           + order(ep, "tiktok", episodes) if level == "FAIL"]
    if ep.get("file_url") and video.get("source") != ep["file_url"]:
        out.append("video file is not the one in the inventory")
    due = datetime.datetime.fromisoformat(post["dueAt"].replace("Z", "+00:00")).astimezone(ET)
    kind = "original" if ep.get("category") == "original" else "creator"
    if due.minute or SLOTS.get(due.hour) not in ("any", kind):
        out.append(f"{due:%a %b %d %H:%M} ET is not a slot for this kind of video")
    for key, what in ((("episode", ep["id"]), "episode"), (("slot", due), "slot")):
        if key in taken:
            out.append(f"same {what} as post {taken[key]}")
        else:
            taken[key] = post["id"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queue")
    ap.add_argument("--inventory", default="inventory.json")
    ap.add_argument("--permissions", default="records/permissions.json")
    a = ap.parse_args()
    # A saved tool result can have a second JSON value (rate limits) after the list.
    text = open(a.queue).read()
    data, _ = json.JSONDecoder().raw_decode(text[text.index("{"):])
    if "edges" not in data or (data.get("pageInfo") or {}).get("hasNextPage"):
        print("STOP the queue file is not a complete list_posts result")
        sys.exit(2)
    episodes = json.load(open(a.inventory))["episodes"]
    perms = json.load(open(a.permissions))
    posts = [e["node"] for e in data["edges"]]
    posts = sorted((p for p in posts if p["channelId"] == TOONSPROUT and p["status"] == "scheduled"), key=lambda p: p["dueAt"])
    bad, taken = 0, {}
    for p in posts:
        why = problems(p, episodes, perms, taken)
        bad += bool(why)
        print(f"DRAFT {p['id']} {p['dueAt']} {'; '.join(why)}" if why else f"OK    {p['id']} {p['dueAt']}")
    print(f"RESULT: {len(posts)} scheduled, {bad} to move to draft")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
