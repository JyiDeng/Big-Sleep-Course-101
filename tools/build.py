"""Build portable, static reading pages from the same Markdown used on GitHub."""

import csv
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
SOURCE = "https://github.com/JyiDeng/Big-Sleep-Course-101"
MD = MarkdownIt("commonmark", {"html": True}).enable("table")
CHAPTERS = [
    ("chapters/01-practice.md", "practice.html", "哪些能力值得亲自练", "用一个反例，检查自己是否能判断 AI 的回答。"),
    ("chapters/02-wait.md", "wait.html", "今天动手，还是等下一代模型", "同时计算完成时间和错过期限的可能性。"),
    ("chapters/03-delegate.md", "delegate.html", "睡前怎样交代一项研究", "先交出两组数据，看程序遇到缺项会怎么做。"),
    ("chapters/04-return.md", "return.html", "什么情况值得叫醒你", "分清需要通知、可以等待和应当暂停的操作。"),
    ("chapters/05-defend.md", "defend.html", "醒来后如何为结果答辩", "从四十条预测出发，解释两个相反的排名。"),
]
MORE = [
    ("practice/challenge.md", "challenge.html", "十分钟盲审", "核对四个案例，找出可以交接的一项。"),
    ("practice/README.md", "reproduce.html", "复算指南", "用 Python 复算分数，给程序制造四种情况。"),
    ("worksheets/handoff.md", "handoff.html", "离开前的交接单", "记录目标、权限、停止条件和手算样例。"),
    ("worksheets/review.md", "review.html", "早晨的复核与恢复记录", "从原始记录回到结论，决定接下来做什么。"),
    ("TEACHING.md", "teaching.html", "教学安排", "五次讨论课和十六周教学计划。"),
    ("CREDITS.md", "credits.html", "创作说明与参考资料", "原图致谢、参考阅读与许可说明。"),
    ("CONTRIBUTING.md", "contribute.html", "参与改进", "运行测试和重新构建静态页面。"),
]
PAGES = CHAPTERS + MORE
LINKS = {s: d for s, d, _, _ in PAGES}
LINKS.update({"README.md": "index.html", "docs/index.html": "index.html",
              "data/pairs.csv": "pairs.csv", "LICENSE": "cc-by.txt", "LICENSE-CODE": "mit.txt"})


def rebase(source, target):
    if target.startswith("https://jyideng.github.io/Big-Sleep-Course-101/"):
        return "index.html" + target.split("Big-Sleep-Course-101/", 1)[1]
    split = urlsplit(target)
    if split.scheme or not split.path:
        return target
    path = (ROOT / source).parent.joinpath(split.path).resolve().relative_to(ROOT)
    result = LINKS[str(path)]
    return result + ("#" + split.fragment if split.fragment else "")


def render(source):
    tokens = MD.parse((ROOT / source).read_text(encoding="utf-8"))
    original = tokens[1].content
    if tokens[0].tag != "h1":
        raise ValueError(source)
    tokens = tokens[3:]
    toc = []
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            ident = "s" + str(len(toc)+1)
            token.attrSet("id", ident)
            toc.append((ident, tokens[i+1].content))
        if token.type == "html_block" and not re.fullmatch(r"\s*(?:</?details>|<summary>[^<>]*</summary>)+\s*", token.content.strip().replace("\n", "")):
            raise ValueError("Only native details blocks are allowed")
        for t in token.children or []:
            if t.type == "link_open":
                t.attrSet("href", rebase(source, t.attrGet("href")))
            if t.type == "html_inline":
                raise ValueError("Use plain Markdown")
    content = MD.renderer.render(tokens, MD.options, {})
    content = content.replace("<table>", '<div class="table-scroll" tabindex="0" role="region" aria-label="数据表格，可横向滚动"><table>')
    return original, toc, content.replace("</table>", "</table></div>")


