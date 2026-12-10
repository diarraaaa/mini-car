#!/usr/bin/env python3
"""
Build the mini-car course website from the project's markdown docs.

    python site/build.py

Reads README.md and docs/*.md, renders them to static HTML, and writes the
result into site/. The output needs no web server: open site/index.html
directly in a browser.

Requires: pip install markdown
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit("Missing dependency. Run:  pip install markdown")

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "site"

# --------------------------------------------------------------------------
# Course structure. Order matters: it is the recommended reading order, and
# it drives the sidebar, the progress bar and the prev/next links.
# --------------------------------------------------------------------------
CHAPTERS = [
    {
        "slug": "electronics-101",
        "source": DOCS / "electronics-101.md",
        "title": "Electronics from scratch",
        "kicker": "Chapter 1",
        "blurb": "Voltage and current, what ground really means, why a pin "
                 "cannot drive a motor, the H-bridge, PWM. Ends with exercises "
                 "you can do today with only an Arduino and a USB cable.",
        "minutes": 25,
    },
    {
        "slug": "reading-diagrams",
        "source": DOCS / "reading-diagrams.md",
        "title": "Reading diagrams",
        "kicker": "Chapter 2",
        "blurb": "Pinouts, wiring diagrams, schematics and datasheets — what "
                 "each is for, which ones matter now, and which to skip.",
        "minutes": 12,
    },
    {
        "slug": "build-guide",
        "source": ROOT / "README.md",
        "title": "The build guide",
        "kicker": "Chapter 3",
        "blurb": "The project itself: wiring, the stage-by-stage plan, the "
                 "test procedure and the troubleshooting table.",
        "minutes": 15,
    },
    {
        "slug": "bom",
        "source": DOCS / "bom.md",
        "title": "What to buy",
        "kicker": "Chapter 4",
        "blurb": "Parts per stage, and the ones that will actually block you. "
                 "Includes how to measure stall current.",
        "minutes": 12,
    },
    {
        "slug": "architecture",
        "source": DOCS / "architecture.md",
        "title": "System architecture",
        "kicker": "Reference",
        "blurb": "How the pieces fit: the command protocol, the pin map, the "
                 "power layout and the open questions.",
        "minutes": 12,
    },
]

# Interactive extra, listed in the sidebar but not a markdown chapter.
VIEWER = {"slug": "3d/electronics", "title": "3D model of the car"}

# --------------------------------------------------------------------------
# Rewrites: the docs link to each other by filename. Point them at pages.
# --------------------------------------------------------------------------
LINK_MAP = {
    "../README.md": "build-guide.html",
    "README.md": "build-guide.html",
    "docs/electronics-101.md": "electronics-101.html",
    "docs/reading-diagrams.md": "reading-diagrams.html",
    "docs/bom.md": "bom.html",
    "docs/architecture.md": "architecture.html",
    "electronics-101.md": "electronics-101.html",
    "reading-diagrams.md": "reading-diagrams.html",
    "bom.md": "bom.html",
    "architecture.md": "architecture.html",
    "docs/3d/electronics.html": "3d/electronics.html",
    "3d/electronics.html": "3d/electronics.html",
    "docs/wiring-stage1.svg": "assets/wiring-stage1.svg",
    "wiring-stage1.svg": "assets/wiring-stage1.svg",
    "docs/architecture.png": "assets/architecture.png",
    "architecture.png": "assets/architecture.png",
}


def strip_site_only(md_text: str) -> str:
    """Remove blocks the docs need but the course page does not.

    Wrap repo-only navigation in the source markdown like this:

        <!-- site:skip-start -->
        ...text that only makes sense in the repo...
        <!-- site:skip-end -->
    """
    return re.sub(
        r"[ \t]*<!--\s*site:skip-start\s*-->.*?<!--\s*site:skip-end\s*-->[ \t]*\n?",
        "",
        md_text,
        flags=re.DOTALL,
    )


def rewrite_links(md_text: str) -> str:
    """Repoint inline markdown links and images at the generated pages."""
    def sub(match: re.Match) -> str:
        bang, label, target = match.group(1), match.group(2), match.group(3).strip()
        if target in LINK_MAP:
            new = LINK_MAP[target]
        elif target.startswith("figures/"):
            new = "assets/" + target            # docs/figures -> site/assets/figures
        elif target.startswith("docs/figures/"):
            new = "assets/" + target[len("docs/"):]
        else:
            new = target
        return f"{bang}[{label}]({new})"

    return re.sub(r"(!?)\[([^\]]*)\]\(([^)]+)\)", sub, md_text)


def slugify(text: str) -> str:
    text = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[\s_]+", "-", text).strip("-")


def render(md_text: str):
    """Return (html, headings) where headings is a list of (id, text)."""
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
        extension_configs={"toc": {"toc_depth": "2-2"}},
    )
    html = md.convert(md_text)
    headings = [(t["id"], t["name"]) for t in md.toc_tokens]
    return html, headings


# --------------------------------------------------------------------------
# Page template
# --------------------------------------------------------------------------
def sidebar(active_slug: str) -> str:
    rows = [
        '<a class="brand" href="index.html">'
        '<span class="brand-mark">⬣</span>'
        '<span><strong>Mini-car</strong><em>build &amp; learn</em></span></a>',
        '<div class="progress-wrap">'
        '<div class="progress-bar"><i id="progress-fill"></i></div>'
        '<span id="progress-label">0 of %d read</span></div>' % len(CHAPTERS),
        '<nav>',
    ]
    for ch in CHAPTERS:
        cls = "nav-item active" if ch["slug"] == active_slug else "nav-item"
        rows.append(
            f'<a class="{cls}" href="{ch["slug"]}.html" data-slug="{ch["slug"]}">'
            f'<span class="tick" aria-hidden="true"></span>'
            f'<span class="nav-text"><em>{ch["kicker"]}</em>{ch["title"]}</span></a>'
        )
        if ch["slug"] == active_slug and ch.get("_headings"):
            rows.append('<div class="subnav">')
            for hid, text in ch["_headings"]:
                rows.append(f'<a href="#{hid}">{text}</a>')
            rows.append("</div>")
    rows.append(
        f'<a class="nav-item extra" href="{VIEWER["slug"]}.html" target="_blank" '
        f'rel="noopener"><span class="tick ghost" aria-hidden="true"></span>'
        f'<span class="nav-text"><em>Interactive</em>{VIEWER["title"]} ↗</span></a>'
    )
    rows.append("</nav>")
    return "\n".join(rows)


def page(title: str, body: str, active_slug: str, *, home: bool = False) -> str:
    return f"""<!doctype html>
