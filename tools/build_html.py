#!/usr/bin/env python3
"""把 Markdown 笔记生成为单文件 HTML（样式内联，可离线打开、可直接打印）。

用法：
    pip install markdown
    python3 tools/build_html.py docs/01-agent-engineering/Agent工程化实学笔记.md

输出写在同目录、同名的 .html 文件里。
"""

import sys
from pathlib import Path

import markdown

CSS = """
body{max-width:860px;margin:0 auto;padding:40px 24px 80px;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.75;color:#1a1a1a}
h1{font-size:2rem;border-bottom:3px solid #111;padding-bottom:.4em}
h2{margin-top:2em;border-bottom:1px solid #ddd;padding-bottom:.3em}
h3{margin-top:1.6em}
code{background:#f0f0f0;padding:.1em .35em;border-radius:4px;font-size:.92em}
pre{background:#111;color:#eee;padding:16px;overflow:auto;border-radius:8px}
pre code{background:transparent;padding:0}
blockquote{border-left:4px solid #f59e0b;background:#fffbeb;margin:1em 0;padding:.6em 1em}
a{color:#2563eb}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:.95em;display:block;overflow-x:auto}
th,td{border:1px solid #ddd;padding:.45em .6em;text-align:left;vertical-align:top}
th{background:#f5f5f5;white-space:nowrap}
hr{border:none;border-top:1px solid #ddd;margin:2em 0}
img{max-width:100%}
@media(prefers-color-scheme:dark){
body{background:#111;color:#eee}
code{background:#333}
pre{background:#000}
blockquote{background:#2a2110}
h2,th,td,hr{border-color:#444}
th{background:#1c1c1c}
a{color:#7aa7ff}
}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def build(src: Path) -> Path:
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"])
    body = md.convert(src.read_text(encoding="utf-8"))
    title = md.toc_tokens[0]["name"] if md.toc_tokens else src.stem
    dst = src.with_suffix(".html")
    dst.write_text(
        TEMPLATE.format(title=title, css=CSS.strip(), body=body), encoding="utf-8"
    )
    return dst


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arg in sys.argv[1:]:
        dst = build(Path(arg))
        print(f"built: {dst}")


if __name__ == "__main__":
    main()
