# 블로그 md(Velog용)를 기존 html 글 형식으로 바꾸는 간단 변환기
#
# 사용법 (my-blog 폴더에서):
#   python tools/md2html.py posts/<글>.md posts/<글>.html "<제목>" "<한 줄 설명>" <YYYY-MM-DD> "<YYYY년 M월 D일>" "<태그1,태그2,...>"
#
# 지원하는 md: 첫 줄 이모지, ##/### 제목, 문단, 표, ``` 코드, > 인용(안의 - 목록 포함),
#   사진 한 줄 + 바로 아래 *설명* 한 줄(→ figure), 1. 번호 목록, - 목록, **굵게**, *기울임*, `코드`, [링크](주소)
# 사진 주소는 md의 https://basco-git.github.io/my-blog/posts/img/... 를 html에서 img/... 로 바꾼다.
# index.html 카드는 자동으로 넣지 않으니 직접 추가한다.
import html, re, sys

if len(sys.argv) != 8:
    sys.exit(__doc__ or "사용법은 파일 맨 위 주석을 보세요.")

src, dst, title, desc, date, date_ko, tags = sys.argv[1:8]
lines = open(src, encoding="utf-8").read().split("\n")


def inline(t):
    codes = []
    t = re.sub(r"`([^`]+)`", lambda m: codes.append(html.escape(m.group(1))) or f"\0{len(codes)-1}\0", t)
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*(.+?)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<![\"=>])(https?://[^\s<]+)", r'<a href="\1">\1</a>', t)
    t = re.sub(r"\0(\d+)\0", lambda m: f"<code>{codes[int(m.group(1))]}</code>", t)
    return t


def row(l):
    return [c.strip() for c in l.strip().strip("|").split("|")]


out, i = [], 0
first = True
while i < len(lines):
    l = lines[i]
    if not l.strip():
        i += 1; continue
    if first:  # 첫 줄 이모지
        out.append(f'<p class="emoji-line">{l.strip()}</p>'); first = False; i += 1; continue
    if l.startswith("```"):
        j = i + 1; buf = []
        while not lines[j].startswith("```"):
            buf.append(lines[j]); j += 1
        out.append("<pre><code>" + html.escape("\n".join(buf), quote=False) + "</code></pre>"); i = j + 1; continue
    if l.startswith("### "):
        out.append(f"<h3>{inline(l[4:])}</h3>"); i += 1; continue
    if l.startswith("## "):
        out.append(f"<h2>{inline(l[3:])}</h2>"); i += 1; continue
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append(lines[i]); i += 1
        head = row(rows[0]); body = [row(r) for r in rows[2:]]
        t = ["<table>", "  <thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>", "  <tbody>"]
        t += ["    <tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body]
        t += ["  </tbody>", "</table>"]
        out.append("\n".join(t)); continue
    if l.startswith("> "):
        buf = []
        while i < len(lines) and lines[i].startswith(">"):
            buf.append(lines[i][1:].strip()); i += 1
        items = [b[2:] for b in buf if b.startswith("- ")]
        paras = [b for b in buf if b and not b.startswith("- ")]
        inner = "".join(f"<p>{inline(p)}</p>" for p in paras)
        if items:
            inner += "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>"
        out.append(f"<blockquote>\n  {inner}\n</blockquote>"); continue
    m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", l)
    if m:
        srcimg = m.group(2).replace("https://basco-git.github.io/my-blog/posts/", "")
        cap = ""
        if i + 1 < len(lines) and lines[i + 1].startswith("*"):
            cap = inline(lines[i + 1].strip().strip("*")); i += 1
        out.append(f'<figure><img src="{srcimg}" alt="{html.escape(m.group(1))}" loading="lazy"><figcaption>{cap}</figcaption></figure>')
        i += 1; continue
    if re.match(r"\d+\. ", l):
        items = []
        while i < len(lines) and re.match(r"\d+\. ", lines[i]):
            items.append(re.sub(r"^\d+\. ", "", lines[i])); i += 1
        out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>"); continue
    if l.startswith("- "):
        items = []
        while i < len(lines) and lines[i].startswith("- "):
            items.append(lines[i][2:]); i += 1
        out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>"); continue
    buf = []
    while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||>|```|!\[|- |\d+\. )", lines[i]):
        buf.append(inline(lines[i])); i += 1
    out.append("<p>" + "<br>\n".join(buf) + "</p>")

body = "\n".join("      " + (x if x.startswith("<pre>") else x.replace("\n", "\n      ")) for x in out)
tag_html = "\n".join(f'        <span class="tag">{t}</span>' for t in tags.split(","))
page = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · AI 도전 일지</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <a class="logo" href="../">AI 도전<span> 일지</span></a>
      <nav>
        <a href="../">글 목록</a>
        <a href="https://github.com/basco-git/my-blog">GitHub</a>
      </nav>
    </div>
  </header>

  <main class="wrap">
    <article>
      <div class="meta">
        <time datetime="{date}">{date_ko}</time>
{tag_html}
      </div>
      <h1>{html.escape(title)}</h1>

      <!-- 본문은 같은 이름의 .md(Velog용)와 내용·구조를 맞춘다 -->
{body}

      <a class="back" href="../">← 글 목록으로</a>
    </article>
  </main>

  <footer class="site-footer">
    <div class="wrap">© 2026 AI 도전 일지 · GitHub Pages로 배포</div>
  </footer>
</body>
</html>
"""
open(dst, "w", encoding="utf-8", newline="\n").write(page)
print("ok", len(out))