<!-- GENERATED FILE — do not edit by hand.
     Edit the markdown in docs/ (or README.md), then run: python site/build.py
     style.css and course.js are hand-written and are never overwritten. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Mini-car course</title>
<link rel="stylesheet" href="style.css">
</head>
<body{' class="home"' if home else ''}>
<button id="menu-toggle" aria-label="Menu">☰</button>
<aside id="sidebar">
{sidebar(active_slug)}
</aside>
<main>
{body}
</main>
<script src="course.js"></script>
</body>
</html>
"""


def chapter_body(ch: dict, html: str, index: int) -> str:
    prev_ch = CHAPTERS[index - 1] if index > 0 else None
    next_ch = CHAPTERS[index + 1] if index + 1 < len(CHAPTERS) else None

    nav = ['<nav class="pager">']
    if prev_ch:
        nav.append(
            f'<a class="pager-link prev" href="{prev_ch["slug"]}.html">'
            f'<em>Previous</em>{prev_ch["title"]}</a>'
        )
    else:
        nav.append('<a class="pager-link prev" href="index.html">'
                   '<em>Back to</em>Course home</a>')
    if next_ch:
        nav.append(
            f'<a class="pager-link next" href="{next_ch["slug"]}.html">'
            f'<em>Next</em>{next_ch["title"]}</a>'
        )
    nav.append("</nav>")

    return f"""<article>
  <header class="chapter-head">
    <p class="kicker">{ch["kicker"]} &middot; about {ch["minutes"]} min</p>
    <h1>{ch["title"]}</h1>
    <p class="blurb">{ch["blurb"]}</p>
    <label class="done-toggle">
      <input type="checkbox" id="done" data-slug="{ch["slug"]}">
      <span>Mark this chapter as read</span>
    </label>
  </header>
  <div class="prose">
{html}
  </div>
{"".join(nav)}
</article>"""


def home_body() -> str:
    cards = []
    for ch in CHAPTERS:
        cards.append(f"""    <a class="card" href="{ch["slug"]}.html" data-slug="{ch["slug"]}">
      <span class="tick" aria-hidden="true"></span>
      <p class="kicker">{ch["kicker"]} &middot; {ch["minutes"]} min</p>
      <h3>{ch["title"]}</h3>
      <p>{ch["blurb"]}</p>
    </a>""")

    return f"""<article class="home-article">
  <header class="hero">
    <p class="kicker">A build-along course</p>
    <h1>Build a self-driving mini-car</h1>
    <p class="lede">
      Four wheels, an Arduino, a camera and a laptop that decides where to go.
      This course starts from no electronics knowledge at all and walks to a
      car that drives itself.
    </p>
    <div class="hero-actions">
      <a class="btn" href="{CHAPTERS[0]["slug"]}.html">Start chapter 1</a>
      <a class="btn ghost" href="{VIEWER["slug"]}.html" target="_blank" rel="noopener">
        Open the 3D model ↗
      </a>
    </div>
  </header>

  <figure class="hero-figure">
    <img src="assets/wiring-stage1.svg" alt="Stage 1 wiring diagram">
    <figcaption>What you will have wired by the end of chapter 3.</figcaption>
  </figure>

  <section class="note">
    <h2>You can start today with nothing</h2>
    <p>
      Chapter 1 ends with exercises that need only an Arduino and a USB cable.
      You will watch the safety watchdog stop a car that has no motors yet.
      Nothing can be damaged, and you learn the whole command system before
      spending anything.
    </p>
  </section>

  <h2 class="section-title">The course</h2>
  <div class="cards">
{chr(10).join(cards)}
  </div>

  <section class="note stages">
    <h2>Where this is going</h2>
    <ol>
      <li><strong>Stage 1 — it moves.</strong> Arduino, motor driver, four
        motors. Commands over a USB cable.</li>
      <li><strong>Stage 2 — you talk to it.</strong> Voice commands from the
        laptop, with a manual stop that always wins.</li>
      <li><strong>Stage 3 — it drives itself.</strong> The camera streams to a
        laptop, OpenCV finds the road, and the car follows it. Then the
        machine-learning step: record yourself driving and train a small
        network to copy you.</li>
    </ol>
  </section>
