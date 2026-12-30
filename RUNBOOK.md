# ToonSprout daily run

This branch (`pipeline`) holds the tooling and the content inventory. Finished videos live on the `media` branch and are served from
`https://raw.githubusercontent.com/geenkid/toonsprout-videos/media/<series>/<file>.mp4`.

## STOP: what may be posted to ToonSprout (Hunter, 2026-12-24; applies to every task and session)

Only two kinds of video go on `toonsprout0` or the ToonSprout YouTube channel:
1. **ToonSprout originals** in the blocky 3D style (Sprout Town now): 35-60 s, high-pitched narration, big synced captions, hook in the first 2 s, a twist, episode number in the title or caption.
2. **Approved creators' own story videos**, under the rules in "Content mix".

**Retired, never make or schedule again:** the 6-second "huss" band edits (`huss_<film>_N.mp4`), clips and episodes cut from Blender or public-domain films, and the flat 2D "In This Town Part 1/2". On 2026-12-24 a Sprite Fright band edit still went out at 4 PM because an old rule allowed one a day; Hunter flagged it as not following the directions.

Only the "ToonSprout daily video run" schedules ToonSprout posts. Any other task, including "MindGlitch + ToonSprout daily content and analytics", must leave ToonSprout alone even if its own prompt says to fill empty slots. An empty slot is intentional.

### Queue guard (first and last step of every daily run)
1. Buffer `list_posts` for channel `6b05c0f28541f09ecb8c900c`, status `scheduled`, `first: 100`; save the result to a file.
2. `python3 -I scripts/ops/queue_guard.py FILE`. It checks every queued post against the inventory, the directions, the permission record, the slots and the episode order, whichever task made it.
3. Move each post it prints as `DRAFT` to draft: `edit_post` with `saveToDraft: true`. Don't delete it and don't move it to another day. If it printed STOP, fetch the list again.
4. Run it again until it says 0 to move. Name anything it caught, and which task made it, in the report.

## CONTENT MIX (since 2026-12-24, overrides everything below)

Hunter (2026-12-24): "Use approved creator videos alongside original ToonSprout content." This replaces "only @larpniverse". The rest of HUSS-ONLY MODE (its steps, skip rules, no reposts) still applies. Film episodes stay parked.

**Slots (ET).** An empty slot is better than a repost or an unapproved video.

| Slot | TikTok | YouTube |
|---|---|---|
| 12 PM | next original ToonSprout episode | next original ToonSprout episode |
| 4 PM | nothing (band edits retired 2026-12-24) | |
| 7 PM | approved creator video; an original if none is ready | |
| 9 PM | second approved creator video, by a different creator (test from 2026-12-25); empty if none is ready | |

- **Originals** are `episodes` with `"category": "original"` and status `rendered`. Post parts in order.
- **Creator videos** need the creator in `records/permissions.json` with status `authorized` and that platform set to `yes`. `not stated` is not a yes: @larpniverse is cleared for TikTok only until Hunter confirms YouTube.
- **Creator rotation (since 2026-12-24, 50 approved creators):** the full list is `records/permissions.json`. This replaces the "@larpniverse only" lines, the listing in step 3 and the 12 PM / 7 PM repost slots under HUSS-ONLY MODE.
  1. Run `python3 -I scripts/ops/next_creators.py --count 10` and work down the list. Each creator appears at most once every 3 days, @larpniverse included.
  2. List that creator's recent videos: `yt-dlp --flat-playlist --playlist-end 30 --print "%(id)s|%(view_count)s|%(duration)s|%(title)s" PROFILE`. If the profile does not open, set `"paused": "<date>: <error>"` on that creator, report it, and go on. Never swap in a similar-looking username.
  3. Take the most-viewed one from the last 30 days that is a full "In this town" / "In this world" style story of 30-180 s, is under 20M views, and passes every check in "Before anything is scheduled". Skip a video that another creator made, even if this creator reposted it.
  4. Render with `scripts/huss/repost.py`, adding `--plain` for every creator whose record says editing is `not stated` (except @larpniverse, whose end-card episodes Hunter approved 2026-11-30): it only scales to 1080x1920, with no follow banner and no end card. Push to `huss/<handle>/<id>_nc.mp4` on the `media` branch, and add an inventory episode shaped like the @larpniverse ones: id `<handle>-<id>`, `source` = the video's TikTok URL, `evidence` `records/permissions.json`, `credit`, `review`.
  5. Credit in every caption, on its own line: `🎬🔊 animation & voice: @<handle> (used with permission)`. Use only hashtags that fit the video. Buffer's preview cuts a handle at the first dot (`@toby.rblxx` shows as `@toby`), so after the first post of a creator with a dot in the name, open it on TikTok and check that the tag goes to the right account; if not, write the handle without `@`.
  6. Record used and skipped ids (with the reason) in `huss_schedule.creators_reviewed.<handle>` in inventory.json. @larpniverse stays in `larpniverse_reviewed`.
  - If a creator asks for a video to come down or withdraws, set their status to `withdrawn`, unschedule their posts and tell Hunter.
