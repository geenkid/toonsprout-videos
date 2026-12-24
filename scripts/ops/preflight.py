#!/usr/bin/env python3
"""Check one inventory episode before it is scheduled. Exit code 0 = OK to schedule, 1 = do not schedule.

usage: preflight.py EPISODE_ID --platform tiktok|youtube --file LOCAL.mp4 --caption TEXT
                    [--title TEXT] [--inventory inventory.json] [--permissions records/permissions.json]

FAIL blocks scheduling. WARN needs a look but does not block. Watching a contact sheet and
listening to the audio is still a manual step (see RUNBOOK "Before anything is scheduled").
"""
import argparse, json, re, subprocess, sys

LIVE = ("published", "scheduled", "sent")
MIN_CREATOR_SECONDS = 25   # shorter clips are band edits or fragments, not stories
ORIGINAL_SECONDS = (35, 63)


def status(ep, platform):
    return str((ep.get(platform) or {}).get("status") or "")


def creator_of(ep):
    """Handle of the outside creator whose picture or voice is used, or None."""
    m = re.search(r"tiktok\.com/@([\w.]+)|youtube\.com/@([\w.-]+)", str(ep.get("source", "")))
    if m:
        return (m.group(1) or m.group(2)).lower()
    m = re.search(r"@([\w.]+)", f"{ep.get('series', '')} {ep.get('credit', '')}")
    return m.group(1).lower().rstrip(".") if m else None


def direction(ep, duration, platform):
    """Hunter's 2026-12-24 directions: only ToonSprout originals and approved creators' story videos go out."""
    if status(ep, platform).startswith("parked"):
        return [("FAIL", f"{ep['id']} is parked")]
    who = creator_of(ep)
    if ep.get("category") == "original":
        lo, hi = ORIGINAL_SECONDS
        if not lo <= duration <= hi:
            return [("FAIL", f"original is {duration:.1f} s, directions say 35-60 s")]
        return [("OK", f"original, {duration:.1f} s")]
    if not who or who == "toonsprout0" or not re.search(r"tiktok\.com/@|youtube\.com/@", str(ep.get("source", ""))):
        return [("FAIL", "not a ToonSprout original or a creator's own video (film clips and band edits are retired)")]
    if duration < MIN_CREATOR_SECONDS:
        return [("FAIL", f"{duration:.1f} s clip, not a story")]
    return [("OK", f"@{who} story, {duration:.1f} s")]


def rights(ep, platform, perms):
    who = creator_of(ep)
    if who and who != "toonsprout0":
        c = next((c for c in perms["creators"] if c["handle"].lower() == who), None)
        if not c:
            return [("FAIL", f"@{who} is not in the permission record")]
        out = []
        if c["status"] != "authorized":
            out.append(("FAIL", f"@{who} status is '{c['status']}'"))
        if c["platforms"].get(platform) != "yes":
            out.append(("FAIL", f"@{who}'s permission for {platform} is '{c['platforms'].get(platform, 'not stated')}'"))
        if not c["evidence"].get("copy_on_file"):
            out.append(("WARN", f"no copy of @{who}'s permission message on file"))
        if not ep.get("review"):
            out.append(("FAIL", "no 'review' note saying music, brands and other people's characters were checked"))
        return out or [("OK", f"@{who} is cleared for {platform}")]
    lic = str(ep.get("license", ""))
    if not lic or not ep.get("evidence"):
        return [("FAIL", "license or evidence is missing")]
    if re.search(r"BY-N[CD]|\bN[CD]\b", lic):
        return [("FAIL", f"license does not allow this use: {lic}")]
    if re.search(r"original toonsprout|CC BY|CC0|public domain", lic, re.I):
        return [("OK", lic)]
    return [("FAIL", f"license not recognized: {lic}")]


def duplicates(ep, platform, episodes):
    if status(ep, platform).startswith(LIVE):
        return [("FAIL", f"already {status(ep, platform)} on {platform}")]
    for o in episodes:
        if o is ep or not status(o, platform).startswith(LIVE):
            continue
        same_file = ep.get("file_url") and o.get("file_url") == ep["file_url"]
        # Film episodes share one source per series, so only a creator's source URL identifies a video.
        same_source = creator_of(ep) and ep.get("source") and o.get("source") == ep["source"]
        if same_file or same_source:
            return [("FAIL", f"same video as {o['id']}, already {status(o, platform)}")]
    return [("OK", "not used before")]


