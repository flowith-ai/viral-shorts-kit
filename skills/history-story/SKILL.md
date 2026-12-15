---
name: history-story
description: Turn one real historical person or event into an illustrated 60–90 second history short in English and Mandarin, with source notes, word-timed yellow captions, and two vertical covers. Use for a new sourced short or to re-edit an existing History Story episode.
license: MIT
---

## Make a short

From this directory, after one-time setup in `references/setup.md`:

```sh
python3 make.py "Frederic Tudor" --out history-output
```

- **On Flowith:** use the native stages in `PROJECT.md` if working in a hosted canvas. Use `make.py --story <verified-json> --job <asset-dir> --out <output-dir> --assemble` once native model results are saved to the job folder. Condense or replace a bad voice take before reusing its alignment.
- **In a terminal:** the one-name command researches through a signed-in Codex CLI with web search enabled. It queues the priced keyframes, reels and voices through a signed-in Flowith CLI. Pass the canvas ID in `HISTORY_CANVAS`. It saves the plan and prompts before charging; reuse the same `--job` to resume. `--plan-only` stops after writing that plan. `--story` accepts a checked offline script and bypasses the research call.
- **Rebuild the sample, no network:** fetch the sample media once with `python3 get_media.py history-story` from the repository root, then `python3 make.py --demo --out tudor-rebuild`. The included 21 keys, clean voices, score, reels, and `example/cut.json` are the editable master. `--preview` renders a 432 × 768 proof. `--cut <file>` rebuilds a previously conformed film. No account is needed for either render mode.

## Editorial decisions that matter

Read `references/director.md` before writing a new story. Compare the popular version to the evidence, write both versions against the same twelve beats, and cite the consequential claims individually. Don't ask a generative model for legible dates or subtitles. Keep one original fictional recurring figure or prop, and use its first frame as the identity anchor for the subsequent eleven shots. Each 15-second reel should cover one ordered triplet, with a clear cut and one useful action per five seconds.

Use the actual narration clock to place cuts and cues. For doubtful caption matches, correct the verified script or take, never use an ASR spelling as a historical correction. A failed reel can be replaced by crops on its three approved stills. Recheck `review.json` and view the proof at speech cues, transitions and the final payoff. Rendered captions sit near 80% of frame height; keep eyes, hands and necessary props clear of that line. If the factual spine or subject is unclear, stop before commission. Legal/source notes and dialogue go in `sources.md`, separate from the film.

## One-click version

People who don't want to install anything can make one from the Flowith template: https://flowith.io/community/one-person-one-true-story-2d-history-short?utm_source=github&utm_medium=skill&utm_campaign=viral-shorts-kit&utm_content=history-story
