#!/usr/bin/env python3
"""Generate SEO chapter HTML pages from docs/*.md into docs/chapters/."""
import html, json, re, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"; OUT = DOCS / "chapters"; OUT.mkdir(exist_ok=True)
BASE = "https://beig-rules.github.io/awesome-rattle"
TODAY = datetime.date.today().isoformat()

def inline(s):
    s = html.escape(s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img alt="\1" src="\2" loading="lazy">', s)
    def link(m):
        t, u = m.group(1), m.group(2)
        if re.match(r'\d\d-[\w-]+\.md$', u): u = u[:-3] + ".html"
        elif u == "../README.md": u = "../"
        elif u.startswith("../examples"): u = "https://github.com/Beig-Rules/awesome-rattle/tree/main/examples"
        elif u.endswith(".md"): u = "https://github.com/Beig-Rules/awesome-rattle/blob/main/docs/" + u
        return f'<a href="{u}">{t}</a>'
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', s)
    return s

def convert(md):
    lines, out, i = md.split("\n"), [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"): buf.append(lines[i]); i += 1
            i += 1; out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>"); continue
        m = re.match(r'(#{1,4})\s+(.*)', l)
        if m:
            lvl = len(m.group(1)); txt = m.group(2)
            fa = ' lang="fa" dir="rtl"' if re.search(r'[؀-ۿ]', txt) else ""
            out.append(f"<h{lvl}{fa}>{inline(txt)}</h{lvl}>"); i += 1; continue
        if l.startswith("|") and i + 1 < len(lines) and re.match(r'\|[\s:|-]+\|', lines[i+1]):
            head = [c.strip() for c in l.strip("|").split("|")]; i += 2; rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(t + "</tbody></table>"); continue
        if re.match(r'\s*([-*]|\d+\.)\s+', l):
            ordered = bool(re.match(r'\s*\d+\.', l)); items = []
            while i < len(lines) and re.match(r'\s*([-*]|\d+\.)\s+', lines[i]):
                items.append(re.sub(r'^\s*([-*]|\d+\.)\s+', '', lines[i])); i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():
                    items[-1] += " " + lines[i].strip(); i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if l.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(re.sub(r'^>\s?', '', lines[i])); i += 1
            txt = " ".join(x for x in buf if x and not x.startswith("[!"))
            out.append(f"<blockquote>{inline(txt)}</blockquote>"); continue
        if not l.strip() or l.strip() == "---": i += 1; continue
        buf = [l.strip()]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'(#{1,4}\s|```|\||>|\s*([-*]|\d+\.)\s)', lines[i]):
            buf.append(lines[i].strip()); i += 1
        txt = " ".join(buf)
        fa = ' lang="fa" dir="rtl"' if len(re.findall(r'[؀-ۿ]', txt)) > 20 else ""
        out.append(f"<p{fa}>{inline(txt)}</p>")
    return "\n".join(out)

chapters = sorted(DOCS.glob("[0-9][0-9]-*.md"))
meta = []
for p in chapters:
    md = p.read_text()
    title = re.search(r'^#\s+(.*)', md, re.M).group(1)
    intro = re.search(r'^\*(.+)\*$', md, re.M)
    desc = (intro.group(1) if intro else title)[:300]
    meta.append((p.stem, title, desc, md))

RELATED = {
 "01": ["03", "04", "06"], "02": ["09", "04", "10"], "03": ["04", "01", "05"],
 "04": ["05", "03", "06"], "05": ["04", "06", "03"], "06": ["04", "05", "10"],
 "07": ["08", "01", "10"], "08": ["07", "04", "09"], "09": ["02", "04", "11"],
 "10": ["01", "06", "07"], "11": ["01", "09", "12"], "12": ["04", "05", "01"],
}
by_num = {s[:2]: (s, t) for s, t, *_ in meta}

for idx, (stem, title, desc, md) in enumerate(meta):
    url = f"{BASE}/chapters/{stem}.html"
    nav = " · ".join(f'<a href="{s}.html">{s[:2]}</a>' for s, *_ in meta)
    prev = f'<a href="{meta[idx-1][0]}.html">← Previous chapter</a>' if idx else ""
    nxt = f'<a href="{meta[idx+1][0]}.html">Next chapter →</a>' if idx < len(meta)-1 else ""
    related = "".join(
        f'<li><a href="{by_num[n][0]}.html">{html.escape(by_num[n][1])}</a></li>'
        for n in RELATED.get(stem[:2], []))
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle",
        "headline": title, "description": desc, "url": url, "inLanguage": ["en", "fa"],
        "datePublished": "2026-12-19", "dateModified": TODAY,
        "author": {"@type": "Person", "name": "Beig-Rules",
        "url": "https://github.com/Beig-Rules"},
        "publisher": {"@type": "Person", "name": "Beig-Rules",
        "url": "https://github.com/Beig-Rules"},
        "isPartOf": {"@type": "WebSite", "name": "awesome-rattle", "url": BASE + "/"},
        "about": ["Rattle programming language", "Anthropic", "AnTT", "formal verification"]},
        ensure_ascii=False)
    crumbs = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "awesome-rattle — Rattle guide A to Z",
             "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Chapters",
             "item": BASE + "/#chapters"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url}]},
        ensure_ascii=False)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Rattle Programming Language Guide — آموزش زبان رتل</title>
