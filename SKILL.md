---
name: creator-top10-download
description: 当用户给出一位哔哩哔哩或抖音博主的名称，要求检索该博主热门视频的前 10 条并下载到本地时使用；B 站按播放量排序，抖音按「最多点赞」排序（抖音不公开播放量）。也适用于「把这个博主最火的视频下下来」「找某 UP 主播放量 Top10 并保存」这类请求。流程包含环境检查（缺 yt-dlp/ffmpeg 时先征得用户同意再安装）、检索 Top10 视频链接、调用 yt-dlp 批量下载到本地指定目录；执行失败或中断时会把可复用解法回写到技能经验库实现自我优化。
agent_created: true
---

# 博主热门视频 Top10 下载

输入：博主名称（+ 平台：bilibili 或 douyin）。
输出：该博主热门前 10 条视频链接（B 站按播放量，抖音按最多点赞），并用 yt-dlp 下载到本地。

## 开始前：先读经验库

执行前先查看 `references/lessons-learned.md`（若存在），重点关注同平台、同现象的已有解法与 `状态: open` 的待解问题，避免重复踩坑。

## 第 1 步：确认输入

- 平台二选一：`bilibili` / `douyin`。用户没说清就用上下文判断，判断不了就问一句。
- 用户给的是主页/视频链接时，可直接从链接确定平台和博主，不用再搜索名称。
- 默认下载 10 条，用户指定别的数量就按用户的来。

## 第 2 步：检查环境（必做，先于任何下载）

运行：

```bash
python3 <skill_dir>/scripts/check_env.py
```

- 返回 JSON 里 `missing` 为空 → 直接进入下一步。
- `missing` 非空 → **禁止未经同意直接安装**。向用户说明缺哪个工具（yt-dlp / ffmpeg）、打算执行的安装命令，并用 AskUserQuestion 给出选项（同意安装 / 手动自己装 / 取消）。
- 用户同意后执行：

```bash
python3 <skill_dir>/scripts/check_env.py --install
```

然后重新跑一次 `check_env.py` 确认 `missing` 为空。
- 用户拒绝或安装失败 → 告知缺什么、怎么手动装，停止，不要继续下载。

## 第 3 步：检索 Top10 视频链接

### B 站（全自动）

```bash
python3 <skill_dir>/scripts/bili_top10.py "博主名称" --json
```

- 返回 `{creator: {mid, name, fans}, videos: [{rank, title, bvid, url, play, duration}]}`。
- 选错人（同名/山寨号）时：`--list-users "博主名称"` 列出候选，让用户确认后改用 `--mid <mid>`。
- 把检索到的前 10 条简要展示给用户（标题 + 播放量 + 链接），然后进入下载。

### 抖音（半自动，先读 `references/douyin.md`）

- 已确认规则：**抖音按博主主页的「最多点赞」排序取前 10 条**（抖音不公开播放量）；汇报时注明这是点赞数排序。
- 找主页 → 浏览器自动化打开主页、切「最多点赞」排序 → 提取前 10 条 `douyin.com/video/<id>` 链接 → 写入 `urls.txt`。
- 抖音下载必须带 cookie：`--cookies-from-browser chrome`（Chrome 需已登录抖音）。

## 第 4 步：批量下载

默认输出目录：`~/Downloads/博主Top10/<平台>/<博主名>/`（博主名里的 `/` 等非法字符替换掉）。

B 站：

```bash
python3 <skill_dir>/scripts/bili_top10.py "博主名称" --urls-only > /tmp/creator_top10_urls.txt
python3 <skill_dir>/scripts/download_list.py \
  --urls-file /tmp/creator_top10_urls.txt \
  --out-dir "~/Downloads/博主Top10/bilibili/博主名称"
```

抖音：把上一步 `urls.txt` 传给 `download_list.py`，并加 `--cookies-from-browser chrome`。

- 下载脚本串行执行、自动合并音视频为 mp4；最后一个 JSON 行是汇总（total / ok / failed / out_dir）。
- 结束后向用户汇报：成功几条、失败几条、失败原因、保存路径。

## 失败处理

- B 站接口返回 `-352` 等风控码：脚本已自动带 `buvid3` 设备标识并重试一次；仍失败可稍后再试或加 `--cookies-from-browser chrome`。
- 抖音 403 / 需要登录：确认 Chrome 已登录抖音，或让用户手动复制视频链接后用 `download_list.py` 下载。
- yt-dlp 报解析失败：先 `yt-dlp -U` 更新再试。
- 只下载用户有权访问的公开内容，不绕付费/私密/充电专属权限；下载内容仅限个人学习备份。

## 自我优化（失败或中断时必做）

执行中遇到风控、接口变化、报错、下载失败、环境异常等导致任务中断或失败时，按下面闭环处理：

1. **先尝试恢复**：按「失败处理」重试或降级，尽量把任务做完。
2. **结束后复盘**：定位现象、根因、实际生效的解法。
3. **写入经验库**（只记可复用经验）：

```bash
python3 <skill_dir>/scripts/record_lesson.py \
  --category bilibili --symptom "一句话现象" \
  --cause "根因" --fix "实际生效的解法" --status solved
```

   - `--status open` 表示问题复现了但还没解决，下次执行优先看。
   - 脚本按现象去重，append-only 追加到 `references/lessons-learned.md`。
4. **能改脚本就直接改**：可复现的问题（如 `buvid3` 风控）直接修 `scripts/*.py`，让后续自动处理；改完在经验里注明「脚本已内置」。
5. **需要改流程的**：对 `SKILL.md` / `references/*.md` 做最小改动，只改出错的那一步，保持简洁。
6. **不要记录**：一次性网络抖动、临时封 IP、用户个人偏好，以及 cookie、手机号等敏感信息。
7. **向用户汇报**：失败原因 + 已记录的经验 + 对 Skill 做了哪些改动。

## 脚本

| 脚本 | 作用 |
|---|---|
| `scripts/check_env.py` | 检查 yt-dlp/ffmpeg；`--install` 按平台安装缺失项 |
| `scripts/bili_top10.py` | B 站博主名 → 播放量 Top10（`--json` / `--urls-only` / `--list-users` / `--mid`） |
| `scripts/download_list.py` | 读取 URL 列表，串行调用 yt-dlp 下载并输出汇总 |
| `scripts/record_lesson.py` | 把失败复盘追加到 `references/lessons-learned.md` |
| `references/douyin.md` | 抖音侧检索主页、排序、取链接的详细流程与坑 |
| `references/lessons-learned.md` | 经验库（失败复盘，append-only） |
