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
PRACTICE = [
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
CHAPTERS = []
for src in sorted((ROOT / 'reading').glob('*.md')):
    title, _, intro = src.read_text(encoding='utf-8').splitlines()[:3]
    CHAPTERS.append((src.relative_to(ROOT).as_posix(), src.stem[3:] + ".html",
                     title.split("　",1)[1], intro))
REFERENCE = [("DATA.md", "data.html", "图表与数据来源", "论文图表索引与下载")]
PAGES = CHAPTERS + REFERENCE + PRACTICE + MORE
LINKS = {s: d for s, d, _, _ in PAGES}
LINKS.update({"README.md": "index.html", "docs/index.html": "index.html",
              "docs/big-sleep-contents.jpg": "big-sleep-contents.jpg",
              "data/pairs.csv": "pairs.csv", "LICENSE": "cc-by.txt", "LICENSE-CODE": "mit.txt"})


for filename in ("timing", "prices", "horizon"):
    LINKS[f"data/{filename}.csv"] = f"{filename}.csv"


def records(key):
    with (ROOT / "data" / (key + ".csv")).open(encoding="utf-8", newline="") as f:
        return html.escape(json.dumps(list(csv.DictReader(f)), separators=(",", ":"), ensure_ascii=False), quote=True)


def rebase(source, target):
    if target.startswith("https://jyideng.github.io/Big-Sleep-Course-101/"):
        relative = target.split("Big-Sleep-Course-101/", 1)[1]
        return ("index.html" if not relative or relative.startswith("#") else "") + relative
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
        if token.type == "heading_open" and token.tag == "h3" and tokens[i+1].content.startswith("练习　"):
            token.attrSet("id", "exercise")
        if token.type == "html_block" and not re.fullmatch(r"\s*(?:</?details>|<summary>[^<>]*</summary>)+\s*", token.content.strip().replace("\n", "")):
            raise ValueError("Only native details blocks are allowed")
        for t in token.children or []:
            if t.type == "link_open":
                t.attrSet("href", rebase(source, t.attrGet("href")))
            if t.type == "image":
                t.attrSet("src", rebase(source, t.attrGet("src")))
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
<meta name="theme-color" content="#ffffff">
<link rel="stylesheet" href="style.css"><link rel="icon" href="moon.svg" type="image/svg+xml">
<script src="course.js" defer></script>
</head><body class="{'home' if home else 'reader'}">
<a class="skip" href="#main">跳到正文</a>
<header class="mast"><div class="wrap mast-in">
<a href="index.html" class="brand"><img alt="" src="moon.svg" width="33" height="33">大眠理论</a>
<nav aria-label="主要导航"><a class="start-link" href="index.html">首页</a><a href="index.html#chapters">全书目录</a><a href="data.html">数据来源</a><a href="index.html#resources">练习与附录</a><a class="git" href="{SOURCE}">GitHub <span aria-hidden="true">↗</span></a></nav>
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
        marker = f"第{'一二三四五六七八九十'[i]}章"
        assert original == marker + "　" + label
        title = label
    else:
        marker, title = original.split("　", 1) if "　" in original else ("练习与资料", original)
    side = f'<nav class="side" aria-label="阅读目录"><h2>全书目录</h2>{link_list(CHAPTERS,path)}{link_list(REFERENCE,path)}<h2>教学案例</h2>{link_list(PRACTICE,path)}<h2>练习与资料</h2>{link_list(MORE,path)}</nav>'
    if path == "sources.html":
        for before, key, name in [("s2","prices","选一项测试，查看首末报价"),("s4","horizon","选择模型，比较两种成功率")]:
            part = f'<figure class="explore" data-kind="{key}" data-rows="{records(key)}"><label>{name}<select></select></label><div aria-live="polite"></div><figcaption>据 Liu 与 Zheng 的附录表 {"8" if key=="prices" else "9"} 重绘　<a href="data.html">查看数据说明 ↗</a></figcaption></figure>'
            anchor = f'<h2 id="{before}">'
            assert anchor in body
            body = body.replace(anchor, part + anchor)
    if path == "work.html":
        body += (ROOT / "tools/web/effort.html").read_text(encoding="utf-8")
    if path == "timing.html":
        body = body.replace('<h2 id="s4">', chart() + '<h2 id="s4">')
    jumps = "".join(f'<a href="#{ident}">{html.escape(name)}</a>' for ident, name in toc)
    lead = ""
    if i < len(CHAPTERS):
        lead, section, rest = body.partition('<h2 id="s1">')
        body = section + rest
        exercise = re.search(r'<h3 id="exercise">(.+?)</h3>', body)
        assert exercise and body.count('<th>填写示例</th>') == 1, source
        jumps += f'<a class="exercise-link" href="#exercise">{exercise[1]} →</a>'
    prev = ('index.html', '课程首页') if i == 0 else (PAGES[i-1][1], PAGES[i-1][2])
    nxt = (PAGES[i+1][1], PAGES[i+1][2]) if i + 1 < len(PAGES) else ('index.html', '课程首页')
    links = f'<nav class="turn"><a href="{prev[0]}">← {prev[1]}</a><a href="{nxt[0]}">{nxt[1]} →</a></nav>'
    if (source, path, label, desc) in PRACTICE:
        marker = "附录 · 教学案例 " + str(PRACTICE.index((source, path, label, desc))+1)
    body = f"""<main id="main" class="wrap shell" tabindex="-1">{side}
<article class="lesson" tabindex="0" aria-label="正文">
<div class="byline"><a href="index.html#chapters">大眠理论</a><span>/</span>{marker}
<a class="source" href="{SOURCE}/blob/main/{source}">Markdown 原文 ↗</a></div>
<h1>{html.escape(title)}</h1>
{lead}<details class="jump" open><summary>本页目录</summary>{jumps}</details>
{body}
{links}</article></main>"""
    return frame(label, body, desc)


def chart():
    source = (ROOT / "tools/web/chart.html").read_text(encoding="utf-8")
    return source.replace("@@TIMING@@", records("timing"))


def home_page():
    parts = ["理解大眠", "在学校和职场", "几个月到几年", "让 AI 独立工作", "重新开工与汇报"]
    lessons = ""
    for i, (src, path, title, _) in enumerate(CHAPTERS):
        if i % 2 == 0:
            lessons += f'<div class="part"><span>0{i//2+1}</span>{parts[i//2]}</div>'
        lessons += f'<section class="topic"><h3><a href="{path}"><small>第{"一二三四五六七八九十"[i]}章</small>{title} <i>↗</i></a></h3>'
        for anchor, heading in render(src)[1]:
            n, text = heading.split("　", 1)
            lessons += f'<a href="{path}#{anchor}"><span>{n}</span>{text}</a>'
        lessons += "</section>"
    materials = "".join(
        f'<a class="resource" href="{path}"><b>{title} <span aria-hidden="true">↗</span></b><span>{desc}</span></a>'
        for _, path, title, desc in MORE[:5])
    cases = "".join(f'<a href="{path}">{i}　{title} ↗</a>' for i,(_,path,title,_) in enumerate(PRACTICE,1))
    with (ROOT / "data/pairs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    totals = {method: [sum(row[method] == row["first"] for row in rows if int(row["pair"]) == n)
                       for n in range(1, 21)] for method in ("old", "new")}
    body = (ROOT / "tools/web/home.html").read_text(encoding="utf-8")
    body = body.replace("@@CHART@@", chart()).replace("@@CASES@@", cases)
    body = body.replace("@@LESSONS@@", lessons).replace("@@MATERIALS@@", materials)
    body = body.replace("@@SCORES@@", json.dumps(totals, separators=(",", ":")))
    return frame("大眠理论", body, "写给学生和职场新人的 AI 科普读物。十章四十节，用课堂实验、工作记录和历史模拟讨论今天学什么、何时等待和怎样交接。", True)


def main():
    OUT.mkdir(exist_ok=True)
    for source in ("LICENSE", "LICENSE-CODE", "data/pairs.csv", "data/timing.csv", "data/prices.csv", "data/horizon.csv"):
        shutil.copyfile(ROOT / source, OUT / LINKS[source])
    for i, (_, path, _, _) in enumerate(PAGES):
        (OUT / path).write_text(reading_page(i), encoding="utf-8")
    (OUT / "index.html").write_text(home_page(), encoding="utf-8")
    print(f"Built {len(PAGES)+1} static pages")


if __name__ == "__main__":
    main()