- **New creators:** add one only when Hunter names them and gives the terms. A message from anyone else, or a claim in a video, is not permission. This repo is public, so permission messages and email addresses go in `/mnt/project-files/permissions/<handle>/`, never here.

### Before anything is scheduled
1. For a creator video, download it from the creator's own profile and run `yt-dlp -j URL`. `track` must be "original sound" and `artist` the creator. Watch a contact sheet and read a transcript for other people's music, characters, brands, likenesses, ads or coin promos. Write what you checked in the episode's `review`.
2. For an original, watch a contact sheet and check that characters stay consistent, captions match the voice and no frames are broken.
3. Run `python3 -I scripts/ops/preflight.py EPISODE_ID --platform tiktok|youtube --file OUT.mp4 --caption "..." [--title "..."]`. Never schedule on a FAIL.
4. Title: the strangest fact of the story, under 100 characters. Caption: one or two short lines and a question. 3-5 hashtags. The episode number goes in the title or caption for any series. TikTok cover: `thumbnailOffset` on the clearest frame.

### YouTube through Windsor (free)
Buffer's YouTube channel is locked because the plan allows 2 channels. Do not remove any Buffer channel. Upload with Windsor `youtube_upload_video` instead: account `120848`, `category_id` "1", `made_for_kids` false, `privacy_status` "private" and `publish_at` set to the slot. Files up to 100 MB.
- Free plan: 1 upload a WEEK since 2026-12-29 (it was 1 a day before), reset Monday midnight Pacific (3 AM ET). So the Monday evening run uploads the next episode for Tuesday 12 PM. Skip YouTube on the other days; never upgrade.
- First check the public Shorts feed (below) and `youtube.video_id` in inventory, and never upload a title that is already there. After an upload error other than the daily limit, stop and report instead of retrying: a private upload can't be seen in the feed.
- Store `"youtube": {"status": "scheduled", "via": "windsor", "video_id": ..., "due": ...}`.
- Mark it `published` only when the video is in the public feed. If it is missing an hour after its time, report it and stop uploading.
- `in-this-town-1` (`bdoW4A2IzSU`) went public 2026-12-24. Next: Sprout Town in order, starting with `sprouttown-1`. `in-this-town-2` is parked: it is flat 2D and does not match the directions.

### Performance tracking (every run)
Windsor's trial ended 2026-12-24. Its free plan reads only 1 account, so with TikTok and YouTube both connected `get_data` is paused. Don't upgrade, and don't deselect an account unless Hunter picks that. Free sources:
1. TikTok counts: `yt-dlp -J --flat-playlist https://www.tiktok.com/@toonsprout0 > tt.json`
2. TikTok average watch time: Buffer `list_posts` (status sent, `includeMetrics`, last 30 posts), result saved to a file.
3. YouTube: `curl "https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH0TY1EZrEvoBvpowytWHwlg" > yt.xml`. A video in this feed is public, so this also confirms uploads.
4. `python3 -I scripts/ops/track.py --tiktok-public tt.json --buffer FILE --youtube-feed yt.xml` updates `records/performance.json` and `.csv`.
5. `python3 -I scripts/ops/tracker_xlsx.py /mnt/project-files/tracking/toonsprout_tracker.xlsx` (needs openpyxl) refreshes the spreadsheet Hunter reads.
6. Followers in total: `"followerCount"` on the public profile page. Completion rate and new followers per video are not available from these sources; older values stay with their date. Never estimate them.

