# 夏雪视频制作工作流

**Xiaxue Video Workflow — 一套给 AI Agent 用的视频生产纪律：机器门 → 七维盲审 → 分档渲染 → 交付。**

[English summary](#english) · [工作流总览](docs/01-工作流.md) · [七维盲审](docs/02-七维盲审与机器门.md) · [节奏与声音](docs/03-节奏与声音.md) · [渲染组织](docs/04-无限画布与渲染.md) · [口播精剪](docs/05-口播精剪.md)

---

## 这是什么

不是一套模板，是一套**判据**。大多数 AI 视频工作流教你怎么生成，这套东西解决的是另一个问题：**生成完之后，凭什么说它合格。**

它从一个真实的日更口播/成片生产线里长出来，跑了几个月、返工过几十次，最后沉淀成四件事：

1. **13 条机器硬门**（M01–M13），能用 ffprobe / OCR / 静音检测判的全自动判，判不了的显式标 SKIP，不许默认算过。
2. **七维盲审**，成片按 0–10 打分，任一项低于 7.5 就返工那一项；每分必须挂可核对的读数，没证据的分数不许写。
3. **节奏与声音的实测基准**：净语速 260–290 字/分、说话占比 ≥88%、停顿只给段落边界、每卡最多一个主体音。
4. **渲染组织**：禁止一次渲全片，按 30–40 秒分档、每档独立段落文件，改哪段只重渲那段。

## 为什么会有这套东西

AI 生成视频最大的浪费不是生成失败，是「看起来像成了」。片子渲出来了、能播、有声音——然后交上去被打回来，因为字幕压了平台底栏、音画差了 0.3 秒、第 12 秒有一帧纯黑、或者整片 60 秒里有 40 秒是静止的。

这些问题机器都测得出，人的眼睛反而容易漏。所以把能测的先用机器测掉，剩下的审美判断再交给人或模型，而且要**盲审**——不看制作过程，只看成品。

## 安装成技能（给 Agent 用）

这个仓库本身就是一套 Agent Skills。三种装法：

```bash
# DSH
cp -r skills/* ~/.dsh/skills/

# Claude Code
cp -r skills/* ~/.claude/skills/

# 或直接指到仓库（任意支持 SKILL.md 的 agent）
```

装完这三个技能：

| 技能 | 什么时候触发 |
|---|---|
| ideo-workflow | 「做一条视频」「出成片」「这条片子怎么验收」 |
| koubo-editing | 「帮我剪口播」「挑 take」「出切点」 |
| segmented-render | 「渲片子」「重渲第 3 段」「整片重烧太慢」 |

技能只写流程与判据，命令都指向本仓库的 scripts/；docs/ 是细则，技能里按需引用。

## 快速开始

```bash
git clone https://github.com/aixiaxue2003/xiaxue-video-workflow.git && cd xiaxue-video-workflow

# 1. 开工前体检：确认 ffmpeg / ffprobe / node / python 在
node scripts/toolcheck.mjs

# 2. 出片后过机器门（3:2 横屏或 9:16 竖屏）
python scripts/qc_gates.py out.mp4 --profile 9x16
python scripts/qc_gates.py out.mp4 --profile 9x16 --timeline timeline.json --sheet contact.png

# 退出码 0 = 全过（可含 SKIP）；1 = 有 FAIL，直接驳回
```

`qc_gates.py` 只依赖 ffmpeg/ffprobe。给 `--timeline` 才会判 M07/M08（音画字误差、入场提前量），给 `--sheet` 才判 M13（联系表）。

## 核心原则（十条，全文见 [AGENTS.md](AGENTS.md)）

1. 不交样片，直接出成片，用七维门返工
2. 判定用盲审，不看过程只看成品
3. 每分挂证据，没读数的分数不算
4. 节奏紧 ≠ 说得快，是减少停顿个数
5. 任意连续 1 秒内必须有可见位移，静止帧 = 0
6. 素材进画面必须动，照片也不许贴死
7. 禁止一次性渲染整片，按 30–40 秒分档
8. 卡型计数：同卡型同实现，短片一局一次、长片 ≤2
9. 音效钉在动效事件帧上，一记音一个事件
10. 机器门 FAIL 时不许进七维盲审，不许放宽阈值

## 目录

```
AGENTS.md                  核心规则（十条 + 判据）
docs/
  01-工作流.md              从 brief 到交付的九个阶段
  02-七维盲审与机器门.md      M01–M13 判定表 + 打分口径
  03-节奏与声音.md           语速/停顿/音效的实测基准
  04-无限画布与渲染.md       片段节点、局部重渲、分批渲染
  05-口播精剪.md             挑 Take、留白、拼接
  06-拉丝金属暗场.md         暗场风格骨架（不含具体色值）
skills/
  video-workflow/SKILL.md   主入口：九阶段 + 两道门
  koubo-editing/SKILL.md    口播精剪
  segmented-render/SKILL.md 分档渲染与局部重渲
scripts/
  qc_gates.py               M01–M13 自动判定
  toolcheck.mjs             开工前环境体检
```

## 适用范围

- 适合：口播成片、产品/信息图成片、解说片、竖屏短视频的**质量控制**与**渲染组织**
- 不适合：剧情片选角、纯生成式短视频（无剪辑）、长剧统筹

## 许可

- 代码（`scripts/`）：[MIT](LICENSE)
- 文档（`docs/`、`AGENTS.md`、`README`）：[CC BY 4.0](LICENSE-DOCS)
- 第三方来源与授权见 [NOTICE.md](NOTICE.md)

---

<a id="english"></a>

## English

A production discipline for AI-generated video: **machine gates first, blind seven-dimension review second.**

Most AI video workflows teach generation. This one answers a different question: *once the clip renders, what makes it acceptable?*

- **13 machine gates** (M01–M13): resolution/fps, bt709 tagging, zero-frame audio start, −16 LUFS ±2 with TP ≤ −1.5 dBFS, A/V length drift ≤ 0.05 s, black frames, subtitle timing ≤ ±0.15 s, entry lead 0.25–0.35 s, platform safe areas, master packaging, contact sheet. Anything unmeasurable is reported as SKIP, never as pass.
- **Seven-dimension blind review** on the rendered artifact only: style fidelity, concept, motion craft, typography, texture, sound sync, technical. Any dimension below 7.5 triggers a rework of that dimension alone. Every score must cite a measurement.
- **Measured pacing and sound rules**: 260–290 spoken characters/min, ≥88% speech occupancy, pauses only at section boundaries, at most one primary sound per card, SFX peak ≤ voice peak −15 dB.
- **Render organisation**: never render the whole film at once — 30–40 s segments, re-render only what changed.

```bash
node scripts/toolcheck.mjs
python scripts/qc_gates.py out.mp4 --profile 9x16
```

Code MIT, docs CC BY 4.0.
