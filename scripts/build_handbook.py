#!/usr/bin/env python3
"""
Build the DegrowthEd handbook PDF from handbook/handbook.md.

    python scripts/build_handbook.py

Output:
    site/downloads/DegrowthEd-Handbook.pdf   (linked from the website)
    site/downloads/DegrowthEd-Alliance-Building-Resources.pdf   (Appendix A on its own)
    site/downloads/DegrowthEd-Discussion-Content-List.pdf       (Appendix B on its own)
    build/handbook.html                      (the intermediate HTML, handy for debugging)

The two stand-alone PDFs are cut from the same handbook.md, so they always match it.

All layout lives in handbook/handbook.css (and colors/fonts in site/css/tokens.css),
so editing the words in handbook.md never requires touching this script.
"""
import html
import re
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "handbook" / "handbook.md"
CSS = ROOT / "handbook" / "handbook.css"
OUT_PDF = ROOT / "site" / "downloads" / "DegrowthEd-Handbook.pdf"
OUT_HTML = ROOT / "build" / "handbook.html"


def split_front_matter(text):
    """Read the simple `key: value` block between the leading --- lines."""
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


# The name is never set in all caps (so "Ed" never reads as "ED"); the .name class
# switches capitals off wherever a heading style would otherwise force them.
NAME_HTML = '<span class="name">Degrowth<span class="ed">Ed</span></span>'


def wordmark(title):
    """Render 'DegrowthEd' with the 'Ed' set apart, wherever it appears in the title."""
    t = html.escape(title)
    return t.replace("DegrowthEd", NAME_HTML)


def build_toc(body_html):
    """Contents list: every ## heading, plus any ### heading tagged {.in-toc}."""
    items = []
    for m in re.finditer(r'<h([23])([^>]*)>(.*?)</h\1>', body_html, re.S):
        level, attrs, inner = m.groups()
        id_m = re.search(r'id="([^"]+)"', attrs)
        if not id_m:
            continue
        if level == "3" and "in-toc" not in attrs:
            continue
        text = re.sub(r"<[^>]+>", "", inner).strip()
        items.append(
            f'<li class="toc-l{level}"><a href="#{id_m.group(1)}">{text}</a></li>'
        )
    return '<ol class="toc-list">' + "\n".join(items) + "</ol>"


def polish(body_html):
    # Never hyphenate the words "degrowth"/"DegrowthEd" across a line break
    # (only touches text between tags, never attributes or links).
    def nohy(seg):
        return re.sub(r"\b([Dd]egrowth(?:Ed)?)\b", r'<span class="nohy">\1</span>', seg)
    body_html = re.sub(r">([^<]+)<", lambda m: ">" + nohy(m.group(1)) + "<", body_html)

    # Typographic dash: " - " between words becomes an en dash.
    body_html = body_html.replace(" - ", " \u2013 ")
    # Style "Example joint angle:" bullets as call-outs.
    body_html = re.sub(
        r"<li>(\s*<em>Example joint angle:?</em>)",
        r'<li class="joint-angle">\1',
        body_html,
    )
    # Wrap each ## heading and everything after it in a <section>, copying the
    # heading's classes (e.g. {.new-page .appendix}) onto the section for CSS.
    # Short running-header label: the part of a ## heading before " - " (e.g. "Appendix A").
    def add_short(m):
        text = re.sub(r"<[^>]+>", "", m.group(2)).split(" \u2013 ")[0].strip()
        return f'<h2{m.group(1)} data-short="{html.escape(text, quote=True)}">{m.group(2)}</h2>'
    body_html = re.sub(r"<h2([^>]*)>(.*?)</h2>", add_short, body_html, flags=re.S)

    parts = re.split(r"(?=<h2[ >])", body_html)
    out = []
    for part in parts:
        if not part.strip():
            continue
        cls = re.match(r'<h2[^>]*class="([^"]*)"', part)
        cls_attr = f' class="{cls.group(1)}"' if cls else ""
        out.append(f"<section{cls_attr}>\n{part}</section>")
    return "\n".join(out)


