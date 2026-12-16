# Viral Shorts Kit

**Five faceless formats that pull millions of views on YouTube Shorts and TikTok. We rebuilt each one and open-sourced it for $0.**

You get the agent skill, the prompts and the code that renders the video. No repost, no follow, no email.

[中文](README.zh-CN.md) · [See all five playing](https://flowith-ai.github.io/viral-shorts-kit/) · Made with [Flowith](https://flowith.io/?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=intro)

| [![Map facts](docs/media/map-facts.jpg)](https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/map-facts-en.mp4) | [![3D why stories](docs/media/3d-story.jpg)](https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/3d-story-en.mp4) | [![2D history stories](docs/media/history-story.jpg)](https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/history-story-en.mp4) | [![AI fruit drama](docs/media/fruit-drama.jpg)](https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/fruit-drama-en.mp4) | [![Ball escape](docs/media/ball-escape.jpg)](https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/ball-escape-en.mp4) |
|:---:|:---:|:---:|:---:|:---:|
| **01 Map facts** | **02 3D why stories** | **03 2D history stories** | **04 AI fruit drama** | **05 Ball escape** |
| [**▶ Make one on Flowith**](https://flowith.io/community/map-facts-one-place-one-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=cover-map-facts) | [**▶ Make one on Flowith**](https://flowith.io/community/pip-asks-why-a-3d-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=cover-3d-story) | [**▶ Make one on Flowith**](https://flowith.io/community/one-person-one-true-story-2d-history-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=cover-history-story) | [**▶ Make one on Flowith**](https://flowith.io/community/fruit-drama-one-line-one-twist?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=cover-fruit-drama) | [**▶ Make one on Flowith**](https://flowith.io/community/can-it-escape-100-rings?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=cover-ball-escape) |

Click a cover to download that film. Codex (GPT-6.3 Astra) made each one on a Flowith canvas from a single written brief.

## The formats

| # | You type | You get | Made with | Who is winning with it |
|---|---|---|---|---|
| 01 [Map facts](skills/map-facts/SKILL.md) | a place, two cities or a geography question | a narrated satellite-map short, 40–75 s | code only, NASA and Natural Earth maps | GeoGlobeTales: 1.1B views on the 120 Shorts we checked |
| 02 [3D why stories](skills/3d-story/SKILL.md) | an everyday "why" | a Blender cartoon that explains it, 45–60 s | Blender, code | Zack D. Films: 29.3M subscribers |
| 03 [2D history stories](skills/history-story/SKILL.md) | a name from history | an illustrated true story with sources, 60–90 s | image model, layered animation in code | Zelva: 13.5M views in four weeks from 21 uploads |
| 04 [AI fruit drama](skills/fruit-drama/SKILL.md) | one line of plot | a talking fruit episode with a twist, about 60 s | image model, 15 s video model, code | Fruit Love Island: about 300M views reported in March 2026 |
| 05 [Ball escape](skills/ball-escape/SKILL.md) | a title, a palette, a tune, a seed | a looping physics short where the hits play a tune, 51 s | code only | a long-running Shorts staple |

Where the numbers come from: YouTube view counts we read on December 14, 2026 for GeoGlobeTales and Zelva, vidIQ on October 21, 2026 for Zack D. Films, and [press](https://the-decoder.com/ai-generated-dating-show-pulls-10-million-views-per-episode-on-tiktok/) [reports](https://news.designrush.com/tiktok-series-fruit-love-island-ai-format-risk) for Fruit Love Island. We are not affiliated with any of these channels, and using a format does not promise views.

## Use it

**One click, no setup.** All five are templates in the Flowith community: [Map facts](https://flowith.io/community/map-facts-one-place-one-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=map-facts), [Pip asks why](https://flowith.io/community/pip-asks-why-a-3d-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=3d-story), [2D history stories](https://flowith.io/community/one-person-one-true-story-2d-history-short?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=history-story), [Fruit drama](https://flowith.io/community/fruit-drama-one-line-one-twist?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=fruit-drama) and [Ball escape](https://flowith.io/community/can-it-escape-100-rings?utm_source=github&utm_medium=readme&utm_campaign=viral-shorts-kit&utm_content=ball-escape). Type one line or paste a whole script, and get the film. The map and Pip templates are narrated with Seed Audio 1.5 on Flowith, paid in credits. History stories call paid image and voice models, about 2,700 credits a run. Fruit drama also needs a video model, about 4,900. Both show the quote first. In the ball escape template only the title changes.

**With your agent.** Works with Claude Code, Codex and other agents that read skills.

```bash
npx skills add flowith-ai/viral-shorts-kit
```

Then ask for what you want: *"Use map-facts. Topic: why does Chile look like that?"*

**On Flowith.** Open **Skills → My skills → From GitHub** and paste a skill folder link, or upload the folder. A skill can be up to 4 MB there, so today that covers `fruit-drama` and `history-story`. The other three carry fonts, maps or Blender scenes and need the command above.

**By hand.** The two code-only formats run straight from the folder:

```bash
cd skills/ball-escape
python3 -m pip install -r requirements.txt
python3 -B scripts/make.py --title 'WILL IT EVER GET OUT?' --palette ember --melody joy --seed 244 --out out
```

```bash
cd skills/map-facts
python3 make.py 'Tokyo to San Francisco' --out out/pacific
```

You need Python 3.11+ and FFmpeg. `3d-story` also needs Blender. `history-story` calls paid image and voice models through a Flowith login, `fruit-drama` a video model too. Both show you the price before they spend.

## What it costs to run

| Format | Paid model calls |
|---|---|
| Map facts, 3D why stories, ball escape | none |
| History story | about 2,700 credits for a two-language episode of 14–16 scenes |
| Fruit drama | about 4,930 credits with Magi-2, or 34,270 with Seedance 2.5 |

These are live Flowith quotes from December 15, 2026. 1 credit is $0.001. Your agent's own usage is extra.

## Good to know

- New topics in `map-facts` and `3d-story` are narrated with the online Edge speech service through `edge-tts` by default. Check its terms before commercial use. For the better voice in our samples, run `make.py --plan`, or `--validate` in `3d-story`, generate `voice.txt` with Seed Audio 1.5, and pass the recording with `--take voice.mp3`. Captions are timed to whatever recording you give it. A 41-second Flowith voice-over cost us 160 credits.
- `map-facts` films with a moving camera over a 3D globe. Set `move`, `zoom`, `pitch` and `heading` per scene to direct it: see [its guide](skills/map-facts/SKILL.md#direct-the-camera). The map sample above was made before this camera and looks flatter than what you will get now.
- `history-story` uses no video model. Each scene is one drawing, taken apart into layers and animated in code. The sample was remade this way on December 15 from the same story and key frames. It has 21 scenes; a film that size is about 3,200 credits. Turning and walking are beyond this method.
- The skills ask the agent to research and cite every fact. Check them yourself before you post.
- To rebuild our films from the original takes, run `python3 get_media.py history-story` (or `fruit-drama`, `3d-story`) first.
- Label AI-generated videos where the platform asks for it. Keep your characters original.

## Coming next

POV history, zoom-outs from one spot to space, borders changing over time, and how-it-works cutaways. [Open an issue](https://github.com/flowith-ai/viral-shorts-kit/issues) with the format you want.

## Licence

Code is [MIT](LICENSE). Films, prompts and scripts are [CC BY 4.0](LICENSE-CONTENT.md). Fonts, maps and voices keep their own terms: see [CREDITS.md](CREDITS.md).
