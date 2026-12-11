<div align="center">

# demo-reel

**给 coding agent 用的 skill：把一份简短的剧本，变成真实运行录出来的产品演示。**

发 X 和 YouTube 用的片子、README 用的 GIF 和视频：命令真实执行，镜头跟着动作走，<br>
空等被剪掉，每一步都有字幕。代码改了以后，对 agent 说一句话就能重录。

[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-blue)](#许可)
[![Platform](https://img.shields.io/badge/platform-macOS-lightgrey?logo=apple)](#依赖)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white)](#依赖)
[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)](#快速开始)

[English](README.md) · 简体中文

[快速开始](#快速开始) · [用法](#用法) · [它会运行什么](#它会运行什么) · [设计文档](docs/design.md)

</div>

<br>

![demo-reel 录自己：一份简短的剧本，reel make 录制并检查；改一句字幕后只重剪、不重录](assets/reel.gif)

<sub>上面这段是 demo-reel 根据 [.agents/demo-reel/reel](.agents/demo-reel/reel) 给自己录的，每次 reel 调用都是真实执行，每次运行的中段被剪掉。多窗格的例子见 [aq 的演示](docs/demo/aq.gif)（[examples/aq/cli](examples/aq/cli)）。</sub>

<sub>完整演示，带英文配音（请开声音，44 秒）：</sub>

https://github.com/user-attachments/assets/814a871e-3dc4-4a6b-873f-25e262f78935

## 目录

- [为什么用 demo-reel](#为什么用-demo-reel)
- [功能](#功能)
- [快速开始](#快速开始)
- [用法](#用法)
- [文件放在哪](#文件放在哪)
- [它会运行什么](#它会运行什么)
- [隐私](#隐私)
- [依赖](#依赖)
- [参与贡献](#参与贡献)
- [许可](#许可)

## 为什么用 demo-reel

每发一个版本，演示就旧一次。手工重做要重新录、剪掉等待、加字幕、按各平台导出、检查画面里有没有隐私，所以大多数 README 一直挂着旧版本的演示。demo-reel 把演示写成剧本放在你的项目里，由 agent 重做：

| 问题 | demo-reel 怎么做 |
| --- | --- |
| 录屏里全是等待和打错字 | 每个场景先不录屏预演，再正式录制；超过 1.2 秒的静止和长时间运行的中段被剪掉 |
| 演示里的运行其实失败了 | 每个等待输出的步骤，等不到就判这次录制失败 |
| 观众静音看，终端小字看不清 | 每一步都有字幕，可选本地配音，镜头推近到正在变化的几行 |
| token 或家目录路径不小心进了画面 | 交付前每半秒对画面做文字识别，查 token、密钥、家目录路径和你自己的规则 |
| 每个平台的大小和时长限制都不一样 | 一次产出 X 和 YouTube 用的 `share.mp4`、`readme.mp4` 和 README GIF，各自按限制检查 |
| 改了一点就要整片重做 | 只重做变了的部分：改一句字幕只重剪，不重录 |

它不上传、不发布任何东西，也不改被演示的项目。

## 功能

- **真实录制。** 被演示的工具真实运行；太慢的依赖可以换成替身脚本，并在剧本里注明。
- **先预演。** 每个场景先不录屏跑一遍，实测耗时用来定正式录制的超时。
- **镜头跟着动作走。** 终端推近到正在变化的几行；手机、网页、Mac 窗口完整显示。
- **静音也看得懂。** 每一步都有字幕。可选本地配音（Kokoro，中文或英文），或者你自己边看边讲、出镜（`reel narrate`）。
- **数字来自录制。** 结果卡和计时进度条都由场景的录制日志算出来，不手写。
- **交付前先检查。** 大小、格式和时长上限，敏感信息，配音响度，交付物是不是来自最新的剪辑。
- **支持多种对象。** 终端 CLI（VHS + tmux）、iOS 和 Android 的模拟器或真机上的 App（agent-device）、网页（agent-browser）、Mac 应用窗口（agent-desktop）。

一次 make 产出：

| 文件 | 用在哪 | 内容 |
|---|---|---|
| `share.mp4`（1920×1080 H.264 High） | X、YouTube | 完整的故事，90 秒以内：钩子、问题、常见做法为什么不行、你的工具、结果、怎么安装 |
| `readme.mp4`（1280×720，不超过 10 MB） | README 里的视频 | 同上，去掉钩子和亮出名字 |
| `assets/<名字>.gif`（不超过 10 MB） | README 首屏 | 一个场景，30 秒以内，循环播放 |

## 快速开始

```bash
git clone https://github.com/xiatiandeairen/demo-reel ~/demo-reel
ln -s ~/demo-reel/skill ~/.claude/skills/demo-reel   # 给 Claude Code 用
~/demo-reel/bin/reel make ~/demo-reel/examples/hello/cli/reel.toml
```

最后一行录制最小的示例，结尾打印 `PASS`。之后在 Claude Code 里输入 `/demo-reel` 加上你的要求，例如 `/demo-reel 给这个项目录个 README 用的演示`（这个 skill 只在你调用时运行，agent 不会自己启动它）。它写剧本之前，先和你对齐：语言、风格、GIF 讲哪一件事、场景表、每一句字幕、每个数字从哪来。然后把剧本写进你项目的 `.agents/demo-reel/<名字>/`，准备好演示环境，运行 `reel make`，看联系表审片，最后把文件报给你。

## 用法

```bash
reel make <reel.toml>               # 录变了的部分、剪辑、导出、检查
reel make <reel.toml> --rerecord    # 所有场景重录，比如被演示的工具升级以后
reel narrate <reel.toml> --cut share   # 在你自己的终端里运行：边看成片边讲，出镜
```

hello 示例的输出（家目录缩写为 `~`）：

```
preflight  ok   tools ready
scene 1/2  hello        reused (unchanged)
scene 2/2  result       card ok  Lines written: 3
join       share 9.2 s (2 segments) · readme 6.9 s (1 segment) · gif 6.9 s (1 segment)
export     share.mp4 · readme.mp4 · GIF (1120 px, 15 fps)

DELIVERABLES
  share.mp4        9.2 s    0.8 MB   ~/.local/share/demo-reel/hello-cli-4a54e1/share.mp4
  readme.mp4       6.9 s    0.1 MB   ~/.local/share/demo-reel/hello-cli-4a54e1/readme.mp4
  cli.gif          6.9 s    0.8 MB   ~/demo-reel/examples/hello/assets/cli.gif

CHECKS
  ok    size      readme.mp4 0.1 / 10 MB · GIF 0.8 / 10 MB
  ok    format    share.mp4 h264 High 1920x1080 · share.mp4 9.2 / 90 s · readme.mp4 6.9 / 90 s · GIF 6.9 / 30 s
  ok    sensitive none found
  ok    fresh     each deliverable is from its latest cut

REVIEW  (look at these against the standards before delivering)
  ~/.local/share/demo-reel/hello-cli-4a54e1/sheet-share.png   24 frames, one every 0.4 s
  ...

PASS
```

中途停下时，最后几行写 `FAIL <阶段>`、原因和建议：

| 阶段 | 意思 | 下一步 |
|---|---|---|
| `script` | 字段写错或用了已删除的字段 | 按提示改对应的文件和字段 |
| `preflight` | 缺工具、工作目录、设备或网页服务 | 按列出的项准备 |
| `reset` | 场景自己的重置命令出错 | 单独运行它看输出 |
| `rehearse` / `record` | 演示本身出错：命令非零退出，或等的输出没出现 | 修演示或环境；reel 不会改被演示的项目 |
| `card` | 结果卡的取值命令出错或没有输出，或进度条引用的场景、计时不存在 | 对照场景保留的文件检查那条命令 |
| `export` | `assets/<名字>.gif` 已存在且不是 demo-reel 写的 | 移走那个文件，或给剧本换个名字 |
| 某项检查 `FAIL` | 大小、格式、敏感信息、响度或交付物不是最新 | `sensitive`：看 `leaks/` 里的截图，改演示后 `reel make --rerecord` |

一套剧本是你项目里的一个目录：

```
.agents/demo-reel/cli/
  reel.toml          语言、风格、每个文件用哪些场景、结果卡
  scenes/with.toml   一个场景：打什么、点什么，等什么出现，字幕写什么
  scripts/           agent 写的准备和重置脚本
```

```toml
# scenes/with.toml
kind = "terminal"
reset = "bash scripts/setup.sh $REEL_WORK"   # 预演前和录制前各运行一次

[terminal]
workdir = "/tmp/aq-demo-with"                 # 画面里的路径不会出现你的家目录

[[pane]]
name = "agent A"
[[pane]]
name = "aq status --top"
run = "aq status --top"                       # 一直刷新的看板

[[step]]
pane = "agent A"
type = "aq run -- ./build.sh"
wait = "ok"                                   # 等不到就判这次录制失败
say = "With aq, the same build runs once."
```

全部字段见 [reel/spec.py](reel/spec.py) 和各录制器（`reel/record_*.py`）的文件开头；[examples/](examples) 里每种对象各有一套剧本。

## 文件放在哪

剧本放在你的项目里（`.agents/demo-reel/<名字>/`），GIF 输出到 `<项目>/assets/<名字>.gif`，不会覆盖不是 demo-reel 写的同名文件。其他文件按 XDG 目录放：录像和剪辑在 `$XDG_STATE_HOME/demo-reel/`（默认 `~/.local/state`），mp4、检查报告和联系表在 `$XDG_DATA_HOME/demo-reel/`（`~/.local/share`），配音模型在 `$XDG_CACHE_HOME/demo-reel/`（`~/.cache`）。敏感信息检查的私有规则（公司域名、内网主机名）写在 `~/.config/demo-reel/private.txt`，每行一个正则表达式，这样它们不会进任何仓库。

## 它会运行什么

- 场景自己的命令：`reset`、准备和收尾脚本，以及每个要打的步骤，在场景的工作目录里运行。
- 录制：终端用 VHS 和 tmux，手机用 `xcrun simctl`、`adb` 和 agent-device，网页和动画用 agent-browser，Mac 窗口用 agent-desktop 和 `screencapture`。
- 剪辑和检查：ffmpeg 和 ffprobe，headless Google Chrome 画字幕和卡片，一个小的 Swift 文字识别工具（macOS Vision，第一次用时编译进缓存）。
- 只有 `reel narrate`：ffplay 全屏播放成片，ffmpeg 录摄像头，几个小的 Swift 工具（第一次用时编译进缓存）录麦克风、让人脸保持居中，mlx-whisper 转写你说的话，`curl` 下载 RNNoise 模型。

## 隐私

录制、剪辑、文字识别、配音和转写都在你的 Mac 上完成，不上传任何东西。只有配音相关的安装会联网，且只装一次：uv 从 PyPI 装 `mlx-audio` 和 `misaki`（`reel narrate` 还有 `mlx-whisper`），Kokoro 音色（`reel narrate` 还有 Whisper 模型）从 Hugging Face 下载，`reel narrate` 从 GitHub 下载一个 290 KB 的 RNNoise 降噪模型。不开 `narrate` 的剧本，reel 自己不发网络请求；被演示的命令联不联网由它们自己决定。

## 依赖

macOS、Python 3.11+、ffmpeg、Google Chrome。终端：vhs、tmux、Homebrew bash。iOS：agent-device 和 Xcode；Android：agent-device 和 Android SDK（adb、emulator）；真机要解锁，并打开 UI 自动化或 USB 调试。网页和动画：agent-browser。Mac 窗口：agent-desktop，屏幕亮着，有屏幕录制权限。配音：uv（第一次用时安装 Kokoro）。

## 参与贡献

提交改动前跑单元测试：

```bash
python3 -m unittest discover -s tests
```

集成用例会真实录制：`REEL_INTEGRATION=1 python3 -m unittest discover -s tests`（aq 的用例要先运行 `bin/reel make examples/aq/cli/reel.toml`）。设计见 [docs/design.md](docs/design.md)，每次改动要守住的用例见 [docs/cases.md](docs/cases.md)。

## 许可

[MIT](LICENSE-MIT) 或 [Apache-2.0](LICENSE-APACHE)，任选其一。
