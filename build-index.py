#!/usr/bin/env python3

import configparser
import html
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
GITMODULES = ROOT / ".gitmodules"
OUTPUT = ROOT / "index.html"

BOOKS = {
    "rmarkdown-book",
    "rmarkdown-cookbook",
    "bookdown",
    "blogdown",
}

def title_for(path: str) -> str:
    if path == "knitr-examples":
        return "knitr examples"
    return path


def description_for(path: str, category: str) -> str:
    index = ROOT / path / "index.html"
    if index.is_file():
        text = index.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"<title\b[^>]*>(.*?)</title\s*>", text, re.I | re.S)
        if match:
            title = html.unescape(re.sub(r"\s+", " ", match.group(1))).strip()
            if title:
                return title
    if path == "knitr-examples":
        return "Browse all existing knitr examples."
    if category == "Books":
        return "Read the book online."
    return "View package documentation."


def read_submodules() -> list[tuple[str, str]]:
    parser = configparser.ConfigParser(interpolation=None)
    with GITMODULES.open(encoding="utf-8") as source:
        parser.read_file(source)

    submodules = []
    for section in parser.sections():
        path = parser.get(section, "path")
        category = "Books" if path in BOOKS else "Packages"
        submodules.append((path, category))
    return submodules


def render_card(path: str, category: str) -> str:
    title = title_for(path)
    if path == "knitr-examples":
        badge = '<span class="badge accent">Playground</span>'
    elif category == "Books":
        badge = '<span class="badge">Book</span>'
    else:
        badge = '<span class="badge">Package</span>'
    description = description_for(path, category)

    return f"""        <a class="card" href="./{html.escape(path)}/">
          <div class="card-top">
            <h2>{html.escape(title)}</h2>
            {badge}
          </div>
          <p>{html.escape(description)}</p>
          <span class="arrow" aria-hidden="true">&rarr;</span>
        </a>"""


def main() -> None:
    submodules = read_submodules()
    submodules.sort(key=lambda item: (item[1] != "Packages", item[0]))
    cards = {
        category: "\n".join(
            render_card(path, card_category)
            for path, card_category in submodules
            if card_category == category
        )
        for category in ("Packages", "Books")
    }

    sections = []
    for category in ("Packages", "Books"):
        if cards[category]:
            sections.append(f"""      <section aria-labelledby="{category.lower()}">
        <h1 id="{category.lower()}">{category}</h1>
        <div class="grid">
{cards[category]}
        </div>
      </section>""")

    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Documentation sites for Yihui Xie's R packages and books.">
  <title>Yihui Xie - Package and book sites</title>
  <style>
    :root {{
      color-scheme: light dark;
      --background: #f7f8fa;
      --surface: #fff;
      --text: #172033;
      --muted: #687086;
      --border: #e4e7ec;
      --accent: #8a4fff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--background);
      color: var(--text);
      font: 16px/1.5 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    main {{
      width: min(1120px, calc(100% - 40px));
      margin: 0 auto;
      padding: 64px 0;
    }}
    header {{ margin-bottom: 48px; }}
    header h1 {{
      margin: 0 0 8px;
      font-size: clamp(2rem, 6vw, 3.5rem);
      line-height: 1.05;
      letter-spacing: -0.04em;
    }}
    header p {{ margin: 0; color: var(--muted); }}
    section + section {{ margin-top: 48px; }}
    section > h1 {{
      margin: 0 0 16px;
      font-size: 0.78rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 14px;
    }}
    .card {{
      position: relative;
      min-height: 148px;
      padding: 20px;
      border: 1px solid var(--border);
      border-radius: 14px;
      background: var(--surface);
      color: inherit;
      text-decoration: none;
      transition: transform 150ms ease, border-color 150ms ease, box-shadow 150ms ease;
    }}
    .card:hover {{
      transform: translateY(-2px);
      border-color: #cbcfd8;
      box-shadow: 0 10px 28px rgb(23 32 51 / 8%);
    }}
    .card:focus-visible {{
      outline: 3px solid rgb(138 79 255 / 25%);
      outline-offset: 3px;
    }}
    .card-top {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
    }}
    .card h2 {{
      margin: 0;
      font-size: 1.08rem;
      line-height: 1.25;
    }}
    .card p {{ margin: 10px 44px 0 0; color: var(--muted); font-size: 0.92rem; }}
    .badge {{
      flex: none;
      border-radius: 999px;
      background: #eef0f4;
      padding: 4px 8px;
      color: #596176;
      font-size: 0.72rem;
      font-weight: 700;
    }}
    .badge.accent {{ background: #eee7ff; color: #7040c9; }}
    .arrow {{
      position: absolute;
      right: 20px;
      bottom: 16px;
      color: var(--muted);
      font-size: 1.25rem;
      transition: transform 150ms ease;
    }}
    .card:hover .arrow {{ transform: translateX(3px); color: var(--accent); }}
    @media (prefers-reduced-motion: reduce) {{
      .card, .arrow {{ transition: none; }}
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --background: #11141b;
        --surface: #1a1e27;
        --text: #edf0f7;
        --muted: #adb5c7;
        --border: #303644;
        --accent: #b89cff;
      }}
      .card:hover {{ border-color: #4a5161; box-shadow: 0 10px 28px rgb(0 0 0 / 24%); }}
      .badge {{ background: #303644; color: #c7cede; }}
      .badge.accent {{ background: #392b55; color: #c9afff; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>Yihui Xie</h1>
      <p>Package documentation and books</p>
    </header>
{chr(10).join(sections)}
  </main>
</body>
</html>
"""
    OUTPUT.write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
