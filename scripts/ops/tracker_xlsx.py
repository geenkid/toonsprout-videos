#!/usr/bin/env python3
"""Write the tracker spreadsheet Hunter reads: permissions, approved and skipped videos, posts with results, summary.

usage: tracker_xlsx.py OUT.xlsx   (run from the repo root; needs openpyxl)
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def sheet(wb, name, header, rows, widths, formats=None):
    ws = wb.create_sheet(name)
    ws.append(header)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F6F54")
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(c.value, str) and c.value.startswith("https://"):
                c.hyperlink = c.value
                c.font = Font(color="0563C1", underline="single")
            if formats and c.column in formats:
                c.number_format = formats[c.column]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def main():
    inv = json.load(open("inventory.json"))
    perms = json.load(open("records/permissions.json"))
    perf = json.load(open("records/performance.json"))
    wb = Workbook()
    wb.remove(wb.active)

    names = {"creator": "Creator stories", "band": "6-second film clips", "film": "Film episodes", "original": "ToonSprout originals", "other": "Other"}
    rows = [[s["group"], names.get(s["type"], s["type"])] + [s[k] for k in
            ("videos", "views", "median_views", "median_watch_s", "median_completion", "likes_per_1k", "shares_per_1k", "follows_per_1k")]
            for s in perf["summary"]]
    sheet(wb, "Summary", ["Group", "Type or hour (ET)", "Videos", "Total views", "Median views", "Median watch (s)", "Median completion",
                          "Likes per 1,000 views", "Shares per 1,000 views", "New followers per 1,000 views"], rows,
          [30, 24] + [14] * 8, {4: "#,##0", 5: "#,##0", 7: "0.0%"})

    ps = sorted(perf["videos"].values(), key=lambda v: v["published_et"], reverse=True)
    rows = [[v["published_et"][:16].replace("T", " "), v["platform"], names.get(v["category"], v["category"]), v["title"], v["url"], v["duration_s"]]
            + [v["latest"].get(k) for k in ("views", "avg_watch_s", "completion_rate", "likes", "comments", "shares", "favorites", "new_followers")]
            + [v["updated"], v.get("carried_from", {}).get("completion_rate")] for v in ps]
    sheet(wb, "Posts and results", ["Published (ET)", "Platform", "Type", "Title or caption", "Link", "Length (s)", "Views", "Average watch (s)",
                                    "Completion rate", "Likes", "Comments", "Shares", "Favorites", "New followers", "Numbers from", "Completion and followers from, if older"], rows,
          [17, 10, 20, 60, 34, 10, 10, 12, 12, 8, 10, 8, 10, 10, 13, 20], {6: "0", 7: "#,##0", 8: "0.0", 9: "0.0%"})

    rows = [["@" + c["handle"], c["status"], c["authorized_on"], c["evidence"]["type"], "yes" if c["evidence"]["copy_on_file"] else "no", c["covers"],
             c["platforms"].get("tiktok"), c["platforms"].get("youtube"), c["editing"], c["monetization"], c["attribution"], c["profile"]]
            for c in perms["creators"]]
    sheet(wb, "Permissions", ["Creator", "Status", "Date", "How permission was given", "Copy on file", "Covers", "TikTok", "YouTube", "Editing",
                              "Monetization", "Credit", "Profile"], rows, [16, 13, 12, 34, 10, 40, 11, 12, 34, 14, 40, 38])

    rows = []
    for e in inv["episodes"]:
        if not e["id"].startswith("larpniverse-") and e.get("category") != "creator":
            continue
        t, y = e.get("tiktok") or {}, e.get("youtube") or {}
        rows.append(["approved", e.get("title"), e.get("source"), t.get("status"), (t.get("due") or "")[:16].replace("T", " "), t.get("link"),
                     y.get("status"), e.get("review") or "checked before this record began"])
    skipped = inv["huss_schedule"]["larpniverse_reviewed"]["skipped"]
    rows += [["skipped", None, f"https://www.tiktok.com/@larpniverse/video/{k}", None, None, None, None, why] for k, why in skipped.items()]
    sheet(wb, "Creator videos reviewed", ["Decision", "Title", "Original", "TikTok", "TikTok slot (ET)", "Our post", "YouTube", "Review note"], rows,
          [11, 38, 40, 12, 18, 40, 26, 60])
    wb.save(sys.argv[1])


if __name__ == "__main__":
    main()