If Windsor reads work again, use `--tiktok` / `--youtube` with `get_data` results (`date_preset` `last_29dT`; `tiktok_organic`: video_id, video_create_datetime, video_caption, video_duration, video_views_count, video_likes, video_comments, video_shares, video_favorites, video_average_time_watched, video_full_watched_rate, video_new_followers).

### Weekly review (its own scheduled task)
1. `python3 -I scripts/ops/competitors.py /mnt/project-files/research/creators.json records/competitors/DATE.json --previous LAST.json --ytdlp PATH`. If `creators.json` is missing, report that and do only steps 3-5.
2. Read the top recent video of the 10 creators whose median views rose most: hook, length, theme. Add new creators to `creators.json` only with a working profile link and measured numbers.
   `change_vs_last` compares the latest 15 videos, so for channels that post daily it mostly shows how new those videos are. Before calling a creator or theme rising, also check follower growth and which topics beat that channel's own median.
3. Compare our groups in `records/performance.json`: median views, watch time, completion, follows per 1,000 views, and results by hour. Ignore a group with fewer than 5 videos.
4. Change at most one or two things a week (hook, length, slot, theme) so the effect can be seen. Write them in `records/changes.md` with the date, the reason and the number to watch, and record how the last change did.
5. Report what changed and why.

## HUSS-ONLY MODE (since 2026-12-01; "Content mix" above wins where they differ)

Hunter: "Only post huss huss huss videos." Story episodes (Blender films, public-domain cartoons) had dropped to 0-2 views since Nov 29 while huss posts kept getting views. Until Hunter says otherwise:

- ToonSprout (TikTok `toonsprout0`, YouTube `ToonSprout`) posts **only** huss / "In this town" episodes made from @larpniverse's own videos (animation + voice, permission in `media/huss/LICENSE.md`), via `scripts/huss/repost.py` (see "@larpniverse animation episodes"). Other creators only after Hunter names them and they're recorded in `records/permissions.json`.
- **Do not** render, schedule or pick new story episodes. The "Story selection", "Genres and sources" and render.py sections are paused. Already-rendered story episodes are marked `parked` in inventory.json; leave them.
- **Never touch** the `think_twice1234` TikTok channel in the same Buffer org (separate project).
- **Slots:** TikTok 12:00 PM and 7:00 PM ET while there is a backlog of usable episodes; 1 a day at 7 PM when there isn't. Use 9 AM / 4 PM too (max 4/day) only if more than 6 days of unscheduled episodes are ready. **Never repost** an episode already posted, and don't fill slots by reposting. Fewer posts is fine.
- **YouTube:** same episodes, max 2/day with the rolling-24 h rule ("Slots" below). The Buffer YouTube channel is locked (3 channels on a 2-channel plan) as of 2026-12-01, so skip YouTube until it unlocks.
- **Band edits (6 s film clips with the huss hook): RETIRED 2026-12-24. Never make or schedule one.** They got 0.25 new followers per 1,000 views and ~4 s watch time, against 1.3 and ~19 s for creator stories (Dec 3-13).
- **Reposts go at 7 PM ET first** (Dec 3-13 avg 575 views at 7 PM vs 165 at 12 PM). Use 12 PM only when 2+ unscheduled reposts are ready.
- **Supply:** @larpniverse posts about one video a day and roughly 60% are usable, so expect about 1 new huss episode a day. `huss_schedule.larpniverse_reviewed` in inventory.json lists every video already used or skipped (with reason).

### Each day (huss-only)
1. `git pull`; read `inventory.json`.
2. Check yesterday's posts in Buffer (`get_post`), mark `published` + link, handle errors. Pull stats as before.
3. List @larpniverse's videos: `yt-dlp --flat-playlist --print "%(id)s|%(view_count)s|%(duration)s|%(title)s" https://www.tiktok.com/@larpniverse` (yt-dlp in a venv). New = not in `larpniverse_reviewed.used` or `.skipped`.
4. For each new one: download, make a contact sheet, skip if it uses others' IP (named characters/brands/games), someone else's music, crypto/memecoin promos, edgy topics, or is a music/dance clip with no story; record the skip reason. Otherwise `python3 -I scripts/huss/repost.py ID.mp4 ID_nc.mp4` and push both to `media/huss/larpniverse/`.
5. Run the queue guard (top of this file).
6. Schedule usable episodes into the next free 7 PM ET TikTok slot (12 PM only when 2+ are ready; up to 3 days ahead), caption style: `In this town, <tease>... huss huss huss. <question> 👇 Follow for more In This Town stories #inthistown #husshusshuss #roblox #animation #fyp` + newline + `🎬🔊 animation & voice: @larpniverse (used with permission)`, video `thumbnailOffset: 1000`. Check `list_posts` first (no duplicates).
7. Commit inventory and post the summary (what was scheduled, how many days of huss posts are queued, any skips, followers gained since yesterday).

