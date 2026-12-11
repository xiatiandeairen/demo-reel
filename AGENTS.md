# demo-reel

一个 skill（`skill/`）加命令行 `reel`（`bin/reel`，Python 代码在 `reel/`）：把和用户对齐好的剧本做成产品演示视频和 README 用的 GIF。权威文档：[docs/problem-model.md](docs/problem-model.md)（意图、产出、范围、文件归属）、[docs/design.md](docs/design.md)（职责、命令、剧本格式、流程）、[docs/cases.md](docs/cases.md)（行为清单）、[skill/SKILL.md](skill/SKILL.md)（给外部 agent 的用法）；介绍和环境要求见 [README.md](README.md)。

## 完成标准

`python3 -m unittest discover -s tests` 全过才算完成。改了录制、后期、导出或检查时，另用 `REEL_INTEGRATION=1` 跑涉及的集成用例（前置条件见 README「Contributing」）。

## 硬约束

- 命令行只做确定的事和 AI 看不到的检查；判断、对话和对外动作归 skill 或 agent（无检查）。
- 会被提交进项目的文件（`examples/`、任何 `.agents/demo-reel/`）不写私有检查规则、凭证和内网地址；个人规则放 `$XDG_CONFIG_HOME/demo-reel/private.txt`（无检查）。
- 守 `docs/cases.md` 里某条用例的测试，在测试名或紧挨着的注释里写编号（`# CASE-A1.1`）（无检查）。

## 先问人

- 改 `skill/`：说明改动影响 `evals/scenarios.json` 里的哪些场景。
- 改剧本格式（`reel.toml`、`scenes/<id>.toml` 的字段，以 `reel/spec.py` 为准）：别的项目把剧本提交在自己的 `.agents/demo-reel/` 里。

## 做什么读什么

| 任务 | 读 |
| --- | --- |
| 判断一件事是不是 demo-reel 该做的 | problem-model.md「范围」「职责边界」 |
| 判断一个文件该放哪 | problem-model.md「文件归属」 |
| 改流程、命令或存储 | design.md「命令」「流程和存储」 |
| 改某一端的录制 | design.md「各端录制」和对应 `reel/record_*.py` 的文件头 |
| 各平台的尺寸和格式限制及出处 | problem-model.md「约束」 |
| 加或改用例 | docs/cases.md |
| 写或改示例剧本 | skill/SKILL.md、`reel/spec.py` |
