# physicalbit media

Reel videos for the @physicalbit Instagram and TikTok accounts: slow-motion
pixel-art animations of everyday physics. Files live in `reels/`.

## Instagram skills

The Instagram agent skill pack (MIT, by Jake Schincariol,
github.com/Jakeschincariol/instagram-agent-skill) is installed in
`.claude/skills/ig-*`: `/ig-reel`, `/ig-caption`, `/ig-human`, `/ig-plan`,
`/ig-viral`, `/ig-audit`, `/ig-carousel`, `/ig-story`, `/ig-profile`,
`/ig-comment`, `/ig-reply`, `/ig-dm`, `/ig-repurpose`.

Account data lives in `.claude/instagram/` (project-local, not `~/.claude`,
because cloud sessions start from a fresh home directory):

- `voice.md` - the account's voice. Every skill reads it first.
- `account.md` - Metricool brand id, timezone, posting slots, and exactly how
  to schedule a post.
- `log.md` - what has been published or scheduled. Append to it after every post.
- `swipe.md`, `plan.md` - written by `/ig-viral` and `/ig-plan` when they run.

Run the skill scripts with `python3 -I <path-to-script> <args>`.

## Publishing rule

Posting goes through the Metricool connector, following `account.md`.
Nothing is scheduled or published until the user has seen the final caption,
the video file and the date and said yes. Pull analytics from Metricool for
`/ig-audit` instead of asking for screenshots.