</article>"""


# --------------------------------------------------------------------------
def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "assets").mkdir(exist_ok=True)
    (OUT / "3d").mkdir(exist_ok=True)

    missing = [c["source"] for c in CHAPTERS if not c["source"].exists()]
    if missing:
        sys.exit("Missing source files: " + ", ".join(str(m) for m in missing))

    # Assets
    shutil.copy2(DOCS / "wiring-stage1.svg", OUT / "assets" / "wiring-stage1.svg")
    shutil.copy2(DOCS / "architecture.png", OUT / "assets" / "architecture.png")
    shutil.copy2(DOCS / "3d" / "electronics.html", OUT / "3d" / "electronics.html")

    # Concept figures, regenerated by docs/figures/make_figures.py
    figs_src, figs_dst = DOCS / "figures", OUT / "assets" / "figures"
    if figs_dst.exists():
        shutil.rmtree(figs_dst)          # drop figures deleted since last build
    figs_dst.mkdir(parents=True)
    for svg in sorted(figs_src.glob("*.svg")):
        shutil.copy2(svg, figs_dst / svg.name)

    # Render each chapter once to collect its headings, then write pages.
    rendered = []
    for ch in CHAPTERS:
        text = ch["source"].read_text(encoding="utf-8")
        text = rewrite_links(strip_site_only(text))
        # Drop the document's own H1; the page header already shows the title.
        text = re.sub(r"\A#\s+.*?\n", "", text, count=1)
        html, headings = render(text)
        ch["_headings"] = headings
        rendered.append(html)

    for i, (ch, html) in enumerate(zip(CHAPTERS, rendered)):
        body = chapter_body(ch, html, i)
        (OUT / f"{ch['slug']}.html").write_text(
            page(ch["title"], body, ch["slug"]), encoding="utf-8"
        )

    (OUT / "index.html").write_text(
        page("Home", home_body(), "", home=True), encoding="utf-8"
    )

    # Tell GitHub Pages to serve these files as-is rather than running Jekyll.
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Built {len(CHAPTERS) + 1} pages into {OUT}")
    for ch in CHAPTERS:
        print(f"  {ch['slug']}.html  ({len(ch['_headings'])} sections)")


if __name__ == "__main__":
    main()
