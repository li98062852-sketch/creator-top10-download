# creator-top10-download

给一个 B 站 / 抖音博主的名字，自动检索 TA 最火的前 10 条视频，并用 `yt-dlp` 下载到本地。这是一个给 AI Agent 用的 [Agent Skill](https://agentskills.io)（`SKILL.md` + 脚本 + 经验库）。

- **B 站**：按播放量排序取 Top 10（全自动，WBI 接口 + 风控重试）
- **抖音**：按主页「最多点赞」排序取 Top 10（抖音不公开播放量），需浏览器登录态
- **环境自检**：缺少 `yt-dlp` / `ffmpeg` 时先询问，经同意后才安装
- **自我优化**：执行失败或中断时把可复用的解法写回 `references/lessons-learned.md`，能改脚本就直接改脚本

## 安装

要求：macOS / Linux / Windows，`python3`（脚本只用标准库）。`yt-dlp`、`ffmpeg` 可让 Skill 自检后按提示安装。

### WorkBuddy

```bash
git clone https://github.com/li98062852-sketch/creator-top10-download.git \
  ~/.workbuddy/skills/creator-top10-download
```

### Claude Code

```bash
git clone https://github.com/li98062852-sketch/creator-top10-download.git \
  ~/.claude/skills/creator-top10-download
```

### 其他支持 Agent Skills 的工具（Cursor / Codex / OpenClaw 等）

```bash
npx skills add https://github.com/li98062852-sketch/creator-top10-download
```

也可以直接把仓库 clone 到对应 Agent 的 skills 目录，目录名保持 `creator-top10-download`。

## 使用

装好后直接对 Agent 说：

> 把 B 站博主「罗翔说刑法」播放量前 10 的视频下载下来
>
> 抖音博主 XXX 最多点赞的前 10 条视频下到本地

默认保存到 `~/Downloads/博主Top10/<平台>/<博主名>/`，串行下载并自动合并为 mp4。

也可以手动跑脚本：

```bash
# 1. 检查环境
python3 scripts/check_env.py

# 2. 检索 B 站博主播放量 Top10
python3 scripts/bili_top10.py "罗翔说刑法" --json

# 3. 只导出链接并批量下载
python3 scripts/bili_top10.py "罗翔说刑法" --urls-only > /tmp/urls.txt
python3 scripts/download_list.py --urls-file /tmp/urls.txt \
  --out-dir "$HOME/Downloads/博主Top10/bilibili/罗翔说刑法"

# 4. 记录失败经验（可选）
python3 scripts/record_lesson.py --category bilibili \
  --symptom "现象" --cause "根因" --fix "解法" --status solved
```

抖音流程见 [`references/douyin.md`](references/douyin.md)，下载需带 `--cookies-from-browser chrome`。

## 目录结构

```
creator-top10-download/
├── SKILL.md                    # Agent 执行流程（输入 → 环境检查 → 检索 → 下载 → 复盘）
├── scripts/
│   ├── check_env.py            # 检查 / 安装 yt-dlp、ffmpeg
│   ├── bili_top10.py           # B 站博主 → 播放量 Top10
│   ├── download_list.py        # URL 列表 → 串行 yt-dlp 下载
│   └── record_lesson.py        # 失败复盘写入经验库（去重、追加）
└── references/
    ├── douyin.md               # 抖音检索流程与注意事项
    └── lessons-learned.md      # 经验库，随使用持续增长
```

## 注意

- 只下载公开、有权访问的内容，不绕过付费 / 私密 / 充电专属权限；下载内容仅限个人学习备份，请勿二次传播或商用。
- 抖音不公开播放量，Top 10 依据「最多点赞」排序，Skill 汇报时会注明。
- 本仓库中的脚本只依赖 Python 标准库，执行时会调用本机的 `yt-dlp`、`ffmpeg`，检索时会访问 `api.bilibili.com`。
- 下载 B 站视频时只发送公开请求；抖音场景下 `--cookies-from-browser chrome` 由 yt-dlp 在本机读取浏览器 Cookie，不会写入仓库或外传。

## License

MIT
