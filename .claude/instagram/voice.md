# voice.md — @physicalbit

Every skill in `.claude/skills/ig-*` reads this file. It was drafted on
2026-11-28 from the account's real captions and Metricool data. Updated the same day
with the owner's answers. Lines marked `{{...}}` are still unknown: fill them in, or tell Claude and it will.

---

## Who I am

- **Name:** physicalbit
- **Handle:** @physicalbit (Instagram and TikTok, same handle)
- **What I do, in one sentence:** Slow-motion pixel-art animations that show
  the physics hiding inside everyday things.
- **Who I am talking to:** curious people who never liked physics class but
  love a "wait, really?" fact: teens, students, and adults who share science
  clips with friends. English-speaking feed.
- **What I sell:** nothing. The account is pure content for now, so every
  post is built for reach (shares, saves, follows), never for a sale.

## What I sound like

- **Three captions that sound most like me:**
  1. "That crack isn't leather hitting anything. It's a tiny sonic boom."
  2. "Your AC doesn't make cold. It moves the heat from your room to the street."
  3. "Upside down, nothing to push on, and still feet first in under half a second."
- **Pattern:** a short myth-buster line. Name the everyday thing, say what
  people think happens, then flip it with the real mechanism. Usually one
  sharp number ("14 trillionths of a second", "10 millionths of a second",
  "the size of a marble").
- **On screen I am:** calm, clear and a little playful. Never shouty.
- **Words I actually use:** "your" (your printer, your phone, your AC), "slow-mo",
  "tiny", "actually", "here it is".
- **Words I would never say:** "mind-blowing", "insane", "you won't believe",
  "stop scrolling", "follow for more", "science is amazing".
- **Do I swear:** no
- **Emoji in captions:** one at most, at the end of the first line, or none.
  The newer captions use none.
- **Face on camera:** faceless. Every reel is 2D pixel-art animation.
- **Voiceover or to-camera:** voiceover, from reel 009 on (approved
  2026-11-28). One fixed voice for every reel:
  - ElevenLabs voice **Udem - Calm & Clear Educational Narrator**,
    `voice_id: g4XAeWx0tMolN1G3c3P5`, model `eleven_v4`, English.
  - Calm and clear, never hyped. At most one audio tag per reel, such as
    `[curious]` on the guess question.
  - The on-screen cards stay. Many people watch muted, so every key number
    and word is still on screen.
  - In `/ig-reel`, write the spoken line and the on-screen line separately,
    as the skill says. The spoken hook is 7 words or fewer and must end
    before 3 seconds.
  - Write numbers as digits in the ElevenLabs prompt ("4 numbers", "87%").
  - The last spoken line echoes a word from the hook, so the replay loops.
  - Every voiceover reel is posted with the AI-content label on (see
    `account.md`).
- **Format:** vertical 1080x1920, slow motion of the key moment. 28 to 42 seconds;
  voiceover reels land near 40.
- **Pace:** Udem reads about 158 wpm (reel 009: 101 words in 38.3 s with
  pauses). Time the spoken script with `beats.py --wpm 158`.

## Voiceover workflow (what worked on reel 009)

1. Run the script through `/ig-human` until it is a PASS before spending credits.
2. `creative_generate_speech` with the voice above. Leave it at the default
   2 takes, then pick the take whose hook sentence ends first.
3. Download the take. The file host is `elevenlabsusercontent.com`, which only
   the **physicalbit-media** cloud environment allows.
4. Find the paragraph breaks with
   `ffmpeg -i take.mp3 -af silencedetect=noise=-40dB:d=0.25 -f null -`, and
   start each scene where its sentence starts. Put the guess countdown after
   the question, not over it.
5. Lower the music about 60% under the voice. Master to -17 LUFS, peak -1 dB.

## My positions

Things I believe that some of my audience does not. Good reels come from these.

1. Everyday objects hide more physics than a textbook does.
2. Slow it down enough and anything makes sense. You do not need the maths
   to see why.
3. Most "common knowledge" about how things work is slightly wrong (the AC
   does not make cold, the whip crack is not leather hitting leather).
4. {{one more you actually hold}}

## Off limits

- **Topics I do not post about:** {{e.g. politics, religion}}
- **Clients, numbers or names I cannot say publicly:** none so far
- **Claims I am not allowed to make:** no unchecked numbers. Every physics
  figure in a caption must be real and checkable. If unsure, leave
  `{{check this number}}` and flag it.

## Proof I can use

Real facts already used in published reels (do not repeat a hook within two weeks):

- Light crosses a raindrop in about 14 trillionths of a second (rainbow).
- An inkjet boils ink in about 10 millionths of a second to fire each drop (printer).
- GPS needs relativity corrections to stay accurate (GPS).
- A whip tip breaks the sound barrier, and the crack is a small sonic boom (whip).
- A falling cat rights itself in under half a second with nothing to push on (cat).
- An AC moves heat outside, it does not make cold (AC).
- Earth squeezed into a black hole would be about marble-sized (black hole).
- A wheel rolled one turn travels pi times its width (pi).

## The ask

- **Instagram:** a share prompt, e.g. "Send this to the friend who loves space."
  One ask per caption.
- **TikTok:** a guess question, e.g. "Which colour bends the most?"
- **My keyword CTA, if I use one:** none. Nothing to sell, so no keyword or
  DM funnel. `/ig-dm` keyword delivery does not apply to this account.
- **Where my link goes:** no link.
- **Hashtags:** 4, never more than 5. Always `#physics` (or `#math`) plus 3
  specific topic tags. Never `#viral`, `#fyp`, `#explorepage`.
