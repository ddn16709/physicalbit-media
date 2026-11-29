# plan.md — @physicalbit, Dec 6 to Dec 23 2026

Written by `/ig-plan` on 2026-11-29. `/ig-reel` reads this to know what is next.
Times are Baghdad time. Nothing here is scheduled until the owner approves the
finished reel, caption and date.

## What the evidence says (thin, so read it that way)

- 3 published reels with data. Rainbow (light and colour) got 737 views and
  14 shares, about 3x the GPS and printer reels. One data point, not a rule,
  but it is the only signal, so the first new reel is a light-and-colour one.
- 45-51% of viewers leave in the first 3 seconds. The hook is the problem to
  fix, not the posting hour. Every hook below was scored with `hookscore.py`
  and all of them are STRONG (77.8 to 84.4) before a frame is drawn.
- Reel 009 is the first voiceover reel (IG Nov 30 10:00). Run `/ig-audit` on
  Dec 2 and compare its skip rate and watch time with the silent reels.

## The ideas, in production order

Each one: myth-buster first line, one sharp checkable number, a GUESS segment,
slow-mo pixel art, voiceover by Udem.

| # | reel | spoken hook (score) | on screen | the number | guess |
| --- | --- | --- | --- | --- | --- |
| 010 | Why the sky is blue | "The ocean doesn't paint your sky. Blue scatters 6x more." (84.4) | WHY IS THE SKY BLUE? | Blue light (450 nm) scatters about 6x more than red (700 nm): Rayleigh, 1/wavelength^4 | Why isn't the sky violet? (less violet in sunlight + eyes less sensitive to it) |
| 011 | Popcorn in slow-mo | "Your popcorn doesn't pop until 180 degrees." (81.4) | HOW DOES POPCORN POP? | Pops at about 180 C. The "pop" sound is steam escaping, not the shell cracking (Virot & Ponomarenko, 2015) | What makes the sound? A shell cracking / B steam escaping / C the kernel landing |
| 012 | 42 folds to the Moon | "Your paper only needs 42 folds to reach the Moon." (80.8) | FOLD PAPER 42 TIMES | 0.1 mm x 2^42 = about 440,000 km, past the Moon at 384,400 km. Record in real life: 12 folds (Gallivan, 2002) | How many folds to reach the Moon? A 42 / B 1,000 / C 1 million |
| 013 | Lightning | "You've already seen something hotter than the Sun's surface." (77.8) | HOW HOT IS LIGHTNING? | Air heats to about 30,000 C, about 5x the Sun's surface (NOAA). Thunder is that air exploding outward. 3 seconds of counting = about 1 km | Flash, then thunder 6 s later. How far? A 600 m / B 2 km / C 6 km |
| 014 | Plane cabin | "At 11 km, your cabin only feels like 2.4 km." (84.4) | WHY DO YOUR EARS POP? | Cruising at about 11 km, cabins are pressurised to at most 2,400 m (8,000 ft rule). The crisp bag puffs up for the same reason | Why does your crisp bag puff up on a plane? |
| 015 | Ice grows | "Your water actually grows 9% when it freezes." (77.8) | WHY DOES ICE FLOAT? | Ice is about 9% bigger than the water it came from, so it floats, lakes freeze top down, and pipes burst | Where do fish go when a lake freezes? |

Backlog, not ready yet:
- **Microwave** "Microwaves only get 2 cm into your food." (81.4). The depth
  varies with the food: sources range from about 1 to 4 cm. Use
  `{{check this number}}` until it is verified, then write the hook to the
  checked figure.
- **Light in water** "Light actually slows 25% in your glass of water." (81.4).
  True (n = 1.33), but it is too close to the rainbow reel, which reposts on
  TikTok Dec 5. Hold it until late December.
- **Your recorded voice** (45.0). The idea is good but the hook is weak. It
  needs a number before it is worth making.

## Proposed calendar

Slots follow `account.md` (re-timed to Metricool's best times on Nov 29):
Instagram Mon/Wed/Fri 10:00, TikTok 10:00 (Monday 18:00). The existing
queue now runs to IG Wed Dec 9 and TikTok Sat Dec 5.

| date | network | what |
| --- | --- | --- |
| Sun Dec 6 10:00 | TikTok | 007-blackhole. Already made, never posted on TikTok. Needs its TikTok caption approved |
| Thu Dec 10 10:00 | TikTok | 010 sky |
| Fri Dec 11 10:00 | IG | 010 sky |
| Sun Dec 13 10:00 | TikTok | 011 popcorn |
| Mon Dec 14 10:00 | IG | 011 popcorn |
| Tue Dec 15 10:00 | TikTok | 012 paper |
| Wed Dec 16 10:00 | IG | 012 paper |
| Thu Dec 17 10:00 | TikTok | 013 lightning |
| Fri Dec 18 10:00 | IG | 013 lightning |
| Sun Dec 20 10:00 | TikTok | 014 plane |
| Mon Dec 21 10:00 | IG | 014 plane |
| Tue Dec 22 10:00 | TikTok | 015 ice |
| Wed Dec 23 10:00 | IG | 015 ice |

Open question for the owner: TikTok has been daily. One new reel every 2
days keeps the quality up. Daily TikTok means either reposting older reels
on the gap days, or making twice as many.

## Engagement round

The skill wants 10 accounts a day (5 reach, 3 peers). No accounts are named
here, because they should come from research, not guesses. `/ig-viral` builds
that list with the owner's own browser.