def order(ep, platform, episodes):
    part = ep.get("part")
    if not isinstance(part, int):
        return []
    if part == 1:
        return [("OK", "Part 1")]
    prev = [o for o in episodes if o.get("series") == ep.get("series") and o.get("part") == part - 1]
    if prev and status(prev[0], platform).startswith(LIVE):
        return [("OK", f"Part {part - 1} is already out or scheduled")]
    return [("FAIL", f"Part {part - 1} of {ep.get('series')} is not published or scheduled on {platform}")]


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def media(path):
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))
    v = next((s for s in p["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    dur, size = float(p["format"]["duration"]), int(p["format"]["size"])
    out = []
    if not v:
        return [("FAIL", "no video stream")]
    wh = (v["width"], v["height"])
    out.append(("OK" if wh == (1080, 1920) else "FAIL", f"{wh[0]}x{wh[1]}"))
    out.append(("OK" if size <= 100_000_000 else "FAIL", f"{size / 1e6:.1f} MB (limit 100)"))
    if dur > 180:
        out.append(("FAIL", f"{dur:.1f} s is too long for a Short"))
    else:
        out.append(("OK", f"{dur:.1f} s"))
    if not a:
        return out + [("FAIL", "no audio stream")]
    if a.get("duration") and v.get("duration"):
        gap = abs(float(a["duration"]) - float(v["duration"]))
        out.append(("OK" if gap <= 0.5 else "FAIL", f"audio and video lengths differ by {gap:.2f} s"))
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    mean = float(re.search(r"mean_volume: (-?[\d.]+|-inf)", log).group(1))
    out.append(("OK" if mean > -35 else "FAIL", f"mean volume {mean:.1f} dB"))
    return out


def text(platform, caption, title, ep):
    out = []
    tags = re.findall(r"#\w+", caption)
    out.append(("OK" if 3 <= len(tags) <= 5 else "FAIL", f"{len(tags)} hashtags (3-5)"))
    if len(caption) > 2200:
        out.append(("FAIL", "caption is over 2,200 characters"))
    if platform == "youtube":
        out.append(("OK" if title and len(title) <= 100 else "FAIL", f"title of {len(title or '')} characters (1-100)"))
    if isinstance(ep.get("part"), int) and (ep.get("total") or 2) > 1:
        want = rf"\b(part|ep\.?|episode)\s*{ep['part']}\b"
        found = re.search(want, f"{title or ''} {caption}", re.I)
        out.append(("OK" if found else "FAIL", f"episode number {ep['part']} {'is' if found else 'is not'} in the title or caption"))
    if platform == "tiktok":
        has = ep.get("cover_url") or ep.get("thumbnail_offset_ms") is not None or ep.get("cover")
        out.append(("OK" if has else "WARN", "cover frame set" if has else "no cover frame recorded, set thumbnailOffset when posting"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--platform", choices=["tiktok", "youtube"], required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--caption", required=True)
    ap.add_argument("--title")
    ap.add_argument("--inventory", default="inventory.json")
    ap.add_argument("--permissions", default="records/permissions.json")
    a = ap.parse_args()
    eps = json.load(open(a.inventory))["episodes"]
    perms = json.load(open(a.permissions))
    ep = next((e for e in eps if e["id"] == a.id), None)
    if not ep:
        sys.exit(f"FAIL {a.id} is not in the inventory")
    results = (direction(ep, seconds(a.file), a.platform) + rights(ep, a.platform, perms) + duplicates(ep, a.platform, eps) + order(ep, a.platform, eps)
               + media(a.file) + text(a.platform, a.caption, a.title, ep))
    for level, msg in results:
        print(f"{level:4} {msg}")
    failed = any(level == "FAIL" for level, _ in results)
    print("RESULT:", "do not schedule" if failed else "OK to schedule")
    sys.exit(failed)


if __name__ == "__main__":
    main()
