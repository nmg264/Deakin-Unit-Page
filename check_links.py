import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

OFFICIAL_DOMAIN = "deakin.edu.au"
LINK_ATTRS = {"a": "href", "link": "href", "img": "src", "script": "src"}


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        name = LINK_ATTRS.get(tag)
        if name and attrs.get(name):
            self.links.append((tag, attrs[name].strip(), attrs, self.getpos()[0]))


def is_official(host):
    host = (host or "").lower()
    return host == OFFICIAL_DOMAIN or host.endswith("." + OFFICIAL_DOMAIN)


def check_link(tag, url, attrs):
    problems = []
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()

    if scheme in ("javascript", "data", "vbscript", "file"):
        problems.append(f"'{scheme}:' links are not allowed")
    elif scheme or url.startswith("//"):
        if scheme != "mailto":
            if scheme != "https":
                problems.append("does not use HTTPS")
            if not is_official(parsed.hostname):
                problems.append(f"is not on the official {OFFICIAL_DOMAIN} domain")

    if tag == "a" and attrs.get("target", "").lower() == "_blank":
        rel = (attrs.get("rel") or "").lower().split()
        if "noopener" not in rel or "noreferrer" not in rel:
            problems.append('opens a new tab without rel="noopener noreferrer"')
    return problems


def main(path):
    with open(path, encoding="utf-8") as f:
        collector = LinkCollector()
        collector.feed(f.read())

    unsafe = 0
    for tag, url, attrs, line in collector.links:
        problems = check_link(tag, url, attrs)
        if problems:
            unsafe += 1
            print(f"UNSAFE  line {line}: <{tag}> {url} - {'; '.join(problems)}")
        else:
            print(f"OK      line {line}: <{tag}> {url}")

    print(f"\n{len(collector.links)} link(s) checked, {unsafe} unsafe.")
    return 1 if unsafe else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "index.html"))
