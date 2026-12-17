#!/usr/bin/env python3
"""批量调用 yt-dlp 串行下载一组视频链接。

用法:
  download_list.py --urls-file urls.txt --out-dir "~/Downloads/xxx"
  download_list.py --urls-file urls.txt --out-dir "..." --cookies-from-browser chrome
  download_list.py "https://..." "https://..." --out-dir "..."

urls.txt 每行一个 URL（# 开头为空注释行）。
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--urls-file", help="每行一个 URL 的文本文件")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cookies-from-browser", help="如 chrome / edge / firefox；抖音必须带")
    args = ap.parse_args()

    urls = list(args.urls)
    if args.urls_file:
        p = Path(args.urls_file).expanduser()
        if not p.exists():
            sys.exit(f"找不到 URL 文件: {p}")
        urls += p.read_text(encoding="utf-8").splitlines()
    urls = [u.strip() for u in urls if u.strip() and not u.strip().startswith("#")]
    urls = list(dict.fromkeys(urls))
    if not urls:
        sys.exit("没有可下载的 URL")

    yt_dlp = shutil.which("yt-dlp")
    if not yt_dlp:
        sys.exit("未找到 yt-dlp，请先运行 check_env.py 并按提示安装")

    out_dir = Path(args.out_dir).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] {url}", flush=True)
        cmd = [yt_dlp, "--newline", "--no-playlist",
               "-f", "bestvideo+bestaudio/best",
               "--merge-output-format", "mp4",
               "-o", str(out_dir / "%(title)s.%(ext)s")]
        if args.cookies_from_browser:
            cmd += ["--cookies-from-browser", args.cookies_from_browser]
        cmd += ["--", url]

        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            ok = r.returncode == 0
            tail = (r.stderr.strip().splitlines() or r.stdout.strip().splitlines() or [""])[-1]
        except Exception as e:
            ok, tail = False, str(e)
        print(("  ✓ 完成" if ok else f"  ✗ 失败: {tail}"), flush=True)
        results.append({"url": url, "ok": ok, "tail": tail})

    ok_n = sum(1 for x in results if x["ok"])
    summary = {"total": len(results), "ok": ok_n, "failed": len(results) - ok_n,
               "out_dir": str(out_dir),
               "failures": [x for x in results if not x["ok"]]}
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if ok_n else 1


if __name__ == "__main__":
    sys.exit(main())
