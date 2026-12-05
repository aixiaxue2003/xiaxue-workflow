# NOTICE

## 本仓库内容来源

AGENTS.md、docs/、scripts/qc_gates.py、scripts/toolcheck.mjs 均为本项目原创，
从一条真实的日更口播 / 成片生产线上沉淀而来，经脱敏处理后公开。

scripts/qc_gates.py 的 M01–M13 判定逻辑为原创实现；它只依赖 ffmpeg / ffprobe。

## 未包含的第三方内容

为了明确授权边界，本仓库**不包含**以下内容，即使它们曾参与过这套工作流的实践：

- Apple Human Interface Guidelines 的文档正文（版权归 Apple Inc.，不可再分发）
- 任何第三方模板库、提示词库、音效包、字体文件
- 任何付费视频生成服务的 SDK 或密钥

## 思路来源（致谢，未复制代码或文本）

- 技能化的工作流组织方式受了社区 Agent Skills 实践的启发
- 七维评分的维度选择参考了常见的影像评审框架，具体判据与阈值是本项目实测所得

如果你认为仓库中有内容侵犯了你的权利，请开 issue，我会立即处理。