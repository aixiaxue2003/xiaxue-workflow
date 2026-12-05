# Xiaxue Workflow

**A production discipline for AI-generated video: machine gates → blind seven-dimension review → segmented rendering → delivery.**

[中文](README.md) · [Docs](docs/) (Chinese) · [Workflow overview](docs/01-工作流.md)

---

## What this is

Not a template pack — a set of **criteria**. Most AI video workflows teach you how to generate. This one answers the question that comes after: *once the clip renders, what makes it acceptable?*

It grew out of a real daily production line (talking-head videos and short brand films), survived dozens of reworks, and settled into four things:

1. **13 machine gates** (M01–M13) — anything measurable by ffprobe, OCR or silence detection is measured automatically. Anything unmeasurable is reported as **SKIP**, never as a pass.
2. **Seven-dimension blind review** — the finished file only, 0–10 per dimension. Any dimension below 7.5 means that dimension goes back for rework. Every score must cite a measurement.
3. **Measured pacing and sound rules** — 260–290 spoken characters per minute, ≥88% speech occupancy, pauses only at section boundaries, at most one primary sound per card.
4. **Render organisation** — never render the whole film at once. 30–40 s segments, re-render only the segment that changed.

## Why it exists

The expensive failure in AI video is not a broken render. It is a render that *looks* finished: it plays, it has audio, it uploads — and then it comes back rejected because subtitles sat under the platform's bottom bar, audio drifted 0.3 s, frame 12 s was pure black, or 40 of 60 seconds were static.

All of those are measurable. Human eyes miss them precisely because the video *feels* fine. So measure first with machines, then review aesthetics — blind, on the artifact alone.

## Quick start

```bash
git clone https://github.com/aixiaxue2003/xiaxue-workflow.git
cd xiaxue-workflow

# environment check: ffmpeg, ffprobe, required filters, python, node
node scripts/toolcheck.mjs

# gate the output (3:2 landscape or 9:16 portrait)
python scripts/qc_gates.py out.mp4 --profile 9x16
python scripts/qc_gates.py out.mp4 --profile 9x16 --timeline timeline.json --sheet contact.png

# exit 0 = all gates pass (SKIP allowed); exit 1 = blocked
```

`qc_gates.py` needs only ffmpeg/ffprobe. M07/M08 (A/V/subtitle drift, entry lead) require `--timeline`; M13 (contact sheet) requires `--sheet`.

## Install as agent skills

```bash
cp -r skills/* ~/.dsh/skills/        # DeepSeek Harness
cp -r skills/* ~/.claude/skills/     # Claude Code
```

| Skill | Triggers on |
|---|---|
| `video-workflow` | "make a video", "deliver the final cut", "how do we accept this?" |
| `koubo-editing` | "cut my talking head", "pick the take", "find the cut points" |
| `segmented-render` | "render this", "re-render segment 3", "full re-render is too slow" |

Skills carry process and criteria; commands point at `scripts/` in this repo; `docs/` holds the long-form rules.

## The ten principles

1. No sample renders — make the whole film, then rework it through the seven-dimension gate
2. Review blind: the artifact only, never the process
3. Every score cites a measurement; a score without a reading is not a score
4. Tight pacing ≠ fast speech — it means *fewer pauses*, not shorter ones
5. Any continuous 1 second must contain visible motion; static frames = 0
6. Every asset in frame must move; no frozen stills
7. Never render the whole film in one pass — 30–40 s segments
8. Card accounting: one use per card type per short film, ≤2 for long films
9. Sound effects sit on motion events — one hit, one event
10. A failed machine gate blocks the review; never loosen a threshold to pass

## Repository layout

```
AGENTS.md                  core rules (ten principles + criteria)
skills/                    three installable agent skills
docs/
  01-工作流.md               nine-stage pipeline
  02-七维盲审与机器门.md      M01–M13 table + scoring scales
  03-节奏与声音.md           pacing, pauses, SFX limits
  04-无限画布与渲染.md        segment nodes, layer separation, partial re-render
  05-口播精剪.md             take selection, cut points, silence
  06-拉丝金属暗场.md          dark brushed-metal style skeleton (no colour values)
scripts/
  qc_gates.py              M01–M13 gates
  toolcheck.mjs            pre-flight environment check
```

## Scope

- **Fits**: quality control and render organisation for talking-head, product, explainer and vertical short-form video
- **Does not fit**: casting, pure generative short-form (no editing), long-series production management

## License

- Code (`scripts/`): [MIT](LICENSE)
- Docs (`docs/`, `AGENTS.md`, `README`): [CC BY 4.0](LICENSE-DOCS)
- Third-party attributions: [NOTICE.md](NOTICE.md)

Docs are written in Chinese — that is where the long-form reasoning lives. Issues in English are welcome.
