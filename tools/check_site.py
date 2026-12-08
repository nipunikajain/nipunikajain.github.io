#!/usr/bin/env python3
"""Checks a built copy of the site. Usage: python3 tools/check_site.py _site

Fails (exit 1) when:
  * an internal link, image, script or stylesheet points at a file that is not there
  * an in-page #anchor link has no matching id on the target page
  * a page is missing a title, description, canonical URL or social image
  * an article is missing required front matter or uses an unknown kind or track
Standard library only.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

SITE = "https://nipunikajain.github.io"
REQUIRED_POST_FIELDS = ["title", "description", "date", "kind"]
KINDS = {"reproduction", "experiment", "review", "explainer"}
TRACKS = {"architecture", "training", "inference", "agents", "evaluation"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.meta = [], set(), {}
        self.title, self._in_title, self.canonical = "", False, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag in ("img", "script") and a.get("src"):
            self.links.append(a["src"])
        if tag == "link" and a.get("href"):
            if a.get("rel") == "canonical":
                self.canonical = a["href"]
            if a.get("rel") in ("stylesheet", "icon"):
                self.links.append(a["href"])
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta[key] = a.get("content", "")
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def resolve(root, page_path, href):
    """Map an internal href to a file on disk, or None if it is external."""
    u = urlparse(href)
    if u.scheme in ("mailto", "tel", "javascript", "data"):
        return None, None
    if u.scheme in ("http", "https"):
        if not href.startswith(SITE + "/") or href.startswith(SITE + "/agent-harness-experiments"):
            return None, None
    path = unquote(u.path)
    if u.scheme or path.startswith("/"):
        target = os.path.join(root, path.lstrip("/"))
    elif path == "":
        target = page_path
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(page_path), path))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target, u.fragment


def front_matter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = {}
    if m:
        for line in m.group(1).splitlines():
            k = re.match(r"([a-z_]+):\s*(.*)", line)
            if k:
                fields[k.group(1)] = k.group(2).split("#")[0].strip().strip('"')
    return fields


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "_site")
    errors, pages = [], {}
    for d, _, files in os.walk(root):
        for f in files:
            if f.endswith(".html"):
                p = os.path.join(d, f)
                parser = Page()
                parser.feed(open(p, encoding="utf-8").read())
                pages[p] = parser

    for p, page in pages.items():
        rel = os.path.relpath(p, root)
        if not page.title.strip():
            errors.append(f"{rel}: missing <title>")
        if rel != "404.html":
            if not page.meta.get("description"):
                errors.append(f"{rel}: missing meta description")
            if not page.canonical:
                errors.append(f"{rel}: missing canonical URL")
            img = page.meta.get("og:image", "")
            if not img:
                errors.append(f"{rel}: missing og:image")
            elif img.startswith(SITE) and not os.path.exists(os.path.join(root, img[len(SITE):].lstrip("/"))):
                errors.append(f"{rel}: og:image file not found: {img}")
        for href in page.links:
            target, frag = resolve(root, p, href)
            if target is None:
                continue
            if not os.path.exists(target):
                errors.append(f"{rel}: broken link {href}")
            elif frag and target in pages and frag not in pages[target].ids:
                errors.append(f"{rel}: anchor not found {href}")

    posts = os.path.join(os.path.dirname(root), "_posts")
    n_posts = 0
    if os.path.isdir(posts):
        for f in sorted(os.listdir(posts)):
            if not f.endswith(".md"):
                continue
            n_posts += 1
            fm = front_matter(os.path.join(posts, f))
            for k in REQUIRED_POST_FIELDS:
                if not fm.get(k):
                    errors.append(f"_posts/{f}: missing front matter '{k}'")
            if fm.get("kind") and fm["kind"] not in KINDS:
                errors.append(f"_posts/{f}: unknown kind '{fm['kind']}'")
            if fm.get("track") and fm["track"] not in TRACKS:
                errors.append(f"_posts/{f}: unknown track '{fm['track']}'")
            if not re.match(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$", f):
                errors.append(f"_posts/{f}: file name must be YYYY-MM-DD-slug.md")

    print(f"checked {len(pages)} pages, {n_posts} articles")
    for e in errors:
        print("FAIL", e)
    if errors:
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()
