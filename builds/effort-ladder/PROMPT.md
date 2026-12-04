# Effort ladder: "Claude Builds Bit's Game at Every Effort Level"

Same prompt, four time limits: **1 minute, 10 minutes, 1 hour, overnight.** Bit plays every version; each rung becomes a Short; the overnight build is the reveal.

## Plan

| When | What |
| --- | --- |
Moved back a week on 4 Dec (no Mac that day), so there's time to do it properly.

| When | What |
| --- | --- |
| Fri 11 Dec, 7pm | Rungs 1–3 (1 min, 10 min, 1 hour), each in a fresh Claude Code session and its own folder. Screen-record each run with a stopwatch on screen. |
| Fri 11 Dec, ~11pm | Start rung 4 (overnight): `caffeinate -dis` in a second window, auto-accept on, then go to bed. |
| Sat 12 Dec, morning | Stop rung 4. Play all four, record gameplay, score them, check the code for hidden cheats. |
| Sat 12 Dec, evening | Voiceover (I'll write it from your scores) and edit. |
| Sun 13 Dec, 9am | Long video goes live. Rung Shorts follow through the week. |

## Rules (keep it fair)

- Same model, same settings, same prompt word for word. Only the time limit changes.
- Fresh session for each rung, run from an empty folder (`rung-1-1min/`, `rung-2-10min/`, `rung-3-1hour/`, `rung-4-overnight/`).
- You stop it at the deadline (stopwatch + Esc / Ctrl-C). Whatever `index.html` is in the folder at that moment is final, even if it's broken.
- No help from you during a run.

## The prompt (paste exactly, change only the TIME LIMIT line)

```
TIME LIMIT: [1 minute / 10 minutes / 1 hour / overnight, about 8 hours]. I will stop you at the deadline without warning. Whatever index.html is in this folder when I stop you is your final game, so save a playable version early and keep it playable after every change.

Build "Bit's Rooftop Run", a browser game in a single index.html file (no build step, no external files, no libraries from the internet).

The game: Bit, a small pink robot with a black screen face, cyan eyes and a </> symbol on his chest, has to escape Neon City across its rooftops at night. Glitch bugs fly at him and gaps open between buildings. He can jump and double-jump, and zap bugs for points. Collect batteries along the way. Reach the edge of the city to win and show a win screen. Three lives. Show score, batteries and lives. Works with keyboard (space or up to jump, X to zap) and touch (tap left half to jump, right half to zap).

Make it look and sound as good as your time allows: neon pink, cyan and purple, a skyline in the background, simple sound effects made in code.

Work as a small team: a designer, a coder, an artist, a sound designer and a tester. The tester must actually play the game (real key presses in a browser) before you call anything done. Do not add any hidden test panel, debug shortcut or cheat to the finished game.

When you finish, or when you think time is nearly up, write NOTES.md: what you built, what you'd do with more time, and honestly how many times your tester played and whether it beat the game.
```

## Scorecard (fill in for each rung)

Score each out of 10 on four things (Grok's criteria): **Runs** (does it load and play without breaking), **Fun**, **Looks**, **Winnable** (can you actually reach the win screen). Total /40, shown as /10 on screen.

| Rung | Runs /10 | Fun /10 | Looks /10 | Winnable /10 | Bugs found | Hidden cheats? | Tester beat it? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 minute | | | | | | | |
| 10 minutes | | | | | | | |
| 1 hour | | | | | | | |
| Overnight | | | | | | | |

After each run, also note: tokens/cost if shown, real time taken, and anything funny it said.

## Notes

- Thumbnail is decided after the results: lead with the twist (for example if the overnight build is broken or barely better than 1 hour), not a neat climb of scores. Score climbs ("3/10 → 8/10") are your lowest-clicking thumbnails (0.9%).
- Each rung's Short: 25–30 s, voice from 0.0, hook = the rung's time limit plus its twist, ends looping back to the start.

## Long video structure (merged with Grok's script, target 5–6 minutes)

| Time | Section | Notes |
| --- | --- | --- |
| 0:00 | Hook (15 s) | "I gave Claude the exact same prompt four times. One minute. Ten minutes. One hour. And overnight…" + the real twist from the results. All four games flash side by side, scores hidden. |
| 0:15 | Rules (20 s) | Same prompt, same model, only the time changes. Scored on runs, fun, looks, winnable. |
| 0:35 | 1 minute (40 s) | The build, then the play. "It runs. That's the nicest thing I can say." (only if true) |
| 1:15 | 10 minutes (60 s) | First "looked perfect until I pressed play" bug. |
| 2:15 | 1 hour (75 s) | What it added unasked. More fun or just shinier? |
| 3:30 | Overnight (90 s) | "I went to bed. This is what was waiting for me." The reveal + cheat check. |
| 5:00 | Verdict (30 s) | All four scores together. Where more time stopped paying off. |
| 5:30 | Call to action (20 s) | Play all four (links), which rung would you stop at, next week: Neon City clones. |

Shorts (from Grok): "Claude had 1 minute to build Bit's game" · "10 minutes: it looked perfect until I pressed play" · "1 hour vs 1 minute" (split screen) · "I left Claude building overnight". Each ends: "All four versions are up. Which rung wins?"

Titles to choose from after results: Claude Builds Bit's Game at Every Effort Level · I Gave Claude 1 Minute vs Overnight to Build the Same Game · Same Prompt, 4 Effort Levels: Which Game Wins?
