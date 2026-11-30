# ToonSprout daily run

This branch (`pipeline`) holds the tooling and the content inventory. Finished videos live on the `media` branch and are served from
`https://raw.githubusercontent.com/geenkid/toonsprout-videos/media/<series>/<file>.mp4`.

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
  - Do NOT add extra TikTok slots. On 2026-11-29 another session added 7:00 AM, 10:30 AM, 2:00 PM and 9:00 PM slots (8 posts/day, two series interleaved) without Hunter's approval, and that day's per-post views fell from ~250 (Nov 26-28) to ~30, with several posts at 0-1 views after 7-11 h. Max 4 TikTok posts/day in the 9/12/4/7 grid, one series at a time, unless Hunter approves a change in a project thread. The account is on Buffer's FREE plan (10 scheduled posts per channel); nothing has been upgraded.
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
- One series on the feed at a time. Interleaving two series (e.g. Headless Horseman and Sunshine Makers on the same day) splits the audience and makes every Part look like it is missing context.
- Watch retention, not just views: in the daily summary report each new post's average watch time as a % of its length. Posts under 10% (e.g. Caminandes: Gran Dillama 4.9 s of 142 s, Llama Drama 7.8 s of 75 s) mean the opening isn't working; re-cut the next parts so the first 3 s is the strongest moment.
- Finales get ~2.7x the views of Part 1s (avg 556 vs 203 on TikTok, Nov 24-29). For new series, open Part 1 on the most dramatic moment of the film (a 3-5 s flash-forward) before the story starts.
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
