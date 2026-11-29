# account.md — how @physicalbit publishes

The `ig-*` skills write. This file says where their output goes for this
account. Posting goes through **Metricool**, and only after the user approves.

## The account

| field | value |
| --- | --- |
| Metricool brand | `physicalbit` |
| Metricool brand id (`blogId`) | `8380134` |
| Networks connected | Instagram `@physicalbit`, TikTok `@physicalbit` |
| Timezone | `Asia/Baghdad` (all times below are Baghdad time) |
| Video files | `reels/NNN-topic-v2.mp4` in this repo (1080x1920, 28-42 s). Use the `-v2` file: it has side safe margins for tall phones. |
| Public media URL | `https://raw.githubusercontent.com/ddn16709/physicalbit-media/<branch>/reels/<file>`. The repo is public, so a pushed working branch works as well as `main`. Metricool copies the file to its own storage (`static.metricool.com`) when the post is created, so the URL only has to work at that moment. |

## Posting slots

Set from Metricool's best-time data on 2026-11-29 (`getBestTimeToPostByNetwork`,
Baghdad time). Re-check it once a month.

- **Instagram Reel:** 10:00 on Monday, Wednesday and Friday. 10:00 is the
  peak hour on every day of the week (11:00 is second). Saturday and Sunday
  get about half the weekday activity (Sun 10:00 = 2,582 vs Fri 10:00 =
  6,734), so a reel that lands on a weekend moves to the next weekday.
- **TikTok:** daily at 10:00, except Monday at 18:00 (Monday's peak:
  1,096 vs 1,089 at 10:00). Wednesday to Friday are the strongest days, and
  Saturday and Sunday run about 60% of them.
- The skill pack's own rule still applies: the first two seconds matter far
  more than the hour.

## Caption style per network

- **Instagram:** one myth-buster line, then optionally a share ask
  ("Send this to the friend who loves space."), blank line, 4 hashtags.
- **TikTok:** "How X works, in slow motion." + the fact + a guess question,
  blank line, 4 hashtags ending in `#learnontiktok`. TikTok also needs a
  `title`.

## How to schedule, once approved

Only after the user has seen the **final caption, the file and the date**
and said yes (for example "yes", "انشر", "اعتمد"):

1. `getScheduledPosts` for that week, so nothing gets double-booked.
2. `createScheduledPost` with `blogId: 8380134` and copy the settings the
   account already uses:

```json
{
  "providers": [{"network": "instagram"}],
  "text": "<caption from /ig-caption>",
  "media": ["https://raw.githubusercontent.com/ddn16709/physicalbit-media/main/reels/<file>-v2.mp4"],
  "publicationDate": {"dateTime": "YYYY-MM-DDT10:00:00", "timezone": "Asia/Baghdad"},
  "autoPublish": true,
  "draft": false,
  "videoCoverMilliseconds": 3000,
  "instagramData": {"type": "REEL", "showReelOnFeed": true, "isAiGenerated": false}
}
```

   For TikTok use `providers: [{"network": "tiktok"}]` with
   `tiktokData: {"privacyOption": "PUBLIC_TO_EVERYONE", "title": "<short title>"}`.
   **Voiceover reels** (009 on) use an AI voice, so set
   `"isAiGenerated": true` in `instagramData` and `"isAigc": true` in
   `tiktokData`. Set `videoCoverMilliseconds` to a moment when the title
   card is fully typed (about 2000 for reel 009).
3. Add a row to `log.md` (date, network, file, hook formula, first line, Metricool post id).
4. Give the user the `plannerUrl` from the response.

Never schedule anything without that explicit yes. A draft in Metricool
(`"draft": true`) is fine when the user asks for one.

## Analytics for /ig-audit

Pull it from Metricool rather than asking the user to paste screenshots:
`getAnalyticsDataByMetrics` with `brandId: 8380134` and the Instagram Reels
fields: `IGRE02` date, `IGRE03` caption, `IGRE06` url, `IGRE23` views,
`IGRE11` reach, `IGRE10` likes, `IGRE07` comments, `IGRE12` saves,
`IGRE21` shares, `IGRE24` average watch time, `IGRE30` skip rate.
