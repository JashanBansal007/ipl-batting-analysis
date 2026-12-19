"""Build the GitHub Pages site in docs/ from the figures and headline numbers."""
import pathlib
import shutil

DOCS = pathlib.Path("docs")
IMAGES = DOCS / "img"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #f7f6f3; color: #1c1c1c;
         font: 16px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  main {{ max-width: 860px; margin: 0 auto; padding: 48px 24px 72px; }}
  h1 {{ font-size: 32px; line-height: 1.2; margin: 0 0 8px; letter-spacing: -0.4px; }}
  .sub {{ color: #5c5c5c; margin: 0 0 32px; font-size: 17px; }}
  h2 {{ font-size: 20px; margin: 40px 0 12px; }}
  ul {{ padding-left: 20px; }}
  li {{ margin: 8px 0; }}
  figure {{ margin: 28px 0; background: #fff; border: 1px solid #e4e2dd; border-radius: 10px; padding: 12px; }}
  figure img {{ width: 100%; height: auto; display: block; }}
  figcaption {{ color: #5c5c5c; font-size: 14px; margin-top: 8px; }}
  .note {{ background: #fff; border-left: 3px solid #c8553d; padding: 12px 16px; margin: 24px 0; font-size: 15px; }}
  footer {{ margin-top: 48px; color: #6b6b6b; font-size: 14px; border-top: 1px solid #e4e2dd; padding-top: 16px; }}
  a {{ color: #1f4e79; }}
  code {{ background: #ecebe7; padding: 1px 5px; border-radius: 4px; font-size: 14px; }}
</style>
</head>
<body>
<main>
  <h1>{title}</h1>
  <p class="sub">{subtitle}</p>
  {body}
  <footer>
    {footer} The full analysis, the SQL and the method are in
    <a href="https://github.com/{repo}">the repository</a>.
  </footer>
</main>
</body>
</html>
"""


def build(title, subtitle, body_html, figures, repo, footer):
    """figures: list of (filename, caption). Copies them into docs/img and writes docs/index.html."""
    DOCS.mkdir(exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    blocks = []
    for filename, caption in figures:
        source = pathlib.Path("figures") / filename
        if source.exists():
            shutil.copy2(source, IMAGES / filename)
        blocks.append(
            f'<figure><img src="img/{filename}" alt="{caption}">'
            f"<figcaption>{caption}</figcaption></figure>"
        )
    body = body_html + "\n  ".join(blocks)
    html = TEMPLATE.format(title=title, subtitle=subtitle, body=body, repo=repo, footer=footer)
    (DOCS / "index.html").write_text(html)
    (DOCS / ".nojekyll").write_text("")
    print(f"wrote {DOCS/'index.html'} and {len(figures)} images")
