#!/usr/bin/env python3
"""Build the site: recipes/*.json -> docs/. Standard library only."""
import json
import re
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "recipes"
OUT = ROOT / "docs"
BASE_URL = "https://timconstantine.github.io/Recipes/"
REQUIRED = {"name", "ingredients", "steps"}
OPTIONAL = {"description", "source", "yield", "prepMinutes", "cookMinutes",
            "totalMinutes", "image", "notes"}


def load(path):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
        raise ValueError("file name must be lowercase words joined by hyphens")
    r = json.loads(path.read_text(encoding="utf-8"))
    if missing := REQUIRED - r.keys():
        raise ValueError(f"missing {sorted(missing)}")
    if unknown := r.keys() - REQUIRED - OPTIONAL:
        raise ValueError(f"unknown fields {sorted(unknown)}")
    if not isinstance(r["name"], str) or not r["name"].strip():
        raise ValueError("name is empty")
    for key in ("ingredients", "steps"):
        items = flat(r[key])
        if not items or not all(isinstance(i, str) and i.strip() for i in items):
            raise ValueError(f"{key} is empty or has a blank item")
    for key in ("prepMinutes", "cookMinutes", "totalMinutes"):
        value = r.get(key)
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError(f"{key} must be a positive whole number or null")
    if r.get("image") and not (SRC / "images" / r["image"]).is_file():
        raise ValueError(f"image not found: recipes/images/{r['image']}")
    r["slug"] = path.stem
    r["url"] = f"{BASE_URL}{path.stem}/"
    if not r.get("totalMinutes") and r.get("prepMinutes") and r.get("cookMinutes"):
        r["totalMinutes"] = r["prepMinutes"] + r["cookMinutes"]
    return r


def flat(groups):
    return [item for group in groups for item in group["items"]]


def json_ld(r):
    data = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": r["name"],
        "url": r["url"],
        "description": r.get("description"),
        "image": [f"{BASE_URL}images/{r['image']}"] if r.get("image") else None,
        "recipeYield": r.get("yield"),
        "recipeIngredient": flat(r["ingredients"]),
        "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in flat(r["steps"])],
    }
    for key, prop in (("prepMinutes", "prepTime"), ("cookMinutes", "cookTime"),
                      ("totalMinutes", "totalTime")):
        if r.get(key):
            data[prop] = f"PT{r[key]}M"
    data = {k: v for k, v in data.items() if v}
    # "<" is escaped so recipe text can never close the script element.
    return json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def minutes(n):
    h, m = divmod(n, 60)
    return " ".join(p for p in (f"{h} hr" if h else "", f"{m} min" if m else "") if p)


def groups_html(groups, tag):
    out = []
    for g in groups:
        if g.get("section"):
            out.append(f"<h3>{escape(g['section'])}</h3>")
        out.append(f"<{tag}>" + "".join(f"<li>{escape(i)}</li>" for i in g["items"]) + f"</{tag}>")
    return "\n".join(out)


def page(title, body, css, head=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{escape(title)}</title>
<link rel="stylesheet" href="{css}">
{head}</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def recipe_page(r):
    facts = [("Makes", r.get("yield"))] + [
        (label, minutes(r[key]) if r.get(key) else None)
        for label, key in (("Prep", "prepMinutes"), ("Cook", "cookMinutes"), ("Total", "totalMinutes"))]
    body = ['<p class="back"><a href="../">All recipes</a></p>', f"<h1>{escape(r['name'])}</h1>"]
    if r.get("description"):
        body.append(f"<p>{escape(r['description'])}</p>")
    if any(v for _, v in facts):
        body.append('<dl class="facts">' + "".join(
            f"<div><dt>{k}</dt><dd>{escape(v)}</dd></div>" for k, v in facts if v) + "</dl>")
    if r.get("image"):
        body.append(f'<img src="../images/{escape(r["image"])}" alt="{escape(r["name"])}">')
    body += ["<h2>Ingredients</h2>", groups_html(r["ingredients"], "ul"),
             "<h2>Steps</h2>", groups_html(r["steps"], "ol")]
    if r.get("notes"):
        body += ["<h2>Notes</h2>", *(f"<p>{escape(n)}</p>" for n in r["notes"])]
    if r.get("source"):
        body.append(f'<p class="source">Source: {escape(r["source"])}</p>')
    head = (f'<link rel="canonical" href="{r["url"]}">\n'
            f'<script type="application/ld+json">\n{json_ld(r)}\n</script>\n')
    return page(r["name"], "\n".join(body), "../style.css", head)


def main():
    recipes, errors = [], []
    for path in sorted(SRC.glob("*.json")):
        try:
            recipes.append(load(path))
        except (ValueError, KeyError, TypeError) as e:
            errors.append(f"{path.name}: {e}")
    if errors:
        sys.exit("\n".join(errors))  # leave the existing site untouched
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").touch()
    shutil.copy(ROOT / "style.css", OUT)
    if (SRC / "images").is_dir():
        shutil.copytree(SRC / "images", OUT / "images")
    for r in recipes:
        (OUT / r["slug"]).mkdir()
        (OUT / r["slug"] / "index.html").write_text(recipe_page(r), encoding="utf-8")
    links = "".join(f'<li><a href="{r["slug"]}/">{escape(r["name"])}</a></li>'
                    for r in sorted(recipes, key=lambda r: r["name"].lower()))
    (OUT / "index.html").write_text(
        page("Recipes", f'<h1>Recipes</h1>\n<ul class="index">{links}</ul>', "style.css"), encoding="utf-8")
    print(f"Built {len(recipes)} recipe(s)")


if __name__ == "__main__":
    main()
