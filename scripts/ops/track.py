#!/usr/bin/env python3
"""Store per-video performance from Windsor and compare content types.

usage: track.py [--tiktok tiktok.json] [--youtube youtube.json] [--out records/performance.json] [--csv records/performance.csv]

The inputs are saved get_data results ({"data": [...]}), with the fields listed in RUNBOOK "Performance tracking".
Each run updates the latest numbers and adds one snapshot per video per day, so growth over time is kept even though
Windsor's trial only reaches back 30 days. Metrics a platform does not return stay empty; nothing is estimated.
"""
import argparse, collections, csv, datetime, json, os, statistics
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
METRICS = ["views", "avg_watch_s", "completion_rate", "avg_viewed_share", "likes", "comments", "shares", "favorites", "new_followers"]
CSV_COLS = ["platform", "video_id", "url", "published_et", "category", "creator", "title", "duration_s"] + METRICS + ["updated"]


def load(path):
    if not path:
        return []
    raw = open(path).read()
    d, _ = json.JSONDecoder().raw_decode(raw[raw.index("{"):])
    if "data" not in d:
        raise SystemExit(f"{path}: no data ({str(d)[:200]})")
    return d["data"]


def when(s):
    t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)).astimezone(ET)


def category(text, dur):
    """creator = full authorized creator video, band = 5-6 s film clip, original = ToonSprout story, film = licensed film episode."""
    t = text.lower()
    if dur is not None and dur < 8:
        return "band", "larpniverse"
    if "blender" in t or "cc by" in t or "public domain" in t:
        return "film", None
    if "voice: @larpniverse" in t or "larpniverse" in t:
        return "creator", "larpniverse"
    if "original toonsprout" in t or "toonsprout original" in t:
        return "original", None
    return "other", None


def tiktok_rows(data):
    for r in data:
        if not r.get("video_id"):
            continue
        cat, who = category(r.get("video_caption") or "", r.get("video_duration"))
        yield {"platform": "tiktok", "video_id": r["video_id"], "url": f"https://www.tiktok.com/@toonsprout0/video/{r['video_id']}",
               "published": when(r["video_create_datetime"]), "category": cat, "creator": who,
               "title": (r.get("video_caption") or "").split("\n")[0][:120], "duration_s": r.get("video_duration"),
               "m": {"views": r.get("video_views_count"), "avg_watch_s": r.get("video_average_time_watched"),
                     "completion_rate": r.get("video_full_watched_rate"), "likes": r.get("video_likes"),
                     "comments": r.get("video_comments"), "shares": r.get("video_shares"),
                     "favorites": r.get("video_favorites"), "new_followers": r.get("video_new_followers")}}


def youtube_rows(data):
    for r in data:
        if not r.get("video") or r.get("privacy_status") != "public":
            continue
        cat, who = category(f"{r.get('video_title', '')} {r.get('video_description', '')}", None)
        yield {"platform": "youtube", "video_id": r["video"], "url": f"https://www.youtube.com/watch?v={r['video']}",
               "published": when(r["published_at"]), "category": cat, "creator": who, "title": (r.get("video_title") or "")[:120],
               "duration_s": None,
               "m": {"views": r.get("video_view_count"), "avg_watch_s": r.get("average_view_duration"),
                     "avg_viewed_share": r.get("average_view_percentage"), "likes": r.get("video_like_count"),
                     "comments": r.get("video_comment_count"), "shares": r.get("shares"), "new_followers": r.get("subscribers_gained")}}


def summary(videos, now):
    """Only videos at least 24 h old, so new posts do not drag a group down."""
    groups = collections.defaultdict(list)
    for v in videos:
        if (now - datetime.datetime.fromisoformat(v["published_et"])).total_seconds() >= 86400:
            groups[(v["platform"], v["category"])].append(v)
            hour = datetime.datetime.fromisoformat(v["published_et"]).strftime("%-I %p")
            if v["platform"] == "tiktok" and v["category"] in ("creator", "original"):
                groups[("tiktok " + v["category"] + " by hour", hour)].append(v)
    out = []
    for (a, b), vs in sorted(groups.items()):
        col = lambda k: [v["latest"][k] for v in vs if v["latest"].get(k) is not None]
        views = sum(col("views"))
        out.append({"group": a, "type": b, "videos": len(vs), "views": views,
                    "median_views": statistics.median(col("views")) if col("views") else None,
                    "median_watch_s": round(statistics.median(col("avg_watch_s")), 1) if col("avg_watch_s") else None,
                    "median_completion": round(statistics.median(col("completion_rate")), 3) if col("completion_rate") else None,
                    "likes_per_1k": round(1000 * sum(col("likes")) / views, 1) if views else None,
                    "shares_per_1k": round(1000 * sum(col("shares")) / views, 2) if views else None,
                    "follows_per_1k": round(1000 * sum(col("new_followers")) / views, 2) if views else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiktok")
    ap.add_argument("--youtube")
    ap.add_argument("--out", default="records/performance.json")
    ap.add_argument("--csv", default="records/performance.csv")
    a = ap.parse_args()
    now = datetime.datetime.now(ET)
    today = now.date().isoformat()
    store = json.load(open(a.out)) if os.path.exists(a.out) else {"videos": {}}
    n = 0
    for r in list(tiktok_rows(load(a.tiktok))) + list(youtube_rows(load(a.youtube))):
        m = {k: r["m"].get(k) for k in METRICS if r["m"].get(k) is not None}
        key = f"{r['platform']}:{r['video_id']}"
        old = store["videos"].get(key, {"history": {}})
        hist = old["history"]
        hist[today] = {k: m[k] for k in ("views", "likes", "new_followers") if k in m}
        store["videos"][key] = {**{k: r[k] for k in ("platform", "video_id", "url", "category", "creator", "title", "duration_s")},
                                "published_et": r["published"].isoformat(), "latest": m, "updated": today, "history": hist}
        n += 1
    vids = sorted(store["videos"].values(), key=lambda v: v["published_et"], reverse=True)
    store["updated"] = now.isoformat(timespec="seconds")
    store["summary"] = summary(vids, now)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(store, open(a.out, "w"), indent=1, ensure_ascii=False)
    with open(a.csv, "w", newline="") as f:
        w = csv.DictWriter(f, CSV_COLS)
        w.writeheader()
        for v in vids:
            w.writerow({**{k: v.get(k) for k in CSV_COLS}, **v["latest"]})
    print(f"{n} videos updated, {len(vids)} on record")
    for s in store["summary"]:
        print(" | ".join(f"{k} {v}" for k, v in s.items()))


if __name__ == "__main__":
    main()
