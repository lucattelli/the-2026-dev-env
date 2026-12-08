"""Shared code for the newsletter digest pre-run scripts of Hermes cron jobs.

Each newsletter has its own script (newsletter-<name>.py) and its own cron
job, so each one arrives as its own Telegram message. A script calls run():
it finds the newsletter's latest issue and, if it wasn't seen before, hands
its text to the agent as context. No LLM, no secrets. When there is nothing
new it tells Hermes not to wake the agent.

State: $HERMES_HOME/newsletters/<name>.json, the issue URLs already seen.
Delete it to get the latest issue again.
"""
import html.parser
import json
import os
import pathlib
import re
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) newsletter-digest"
MAX_CHARS = 20000  # issue text handed to the agent

home = pathlib.Path(os.environ.get("HERMES_HOME") or pathlib.Path.home() / ".hermes")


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


def run(name, kind, site):
    """Hand the latest issue of one newsletter to the agent, if it's new."""
    if kind != "beehiiv":
        raise SystemExit("unknown newsletter type %r for %s" % (kind, name))
    urls = beehiiv(site)
    if not urls:
        raise SystemExit("no issues found for %s at %s/archive" % (name, site))
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    state = home / "newsletters" / (slug + ".json")
    seen = json.loads(state.read_text()) if state.exists() else []
    latest = urls[0]
    if latest in seen:
        print(json.dumps({"wakeAgent": False}))
        return
    page = fetch(latest)
    body = Text()
    body.feed(page)
    issue = {
        "newsletter": name,
        "url": latest,
        "title": meta(page, "og:title"),
        "subtitle": meta(page, "og:description"),
        "published": meta(page, "article:published_time")[:10],
        "text": body.text()[:MAX_CHARS],
    }
    # Everything listed now counts as seen: only the latest issue is sent.
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(json.dumps((urls + [u for u in seen if u not in urls])[:500], indent=1))
    print("New issue of %s: %s" % (name, issue["title"]))
    print(json.dumps({"wakeAgent": True, "context": {"newsletter_issue": issue}}, ensure_ascii=False))


if __name__ == "__main__":
    raise SystemExit("run a newsletter-<name>.py script instead")
