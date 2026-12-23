#!/usr/bin/env python3
"""Export a copy of a trusted PPTX with the Mac WPS CLI. Never opens a GUI window explicitly."""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import check_pptx as checks
from check_pptx import tr


def render(file, output):
    binary = Path("/Applications/wpsoffice.app/Contents/MacOS/wpscli")
    tmp = Path.home() / "Library/Containers/com.kingsoft.wpsoffice.mac/Data/tmp"
    if not binary.is_file() or not tmp.is_dir():
        sys.exit(
            tr(
                "本机缺少可用的WPS命令行或临时目录，未调用图形界面。",
                "WPS CLI or its temporary directory is unavailable.",
            )
        )
    if file.suffix.lower() != ".pptx" or not file.is_file():
        sys.exit(tr("需要本地PPTX文件。", "A local PPTX file is required."))
    if output.exists() or output.is_symlink():
        sys.exit(tr("输出位置已存在，请使用新目录。", "Choose a new output directory."))
    rows, issues = checks.inspect(file)
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        sys.exit(tr("请先修复结构问题，再导出预览。", "Fix structural issues before exporting previews."))
    timeout = max(60, len(rows) * 4)
    with TemporaryDirectory(prefix="DeckProof-", dir=tmp) as temp:
        src = Path(temp) / "deck.pptx"
        results = Path(temp) / "images"
        results.mkdir()
        shutil.copyfile(file, src)
        try:
            job = subprocess.run(
                [
                    str(binary),
                    "ppt2photo",
                    str(src),
                    "--output",
                    str(results) + "/",
                    "--suffix",
                    "png",
                    "--dpi",
                    "96",
                    "--timeout",
                    str(timeout),
                    "--json",
                ],
                capture_output=True,
                text=True,
                timeout=timeout + 30,
                check=False,
            )
        except subprocess.TimeoutExpired:
            sys.exit(tr("WPS导出超时，未切换到前台。", "WPS preview export timed out."))
        if job.returncode or '"status":"failed"' in job.stdout:
            sys.exit((job.stdout + job.stderr)[-1200:])
        pages = []
        for p in results.rglob("*.png"):
            match = re.fullmatch(r"page_(\d+)", p.stem)
            if not match:
                continue
            with p.open("rb") as f:
                if f.read(8) != b"\x89PNG\r\n\x1a\n":
                    sys.exit(tr("WPS返回了无效的PNG文件。", "WPS returned an invalid PNG file."))
            pages.append((int(match.group(1)), p))
        if sorted(i for i, _ in pages) != list(range(1, len(rows) + 1)):
            sys.exit(
                tr(
                    f"WPS返回{len(pages)}张图，预期{len(rows)}页。请检查隐藏页、导出格式及页序。",
                    f"Received {len(pages)} images for {len(rows)} slides. Check slide order and hidden slides.",
                )
            )
        output.mkdir(parents=True, exist_ok=False)
        for i, path in pages:
            shutil.copyfile(path, output / f"page_{i:02d}.png")
    print(
        tr(
            f"已导出{len(pages)}页，请检查图片内容。{output}",
            f"Exported {len(pages)} pages for visual inspection in {output}",
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("new_directory", type=Path)
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    args = parser.parse_args()
    checks.LANG = args.lang
    try:
        render(args.pptx, args.new_directory)
    except (OSError, ValueError, KeyError, checks.BadZipFile, checks.ET.ParseError) as exc:
        sys.exit(tr("导出失败", "Export failed") + f" ({exc})")
