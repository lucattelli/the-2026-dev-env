#!/usr/bin/env python3
"""Pre-run script for the Hermes newsletter digest (a cron job).

Reads newsletters.conf next to this file, finds issues not seen before and
hands their text to the agent as context. No LLM, no secrets. When nothing
is new it tells Hermes not to wake the agent.

State: $HERMES_HOME/newsletters/seen.json. The first run for a newsletter
takes its FIRST_RUN latest issues and marks the rest as seen; delete the
file to start over.
"""
import html.parser
import json
import os
import pathlib
import re
import sys
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) newsletter-digest"
MAX_CHARS = 20000  # per issue
MAX_NEW = 5  # per newsletter per run
FIRST_RUN = 3  # issues taken the first time a newsletter is seen

here = pathlib.Path(__file__).resolve().parent
home = pathlib.Path(os.environ.get("HERMES_HOME") or pathlib.Path.home() / ".hermes")
state_file = home / "newsletters" / "seen.json"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


class Text(html.parser.HTMLParser):
    """Text inside the element with id="content-blocks" (Beehiiv post body)."""

    SKIP = {"script", "style", "svg", "noscript"}
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "br", "tr", "blockquote"}
    VOID = {"br", "img", "hr", "meta", "link", "input", "source", "wbr"}

    def __init__(self):
        super().__init__()
        self.depth = 0  # element depth inside content-blocks, 0 = outside
        self.skip = 0
        self.out = []

    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            if dict(attrs).get("id") == "content-blocks":
                self.depth = 1
            return
        if tag in self.VOID:
            if tag == "br":
                self.out.append("\n")
            return
        self.depth += 1
        if tag in self.SKIP:
            self.skip += 1
        if tag == "li":
            self.out.append("\n- ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if self.depth == 0 or tag in self.VOID:
            return
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.skip:
            self.out.append(data)

    def text(self):
        t = re.sub(r"[ \t\xa0]+", " ", "".join(self.out))
        t = re.sub(r"\s*\n\s*", "\n", t)
        return re.sub(r"\n- ?\n", "\n- ", t).strip()


def meta(page, prop):
    m = re.search(r'<meta property="%s" content="([^"]*)"' % re.escape(prop), page)
    return html.unescape(m.group(1)) if m else ""


def beehiiv(site):
    """Issue URLs on the first archive page, newest first."""
    page = fetch(site.rstrip("/") + "/archive?page=1")
    urls = []
    for path in re.findall(r'href="(/p/[^"?#]+)"', page):
        url = site.rstrip("/") + path
        if url not in urls:
            urls.append(url)
    return urls


def issue(url):
    page = fetch(url)
    p = Text()
    p.feed(page)
    return {
        "url": url,
        "title": meta(page, "og:title"),
        "subtitle": meta(page, "og:description"),
        "published": meta(page, "article:published_time")[:10],
        "text": p.text()[:MAX_CHARS],
    }


def main():
    seen = json.loads(state_file.read_text()) if state_file.exists() else {}
    new = []
    for line in (here / "newsletters.conf").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        name, kind, site = line.split()
        if kind != "beehiiv":
            sys.exit("unknown newsletter type %r for %s" % (kind, name))
        urls = beehiiv(site)
        if not urls:
            sys.exit("no issues found for %s at %s/archive" % (name, site))
        if name not in seen:  # first run: only the latest few issues
            seen[name] = urls[FIRST_RUN:]
        fresh = [u for u in urls if u not in seen[name]][:MAX_NEW]
        for url in reversed(fresh):  # oldest first
            new.append(dict(issue(url), newsletter=name))
        seen[name] = (fresh + seen[name])[:500]
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(seen, indent=1))
    if not new:
        print(json.dumps({"wakeAgent": False}))
        return
    print("New newsletter issues: %d" % len(new))
    print(json.dumps({"wakeAgent": True, "context": {"newsletter_issues": new}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
