# demo-reel

一个 skill（`skill/`）加命令行 `reel`（`bin/reel`，Python 代码在 `reel/`）：把和用户对齐好的剧本做成产品演示视频和 README 用的 GIF。

## 职责范围

把对齐好的剧本变成可发布的项目演示视频归这里；演示环境的准备和对外发布不归。只服务"项目发布时让陌生人看懂它"这一个用途，只支持在 macOS 上运行。

- 负责：
  - 和用户对齐剧本
  - 录制前的预检、调用 agent 提供的重置命令、预演
  - 按剧本驱动演示并录屏：终端、iOS、Android、网页、Mac 窗口
  - 后期、导出，GIF 写进 `<项目>/assets/`
  - 机器检查和看联系表审片
- 不负责：
  - 装被演示的工具、造数据、写准备和重置脚本：归 agent
  - 借设备：归 agent 或用户
  - 上传、发布到 X、YouTube、GitHub，写帖子文案：归用户或 agent
  - 清理旧的状态和产物目录：归用户
  - 为了好看改被演示项目的代码、伪造输出：不做
  - 教程、版本更新说明、加工用户提供的素材：不做

## 完成标准

`python3 -m unittest discover -s tests` 全过才算完成。改了录制、后期、导出或检查时，另用 `REEL_INTEGRATION=1` 跑涉及的集成用例（aq 的用例要先跑 `bin/reel make examples/aq/cli/reel.toml`）。

## 硬约束

- 命令行只做确定的事和 AI 看不到的检查；判断、对话和对外动作归 skill 或 agent（无检查）。
- 会被提交进项目的文件（`examples/`、任何 `.agents/demo-reel/`）不写私有检查规则、凭证和内网地址；个人规则放 `$XDG_CONFIG_HOME/demo-reel/private.txt`（无检查）。
- 文件按"换一台电脑还用不用得上"放：用得上的进被演示的项目，用不上的放 XDG 目录（无检查，各目录放什么见 `reel/paths.py` 开头）。
- 守用例表里某条用例的测试，在测试名或紧挨着的注释里写编号（`# CASE-A1.1`）（无检查）。

## 先问人

- 改 `skill/`：说明改动影响 `evals/scenarios.json` 里的哪些场景。
- 改剧本格式（`reel.toml`、`scenes/<id>.toml` 的字段，以 `reel/spec.py` 为准）：别的项目把剧本提交在自己的 `.agents/demo-reel/` 里。

## 做什么读什么

| 任务 | 读 |
| --- | --- |
| 改流程、命令或存储 | `reel/cli.py`、`reel/paths.py`、`reel/stamp.py` 的文件头 |
| 改某一端的录制 | 对应 `reel/record_*.py` 的文件头 |
| 改交付物的尺寸、大小或时长上限 | `reel/export.py`、`reel/check.py` |
| 写或改示例剧本 | skill/SKILL.md、`reel/spec.py` |