## Accounts

- Buffer organization "My organization" (id `6b05bed28cc521b0525e124d`), free plan.
  - TikTok `toonsprout0`: channel `6b05c0f28541f09ecb8c900c`
  - YouTube `ToonSprout`: channel `6b05c12c8541f09ecb8c91f2`
- Windsor.ai for Social Media: analytics backup (YouTube upload exists but YouTube rate-limited it on 2026-11-24).

## Hard rules

1. Licensing: only CC BY / public domain / creator-authorized. Record license + evidence URL in `inventory.json` before editing. Every post carries the credit line.
2. Order: never schedule Part N on a channel before Part N-1 is scheduled earlier on that channel. Finish a series before starting the next.
3. No duplicates: before creating a post, `list_posts` for the channel (scheduled + sent) and skip if the same episode is there.
4. Mark `published` only when Buffer `get_post` shows status `sent` with an `externalLink`. On `error`, read the error, fix, retry once, then report.
5. Do not spend money, change plans, or post anything not in the inventory.

## Slots (America/New_York, use the correct -05:00 / -04:00 offset)

- TikTok: 9:00 AM, 12:00 PM, 4:00 PM, 7:00 PM (4 a day; 7 PM evening slot added 2026-11-28 as a test, Hunter approved).
  - From 2026-11-29 the owner's daily routine targets 8 TikTok posts/day. Extra slots added on top of the four: 7:00 AM, 10:30 AM, 2:00 PM, 9:00 PM. Two series can run in parallel (one in the 9/12/4/7 slots, one in the extra slots); the paid plan lifted the 10-scheduled-post cap. At 8/day the channel uses about 8 rendered episodes a day, so render a new story every run. Compare 7 PM posts' views/follows against the other slots in the daily summary after a week.
- YouTube: 9:00 AM and 12:00 PM only. Buffer refused a 3rd YouTube post in one day ("maximum YouTube allows in a day (2)"). If that limit lifts, add 4:00 PM.
  - The YouTube limit is a ROLLING 24 h window and Buffer sends a few minutes late, so a plain 9 AM + 12 PM every day fails (failed 11-25 and 11-26). Rule: each YouTube post must be more than 24 h after the YouTube post two before it. With the 9 AM / 12 PM slots that is the repeating pattern "9+12, 12, 9" (4 posts per 3 days). See `youtube_spacing_rule` in inventory.json.
- Buffer free plan: at most 10 scheduled posts per channel. TikTok at 4/day: fill up to 10 scheduled (about 2.5 days ahead), never more. YouTube: keep 3 days ahead.
- So each daily run needs 4 new TikTok episodes ready: keep at least 8 rendered-but-unscheduled TikTok episodes in the inventory (render the next story when fewer remain).

## Each day

1. `git pull` this branch. Read `inventory.json`.
2. Check yesterday's posts in Buffer (`get_post`); set status `published` + link, or handle errors.
3. Pull stats (`get_post includeMetrics` / `get_aggregated_post_metrics`) into `stats`. Add `"fetched_at": "<ISO time>"` to each snapshot so views per hour is exact.
4. Run `python3 -I scripts/trending.py inventory.json --write`. This scores every post and stores the `trending` block (see "Story selection").
5. If fewer than 8 unscheduled rendered episodes remain, pick the next story by trending score (see "Story selection"): download, confirm license, plan cuts at scene changes (`ffmpeg ... select='gt(scene,0.3)'`) and subtitle gaps, 50-90 s each, end on a cliffhanger, make a cover with `scripts/cover.py` and render with `scripts/render.py --cover` (see "Follow prompts and covers"), push mp4s + cover PNGs to `media`, add episodes to the inventory. Add the new series to `series_meta` with its tags and `accent` colour.
6. Fill free slots up to 3 days ahead per channel, in order.
7. Commit `inventory.json` and post a short summary in the project thread (what was scheduled, any errors, the top 3 posts by trending score, and which story is next and why).

