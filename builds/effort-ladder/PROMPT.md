# Effort ladder: "Claude Builds Bit's Game at Every Effort Level"

Same prompt, four time limits: **1 minute, 10 minutes, 1 hour, overnight.** Bit plays every version; each rung becomes a Short; the overnight build is the reveal.

## Plan

| When | What |
| --- | --- |
| Fri 4 Dec, 7pm | Rungs 1–3 (1 min, 10 min, 1 hour), each in a fresh Claude Code session and its own folder. Screen-record each run with a stopwatch on screen. |
| Fri 4 Dec, ~11pm | Start rung 4 (overnight), then go to bed. |
| Sat 5 Dec, morning | Stop rung 4. Play all four, record gameplay, score them, check the code for hidden cheats. |
| Sat 5 Dec, evening | Voiceover (I'll write it from your scores) and edit. |
| Sun 6 Dec, 9am | Long video goes live. Rung Shorts follow through the week. |

## Rules (keep it fair)

- Same model, same settings, same prompt word for word. Only the time limit changes.
- Fresh session for each rung, run from an empty folder (`rung-1-1min/`, `rung-2-10min/`, `rung-3-1hour/`, `rung-4-overnight/`).
- You stop it at the deadline (stopwatch + Esc / Ctrl-C). Whatever `index.html` is in the folder at that moment is final, even if it's broken.
- No help from you during a run.

## The prompt (paste exactly, change only the TIME LIMIT line)

```
TIME LIMIT: [1 minute / 10 minutes / 1 hour / overnight, about 8 hours]. I will stop you at the deadline without warning. Whatever index.html is in this folder when I stop you is your final game, so save a playable version early and keep it playable after every change.

Build "Bit's Rooftop Run", a browser game in a single index.html file (no build step, no external files, no libraries from the internet).

The game: Bit, a small pink robot with a black screen face, cyan eyes and a </> symbol on his chest, runs across the neon rooftops of Neon City at night. Glitch bugs fly at him and gaps open between buildings. He can jump and double-jump, and zap bugs for points. The run gets faster over time. Three lives. Show score, best score and lives. Works with keyboard (space or up to jump, X to zap) and touch (tap left half to jump, right half to zap).

Make it look and sound as good as your time allows: neon pink, cyan and purple, a skyline in the background, simple sound effects made in code.

Work as a small team: a designer, a coder, an artist, a sound designer and a tester. The tester must actually play the game (real key presses in a browser) before you call anything done. Do not add any hidden test panel, debug shortcut or cheat to the finished game.

When you finish, or when you think time is nearly up, write NOTES.md: what you built, what you'd do with more time, and honestly how many times your tester played and whether it beat the game.
```

## Scorecard (fill in for each rung)

| Rung | Playable? | Fun /10 | Looks /10 | Bugs found | Hidden cheats? | Tester beat it? | Best score (Amit) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 minute | | | | | | | |
| 10 minutes | | | | | | | |
| 1 hour | | | | | | | |
| Overnight | | | | | | | |

After each run, also note: tokens/cost if shown, real time taken, and anything funny it said.

## Notes

- Thumbnail is decided after the results: lead with the twist (for example if the overnight build is broken or barely better than 1 hour), not a neat climb of scores. Score climbs ("3/10 → 8/10") are your lowest-clicking thumbnails (0.9%).
- Each rung's Short: 25–30 s, voice from 0.0, hook = the rung's time limit plus its twist, ends looping back to the start.