def frame(title, text, desc, home=False):
    page_title = "大眠理论 · Big Sleep Course 101" if home else title + " · 大眠理论"
    return f"""<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="theme-color" content="#faf9f5">
<link rel="stylesheet" href="style.css"><link rel="icon" href="moon.svg" type="image/svg+xml">
<script src="course.js" defer></script>
</head><body class="{'home' if home else 'reader'}">
<a class="skip" href="#main">跳到正文</a>
<header class="mast"><div class="wrap mast-in">
<a href="index.html" class="brand"><img alt="" src="moon.svg" width="33" height="33">大眠理论</a>
<nav aria-label="主要导航"><a href="index.html#chapters">课程目录</a><a href="index.html#lab">试算等待时间</a><a href="index.html#resources">工作表</a><a class="git" href="{SOURCE}">GitHub <span aria-hidden="true">↗</span></a></nav>
</div></header>
{text}
<footer class="wrap foot"><div><b>大眠理论</b>　<span>Big Sleep Course 101</span></div>
<div><a href="credits.html">原图致谢与参考资料</a><a href="https://creativecommons.org/licenses/by/4.0/deed.zh-hans">CC BY 4.0</a><a href="mit.txt">MIT</a></div></footer>
</body></html>
"""


def link_list(pages, here):
    links = []
    for i, (_, path, label, _) in enumerate(pages, 1):
        active = ' aria-current="page"' if here == path else ""
        num = f'<small>{i:02d}</small>' if pages is CHAPTERS else ""
        links.append(f'<a href="{path}"{active}>{num}{label}</a>')
    return "".join(links)


def reading_page(i):
    source, path, label, desc = PAGES[i]
    original, toc, body = render(source)
    if i < len(CHAPTERS):
        marker = f"第{'一二三四五'[i]}章"
        assert original == marker + "　" + label
        title = label
    else:
        marker, title = original.split("　", 1) if "　" in original else ("练习与资料", original)
    side = f'<nav class="side" aria-label="阅读目录"><h2>五章讲义</h2>{link_list(CHAPTERS,path)}<h2>练习与资料</h2>{link_list(MORE,path)}</nav>'
    jumps = "".join(f'<a href="#{ident}">{html.escape(name)}</a>' for ident, name in toc)
    prev = ('index.html', '课程首页') if i == 0 else (PAGES[i-1][1], PAGES[i-1][2])
    nxt = (PAGES[i+1][1], PAGES[i+1][2]) if i + 1 < len(PAGES) else ('index.html', '课程首页')
    links = f'<nav class="turn"><a href="{prev[0]}">← {prev[1]}</a><a href="{nxt[0]}">{nxt[1]} →</a></nav>'
    body = f"""<main id="main" class="wrap shell">{side}
<article class="lesson">
<div class="byline"><a href="index.html#chapters">大眠理论</a><span>/</span>{marker}
<a class="source" href="{SOURCE}/blob/main/{source}">Markdown 原文 ↗</a></div>
<h1>{html.escape(title)}</h1>
<details class="jump"><summary>本页目录</summary>{jumps}</details>
{body}
{links}</article></main>"""
    return frame(label, body, desc)


def home_page():
    lessons = "".join(
        f'<a class="row" href="{path}"><span class="num">{i:02d}</span>'
        f'<span><b>{title}</b><span class="dek">{desc}</span></span><span class="arrow" aria-hidden="true">↗</span></a>'
        for i, (_, path, title, desc) in enumerate(CHAPTERS, 1))
    materials = "".join(
        f'<a class="resource" href="{path}"><b>{title} <span aria-hidden="true">↗</span></b><span>{desc}</span></a>'
        for _, path, title, desc in MORE[:5])
    with (ROOT / "data/pairs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    totals = {method: [sum(row[method] == row["first"] for row in rows if int(row["pair"]) == n)
                       for n in range(1, 21)] for method in ("old", "new")}
    body = (ROOT / "tools/web/home.html").read_text(encoding="utf-8")
    body = body.replace("@@LESSONS@@", lessons).replace("@@MATERIALS@@", materials)
    body = body.replace("@@SCORES@@", json.dumps(totals, separators=(",", ":")))
    return frame("大眠理论", body, "一门讨论学习、等待和科研分工的中文开放课程。用五章讲义、可复算数据和互动实验，判断哪些步骤可以放心交给 AI。", True)


def main():
    OUT.mkdir(exist_ok=True)
    for source in ("LICENSE", "LICENSE-CODE", "data/pairs.csv"):
        shutil.copyfile(ROOT / source, OUT / LINKS[source])
    for i, (_, path, _, _) in enumerate(PAGES):
        (OUT / path).write_text(reading_page(i), encoding="utf-8")
    (OUT / "index.html").write_text(home_page(), encoding="utf-8")
    print(f"Built {len(PAGES)+1} static pages")


if __name__ == "__main__":
    main()