## Story selection (trending score)

```
trending_score = 0.65 x percentile(views_per_hour)
               + 0.25 x percentile(like_rate)
               + 0.10 x percentile(share_rate)
```

`scripts/trending.py` computes it per post. Percentiles are within one platform. `views_per_hour` uses the stats snapshot nearest 48 h after posting, `like_rate` = reactions / views, `share_rate` = shares / views. A platform is ignored for picks until its best post has 50+ views (YouTube is ignored for now). 50 means "average for this channel".

How to use it:

1. **Which story next.** Take the top *unblocked* entry of `trending.queue_ranking`. Each queue entry has `tags`; a tag's score blends the measured average of posts with that tag and the starting guess in `tag_priors` (the guess counts as 5 posts, so real data takes over quickly). Licensing and the series-order rule still come first. If the top entry's host is refused, mark it `blocked` with the date and take the next.
2. **Finding new stories.** When fewer than 3 unblocked entries are left, look for more CC BY / public-domain animated films whose tags match the top 3 tags in `trending.tags`, record license evidence, give them `tags`, and add them to `source_queue`. Favour: funny animals, comedy, spooky/creature stories, no-dialogue films (work with sound off and in any language). Avoid surreal/abstract films unless their measured score rises.
3. **Which moment opens an episode.** The top posts so far are finales and reveal moments (Sintel 5, Sprite Fright 3). Plan cuts so each part opens on action or a question within 3 s, and ends just before a reveal.
4. **Hooks and captions.** Copy the style of the 3 highest-scoring posts' hooks (short, a question or a threat, under 8 words). Captions end with a question that invites comments plus "Follow for Part N+1".
5. **Low scorers.** If a series' first 2 parts both score under 30 on TikTok, finish it (no orphan parts) but drop tags it shares with nothing that scores well from the next pick.
6. **Order of episodes inside a series never changes**, and no duplicates, whatever the score.

## Growth rules (from Nov 2026 research)

