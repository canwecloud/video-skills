---
name: repo-of-the-day
description: Daily content agent for a tech-creator channel. Finds the best rising GitHub repo of the day, checks the facts, writes a hook and a 30-second script, generates the voiceover and renders the reel. Use for "repo of the day", "find today's topic", "make today's reel".
---

# Repo of the day

One run produces one finished reel. Work through the steps in order and stop at the first one that fails.

## 1. Find candidates

Run `scripts/find_repos.sh` (optionally with topic words, e.g. `scripts/find_repos.sh agent`).
It lists new repositories by stars for the last 7, 30 and 90 days. Only new, fast-rising projects qualify.
Never pick a repo that is older than 90 days: the channel covers what is rising now, not established tools.

## 2. Score them

Score each candidate 0-2 on five questions and keep the top one.

| Question | 2 points | 0 points |
|---|---|---|
| Does it replace something people pay for? | Names a known paid product | No obvious rival |
| Can a non-developer use it today? | Download or one-line install | Library only |
| Is the growth real? | Thousands of stars within weeks, recent pushes, releases | Stars but no code activity |
| Can it be shown? | Has a UI, a demo or a clear before/after | Abstract infrastructure |
| Is it safe to recommend? | Open licence, official downloads | Unclear licence, adult, piracy, jailbreak or "anti-detection" tools |

Skip anything scoring 0 on the last question, whatever its total.

## 3. Check the facts

Read the README from `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/README.md`.
Every claim in the script must be traceable to the README or the repository page:
star count, licence, platforms, what it does, how it installs. Round stars down.
Search a word like "alpha" in context before repeating it; it may mean something else.

## 4. Write the hook

The hook is the first sentence and the cover text. Use the "giant has a problem" pattern:

- "<Big company> has a problem."
- "This free repo just came for <paid product>."
- "<N> thousand developers starred this in <N> days."
- "You are still paying for <product>? Look at this."

Rules: name the rival, keep it under eight words, and keep it true. Say "came for" or
"has a problem", not "is dead" or "killed", unless that is literally the case.

## 5. Write the script

80-90 words, which is 30 seconds at 1.25x speed. Structure:
hook (0-3 s), proof with a number (3-8 s), three things it does (8-20 s),
the honest catch (20-25 s), call to action with one comment keyword (25-30 s).
Spell out numbers and awkward names the way they are spoken.

## 6. Voice

Cartesia `sonic-3`, `POST https://api.cartesia.ai/tts/sse` with `add_timestamps: true`,
then speed up 1.25x. Use the voice recorded in `productions/0tech-ai/voice.md`.
Word timestamps drive the captions and every animation cue.

## 7. Render

Reuse the scene in `productions/0tech-ai/2026-12-29-adobe-problem/src` (bento grid, flat colours,
rigged robot host, word-by-word captions). Follow `references/motion-rules.md`. Use the project's real logo and real screenshots
from its README. Render 1080x1920 at 120 fps, plus a 30 fps copy for Instagram.

For another visual style, pick a tool with `../video-studio/SKILL.md`.

## 8. Deliver

Save under `productions/0tech-ai/<date>-<repo>/`: both videos, the cover, `script.txt`,
`CREDITS.md`, and a caption with the comment keyword. Posting and switching automations live
always need the owner's go-ahead.
