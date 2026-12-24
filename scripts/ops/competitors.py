#!/usr/bin/env python3
"""Weekly competitor check: re-measure each creator's latest public videos.

usage: competitors.py CREATORS.json OUT.json [--ytdlp yt-dlp] [--previous LAST.json] [--videos 15]

CREATORS.json is a list of {"handle", "platform", "profile_url"}. Everything written here was read from the public
profile on the day of the run. A profile that cannot be read is listed with its error and no numbers.
"""
import argparse, concurrent.futures, datetime, json, re, statistics, subprocess, urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US"}


def page(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def number(s):
    """'1.2M' or '1.2 million' -> 1200000. YouTube shows rounded counts, so these are rounded too."""
    m = re.match(r"([\d.,]+)\s*(thousand|million|billion|[KMB])?", s)
    mult = {None: 1, "K": 1e3, "M": 1e6, "B": 1e9, "thousand": 1e3, "million": 1e6, "billion": 1e9}
    return round(float(m.group(1).replace(",", "")) * mult[m.group(2)]) if m else None


def measure_youtube(url, n):
    """Shorts come from the channel's public Shorts feed (exact views and dates, latest 15); subscribers from its page."""
    h = page(url)
    cid = re.search(r'"(?:externalId|channelId)":"UC([\w-]{22})"', h)
    if not cid:
        raise RuntimeError("no channel id on the page")
    root = ET.fromstring(page(f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{cid.group(1)}"))
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
    es = [{"url": f"https://www.youtube.com/shorts/{e.findtext('y:videoId', None, ns)}", "title": e.findtext("a:title", None, ns),
           "timestamp": datetime.datetime.fromisoformat(e.findtext("a:published", None, ns)).timestamp(),
           "view_count": int(e.find(".//m:statistics", ns).get("views"))} for e in root.findall("a:entry", ns)][:n]
    subs = re.search(r"([\d.,]+(?:[KMB]| (?:thousand|million|billion))?) subscribers", h)
    return {"entries": es, "channel_follower_count": number(subs.group(1)) if subs else None}


def measure_tiktok(url, ytdlp, n):
    p = subprocess.run([ytdlp, "-J", "--flat-playlist", "--playlist-end", str(n), url], capture_output=True, text=True, timeout=120)
    if p.stdout.strip() in ("", "null"):
        raise RuntimeError((p.stderr.strip().splitlines() or ["empty answer"])[-1])
    d = json.loads(p.stdout)
    try:
        m = re.search(r'"followerCount":(\d+)', page(url))
        d["channel_follower_count"] = int(m.group(1)) if m else None
    except OSError:
        d["channel_follower_count"] = None
    return d


def measure(c, ytdlp, n):
    url = c["profile_url"].rstrip("/")
    if c["platform"] == "youtube" and not url.endswith("/shorts"):
        url += "/shorts"
    out = {k: c.get(k) for k in ("handle", "platform", "profile_url", "niche")}
    try:
        if c["platform"] == "youtube":
            d = measure_youtube(url, n)
        else:
            d = measure_tiktok(url, ytdlp, n)
    except Exception as e:  # one unreadable profile must not stop the other 49
        return {**out, "error": f"{type(e).__name__}: {e}"[:200]}
    if not d.get("entries"):
        return {**out, "error": "no videos could be read"}
    es = [e for e in d["entries"] if e.get("view_count") is not None]
    stamps = sorted(e["timestamp"] for e in es if e.get("timestamp"))
    top = max(es, key=lambda e: e["view_count"], default=None)
    out.update(followers=d.get("channel_follower_count"), videos_read=len(es),
               median_recent_views=statistics.median([e["view_count"] for e in es]) if es else None,
               median_duration_s=statistics.median([e["duration"] for e in es if e.get("duration")] or [0]) or None)
    if c["platform"] == "tiktok":
        stamps = stamps[3:]  # up to 3 pinned videos sit at the top of a profile and can be months old
    if len(stamps) > 1:
        span = stamps[-1] - stamps[0]
        out["posts_per_week"] = round((len(stamps) - 1) * 7 * 86400 / span, 1) if span else None
        out["last_post"] = datetime.datetime.fromtimestamp(stamps[-1], datetime.timezone.utc).date().isoformat()
    if top:
        out["top_recent"] = {"url": top.get("url") or top.get("webpage_url"), "views": top["view_count"], "title": (top.get("title") or "")[:120]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("creators")
    ap.add_argument("out")
    ap.add_argument("--ytdlp", default="yt-dlp")
    ap.add_argument("--previous")
    ap.add_argument("--videos", type=int, default=15)
    a = ap.parse_args()
    creators = json.load(open(a.creators))
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda c: measure(c, a.ytdlp, a.videos), creators))
    if a.previous:
        old = {(r["platform"], r["handle"]): r for r in json.load(open(a.previous))["creators"]}
        for r in rows:
            p = old.get((r["platform"], r["handle"]), {})
            if r.get("median_recent_views") and p.get("median_recent_views"):
                r["change_vs_last"] = round(r["median_recent_views"] / p["median_recent_views"] - 1, 3)
    rows.sort(key=lambda r: -(r.get("median_recent_views") or 0))
    json.dump({"checked_on": datetime.date.today().isoformat(), "creators": rows}, open(a.out, "w"), indent=1, ensure_ascii=False)
    for r in rows:
        print(r["platform"], r["handle"], r.get("median_recent_views"), r.get("posts_per_week"), r.get("change_vs_last"), r.get("error", ""))


if __name__ == "__main__":
    main()