def mark_ed_in_headings(body_html):
    """Keep DegrowthEd in its own mixed case inside uppercase headings."""
    def fix(m):
        return m.group(1) + m.group(2).replace("DegrowthEd", NAME_HTML) + m.group(3)
    return re.sub(r"(<h2[^>]*>)(.*?)(</h2>)", fix, body_html, flags=re.S)


def to_html(md_text):
    md = markdown.Markdown(
        extensions=["extra", "attr_list", "toc", "sane_lists", "smarty"],
        extension_configs={"toc": {"permalink": False}},
    )
    return polish(md.convert(md_text))


# Stand-alone downloads cut from the handbook: (start heading, new title, output file, text swaps)
EXTRACTS = [
    ("## Appendix A - ", "Alliance building and mapping resources",
     "DegrowthEd-Alliance-Building-Resources.pdf", []),
    ("## Appendix B - ", "Discussion group content list",
     "DegrowthEd-Discussion-Content-List.pdf",
     [("(see the template in Appendix C)", "(see the DegrowthEd discussion guide template)")]),
]


def build_extract(md_text, start, title, filename, swaps):
    i = md_text.index(start)
    nxt = md_text.find("\n## ", i + 1)
    section = md_text[i:] if nxt == -1 else md_text[i:nxt]
    first, rest = section.split("\n", 1)
    section = f"## {title} {{.appendix}}\n" + rest
    for a, b in swaps:
        section = section.replace(a, b)
    body = mark_ed_in_headings(to_html(section))
    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<link rel="stylesheet" href="{CSS.as_uri()}">
<style>@page {{ @bottom-left {{ content: "DegrowthEd"; }} }}
.extract-brand {{ display: flex; align-items: center; gap: 8pt; margin: 0 0 0.2in; font-family: var(--font-display); font-size: 15pt; color: var(--dark); }}
.extract-brand img {{ width: 0.32in; height: 0.32in; }}
.extract-brand .ed {{ color: var(--red); }}</style>
</head><body>
<div class="extract-brand"><img src="{(ROOT / 'site/assets/mark.svg').as_uri()}" alt="">{NAME_HTML}</div>
<main class="content">
{body}
</main></body></html>"""
    out = OUT_PDF.parent / filename
    HTML(string=doc, base_url=str(ROOT)).write_pdf(str(out))
    print(f"Built {out.relative_to(ROOT)}")


def main():
    text = SRC.read_text(encoding="utf-8")
    meta, md_text = split_front_matter(text)

    body = to_html(md_text)
    toc_source = body
    body = mark_ed_in_headings(body)

    title = meta.get("title", "DegrowthEd Handbook")
    subtitle = meta.get("subtitle", "")
    version = meta.get("version", "")
    date = meta.get("date", "")
    version_line = " · ".join(x for x in [f"Version {version}" if version else "", date] if x)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{CSS.as_uri()}">
</head>
<body>
<section class="cover">
  <img class="cover-mark" src="{(ROOT / 'site/assets/mark-light.svg').as_uri()}" alt="">
  <div class="cover-text">
    <h1 class="cover-title">{wordmark(title)}</h1>
    <p class="cover-subtitle">{html.escape(subtitle)}</p>
  </div>
  <p class="cover-version">{html.escape(version_line)}</p>
</section>

<nav class="toc">
  <h2 class="toc-title">Contents</h2>
  {build_toc(toc_source)}
</nav>

<main class="content">
{body}
</main>
</body>
</html>"""

    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(doc, encoding="utf-8")
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=doc, base_url=str(ROOT)).write_pdf(str(OUT_PDF))
    print(f"Built {OUT_PDF.relative_to(ROOT)}")

    for start, title, filename, swaps in EXTRACTS:
        build_extract(md_text, start, title, filename, swaps)


if __name__ == "__main__":
    sys.exit(main())