<meta name="description" content="{html.escape(desc)} — Rattle programming language guide in English with Persian summary (آموزش زبان برنامه‌نویسی Rattle / رتل).">
<meta name="keywords" content="Rattle programming language, Anthropic Rattle, AnTT, contracts, proofs, formal verification, زبان برنامه‌نویسی Rattle, آموزش رتل">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="fa" href="{BASE}/fa.html">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="awesome-rattle">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{BASE}/og.png">
<script type="application/ld+json">{ld}</script>
<script type="application/ld+json">{crumbs}</script>
<style>
body{{background:#050b1a;color:#e8eefc;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;line-height:1.75;margin:0}}
main{{max-width:820px;margin:0 auto;padding:24px 20px 64px}}
a{{color:#38e1ff}} code{{background:#0d1b36;padding:1px 6px;border-radius:5px;font-size:.92em}}
pre{{background:#0a1730;padding:16px;border-radius:12px;overflow-x:auto}} pre code{{background:none;padding:0}}
table{{border-collapse:collapse;width:100%;display:block;overflow-x:auto}} th,td{{border:1px solid #22355e;padding:8px 10px;text-align:left}}
blockquote{{border-inline-start:4px solid #f5b301;margin:16px 0;padding:4px 16px;background:#0a1730;border-radius:0 10px 10px 0}}
nav.top{{display:flex;flex-wrap:wrap;gap:10px;padding:16px 20px;border-bottom:1px solid #1b2c52;max-width:820px;margin:0 auto}}
footer{{max-width:820px;margin:0 auto;padding:24px 20px;border-top:1px solid #1b2c52;color:#9db4dd}}
[dir=rtl]{{font-family:Tahoma,system-ui,sans-serif}}
.meta{{color:#9db4dd;font-size:.92em}}
</style>
</head>
<body>
<nav class="top"><a href="../">awesome-rattle — Rattle guide A to Z</a> {nav}</nav>
<main>
<p class="meta">By <a href="https://github.com/Beig-Rules" rel="author">Beig-Rules</a> · Last updated <time datetime="{TODAY}">{TODAY}</time> · <a href="../fa.html" lang="fa">نسخه فارسی راهنما</a></p>
{convert(md)}
<p>{prev} {nxt}</p>
<section aria-label="Related chapters">
<h2>Related chapters</h2>
<ul>{related}</ul>
<p>New to Rattle? Start with <a href="../install-rattle.html">how to install and run Rattle</a>,
compare it in <a href="../rattle-vs-rust.html">Rattle vs Rust</a>, or read the
<a href="../fa.html" lang="fa">آموزش فارسی زبان برنامه‌نویسی Rattle</a>.</p>
</section>
</main>
<footer>© 2026 <a href="https://github.com/Beig-Rules">Beig-Rules</a> · <a href="https://github.com/Beig-Rules/awesome-rattle">Star awesome-rattle on GitHub</a> · Rattle is Anthropic's research preview — not production software.</footer>
</body>
</html>"""
    (OUT / f"{stem}.html").write_text(page)

urls = [(BASE + "/", "1.0"), (BASE + "/fa.html", "0.9"),
        (BASE + "/rattle-vs-rust.html", "0.9"), (BASE + "/install-rattle.html", "0.9")] + \
       [(f"{BASE}/chapters/{s}.html", "0.8") for s, *_ in meta]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>{p}</priority></url>\n" for u, p in urls)
sitemap += "</urlset>\n"
(DOCS / "sitemap.xml").write_text(sitemap)
print("chapters:", len(meta), "sitemap urls:", len(urls))