- Shorter parts: 50-90 s. Average watch time on our 90-178 s parts is only 10-34 s; short-form data shows 30-60 s videos finish most often, and more, shorter parts give more cliffhangers and more posts per film.
- First 3 s decide retention: no intros; hook text on screen in the first second; something changes on screen every 3-5 s.
- Keep burned-in captions (most viewers watch muted).
- Keep the gap between parts of a series at 1-3 days (current schedule already does this).
- Things Hunter can do by hand (the API can't): pin Part 1 of the current series on the TikTok profile, and reply to comments.

## Follow prompts and covers (every episode, from 2026-11-28)

Hunter's goal is followers, not just views. Every new episode gets all of this; `render.py` + `cover.py` do it automatically:

- **Cover / profile grid.** `scripts/cover.py` makes a 1080x1920 branded cover: series title at the top, the most colourful sharp frame from the part in the middle (or `--at SECONDS` to pick a better moment, e.g. the scariest frame for a spooky Part 1), a big yellow `PART n` badge, `of N` / `FINALE`, and the line `TOONSPROUT · CLASSIC CARTOON STORIES` in the series accent colour. All text sits inside the centre 3:4 area the TikTok grid shows. Same layout for every series so the grid looks like one channel; the accent colour changes per series (`series_meta.<series>.accent`).
- The cover is baked into the video as its first 3 frames (0.125 s). When creating the TikTok post, set the video asset `metadata.thumbnailOffset: 0` so Buffer/TikTok uses it as the cover. YouTube Shorts chooses its own thumbnail (Buffer can't set one for Shorts); the cover frame is still frame 0.
- **First second:** hook text on screen immediately (question or threat, under 8 words).
- **Progress bar** (thin yellow line at the bottom) so viewers see the part is short and stay.
- **Halfway follow nudge:** yellow pill for 3 s at 50%: "Follow so you don't miss Part n+1" (finale: "Follow for a new story every day").
- **Cliffhanger end card:** the last frame freezes for 2.5 s, dimmed, with "TO BE CONTINUED..." + "FOLLOW for PART n+1" + "Tap + on our profile picture →". Finale: "THE END" + "FOLLOW for a new story every day". So cut each part *just before* a reveal.
- **Captions:** burned-in subtitles whenever an SRT exists. Speech-to-text is still blocked (huggingface.co refused), so prefer films with no dialogue, music-driven cartoons, or ones with SRT files.
- **Post text:** one-line tease + question for comments + "Follow for Part n+1 👀" + 3-5 hashtags (#cartoon #animation #classiccartoons + genre tag, e.g. #spooky #halloween #fantasy). Every post text carries the credit line.
- Episodes rendered before 2026-11-28 (Sintel, Sprite Fright, Big Buck Bunny, Caminandes, Elephants Dream) don't have these; don't re-render them, just let them finish.

## Genres and sources

Rotate genres so the channel isn't one note, then let the trending score decide which genres get more series: spooky/creepy classics, fantasy, funny animals, comedy/slapstick, adventure, weird/silent oddities, and seasonal (Christmas in December, Halloween in October).

Safe sources (Hunter suggested posting anything with a credit; Claude explained on 2026-11-28 that a credit doesn't give rights and copyrighted clips get muted/struck, so the license rule stays):
- Blender open movies (CC BY).
- US public domain: everything published 1930 or earlier, plus 1930s-50s cartoons whose copyright wasn't renewed (Ub Iwerks ComiColor, Van Beuren Rainbow Parade, Fleischer Color Classics, Famous Studios Noveltoons, etc.).
- Skip anything built on a still-trademarked character (Superman, Popeye, Betty Boop, Casper, Felix, Mickey, Bugs/Looney Tunes, Rudolph), anything Disney even if PD (Content ID claims), and archive.org items mislabelled as public domain (modern TV shows, Disney/Pixar, anime).
- Silent films need a sound bed; a modern score uploaded with a silent film may be copyrighted. Only use a film's own audio if it is from the original release.
- Network: Hunter set the cloud environment to unrestricted internet access on 2026-11-28, so any archive.org storage host, Hugging Face (Whisper models for subtitles) and other film sources work. Find items with `archive.org/advancedsearch.php` (e.g. `collection:classic_cartoons AND licenseurl:*publicdomain*`), then `archive.org/metadata/<id>` for files.
- Subtitles: for dialogue films, `pip install faster-whisper` and transcribe to SRT (model `small` or `medium`, English), check a few lines by eye, then pass the SRT to render.py.

## render.py

```
python3 -I scripts/cover.py SRC START END "TITLE" n N OUT_cover.png --accent RRGGBB [--at SECONDS]
python3 -I scripts/render.py SRC SRT START END "TITLE" "PART n of N" "Hook|line 2" "Credit line" OUT.mp4 --cover OUT_cover.png
```

1080x1920, blurred background, burned subtitles, hook text for the first 3.5 s, progress bar, halfway follow nudge, 2.5 s end card, cover as the first frames, H.264 capped at 3.5 Mbps so files stay under 100 MB (an ~85 s part is ~40 MB). Use an empty SRT file for films with no dialogue. Final video length = END - START + 2.6 s. Look at a few frames (cover, 1 s, halfway, end card) before pushing.

## Huss huss huss trend edits (RETIRED 2026-12-24, kept for reference only: do not make these)

Hunter asked ToonSprout to join the TikTok "huss huss huss" / "In this town everybody goes out partying except me" trend. The edits are ~6 s meme cuts of our licensed films timed to the original hook audio.

- **Audio rights:** the hook is @larpniverse's original sound. On 2026-11-30 Hunter reported that @larpniverse texted permission for ToonSprout to use their sounds (record in `media/huss/LICENSE.md`). Use only the stored hook (`media/huss/hook_larpniverse.m4a`, first 4.5 s). Never use other creators' audio or AI voice clones. Every post text credits `🔊 sound: @larpniverse (used with permission)` plus the film credit.
- **Footage:** CC BY / public-domain films only, 1080p sources (low-res public-domain prints look bad at 9:16 crops). Arc: a crowd/party shot ("in this town everybody goes out partying"), a lonely hero ("except me"), then one cut per "huss" (5 quick close-ups, the last one longest), and a 1.3 s "follow @toonsprout0 for more" end card.
- **Render:** write a spec (see `scripts/huss/specs/*.json`) and run `python3 -I scripts/huss/huss_edit.py SPEC SOURCE_VIDEO hook_larpniverse.m4a OUT.mp4`. Shot durations must stay 1.40 / 0.93 / 0.30 / 0.40 / 0.23 / 0.27 / 0.90 / 1.30 s so cuts land on the beats. Check a contact sheet (`ffmpeg -vf fps=3,scale=150:-1,tile=9x2`) for scene cuts inside a shot and captions covering faces before pushing to `media/huss/`.
- **Post text:** `in this town everybody goes out partying except me <emoji> huss huss huss #hussHussHuss #inthistown #<film> #cartoon #animation #fyp` + newline + credits. TikTok only (YouTube is locked in Buffer). Video asset `thumbnailOffset: 500`.
- **Schedule:** see `huss_schedule` in inventory.json (slot choice pending with Hunter as of 2026-11-30). Huss edits count toward the 4-a-day TikTok total.

### Storytime episodes (RETIRED 2026-12-24: film footage, do not make these)
Hunter's references are ~75-90 s "In this town…" storytimes: one narrator, word-by-word captions with a yellow keyword, "HUSS!" pops, twist ending. ToonSprout version: a full @larpniverse story audio (with permission) re-cut over one licensed film.
1. Download the story: `yt-dlp -o story.mp4 https://www.tiktok.com/@larpniverse/video/<id>` (install yt-dlp in a venv). Only @larpniverse stories are covered by the permission.
2. Word timings: `python -I scripts/huss/words.py story.wav words.json` (16 kHz mono wav; faster-whisper small.en).
3. Shot list: `[audio_time, source_seconds, crop_x]` per beat, one cut per "huss" (see `scripts/huss/stories/bbb_party.json`). Keep each character on one animal (e.g. Kevin = the bird). Check a contact sheet of every shot's first frame for empty or blocked frames.
4. Render: `python3 -I scripts/huss/storytime.py SPEC SOURCE story.mp4 words.json OUT.mp4` (adds the follow end card and credit line).
5. Post text credits `🔊 story & voice: @larpniverse (used with permission)` + film credit.

### @larpniverse animation episodes (default from 2026-11-30 12:22 PM ET)
Hunter reported that @larpniverse also gave permission to use their "huss huss" character animation, and asked that huss episodes use it from now on, with the sound matching the animation. So episodes are now @larpniverse's own "In this town" videos (picture and sound stay in sync as published), with ToonSprout additions:
1. `yt-dlp -o ID.mp4 https://www.tiktok.com/@larpniverse/video/ID` (no-watermark 720p file).
2. `python3 -I scripts/huss/repost.py ID.mp4 OUT.mp4` upscales to 1080x1920 and adds a 1.6 s follow end card. No credit line in the video: on 2026-11-30 Hunter said the permission doesn't require one.
3. Push to `media/huss/larpniverse/ID.mp4`. Post text keeps a short `🎬🔊 animation & voice: @larpniverse` mention unless Hunter says to drop it.
4. Other creators: Hunter says other creators with the same animation style have also given permission. Only use an account after Hunter names it and it's recorded in `media/huss/LICENSE.md`.
- Skip videos built on other people's IP or music (e.g. Tung Tung Tung, Fortnite pirate token, the "Golden Tree" song video, edgy ones such as "Chicago ahh town" and "hypergamy"). Don't repost the 91M-view party original (7707635922652630285); it's too widely seen.
- Ready on media (not yet posted unless inventory says so): 7711816396260064525 (people disappeared), 7710222607064288542 (haunted farmhouse), 7709956179715230989 (Checkmate), 7710334846748429599 (Promises), 7707058457534369037 (Showers cost millions).
- Watch reach: TikTok can limit reposted content as "unoriginal". If views stay low, add more ToonSprout value (hook card, commentary) or go back to the licensed-film recuts.

## Sprout Town originals (since 2026-12-24)

Hunter asked on 2026-12-24 for original animated stories beside authorized creator videos. **Sprout Town** is ToonSprout's own connected blocky 3D series (inventory `series: "Sprout Town"`, `category: "original"`). Season 1 is ep 1-8 (last one posts Jan 1); season 2 is ep 9-16 and takes the TikTok 12 PM ET slot from Jan 2, 2027, one a day (YouTube follows in order once it reaches ep 8). **Season 3 test (from the 2026-12-27 review):** make 2 of its 8 episodes a "kid opens a business" story with the usual rule hook, so they can be compared with the other 6 (see `records/changes.md`). Post in order, one at a time, with the caption from inventory and the cover at `thumbnail_offset_ms`. The world, fixed character looks, writing rules and build steps are in `scripts/blocky/README.md`.
