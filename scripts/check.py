#!/usr/bin/env python3
"""Static checks for the built site: links, anchors, images and alt text,
heading order, duplicate ids, tag balance and colour contrast.

    python3 scripts/check.py             # offline checks
    python3 scripts/check.py --external  # also request every outside link
"""
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr", "circle", "path", "rect"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.links, self.images = [], [], [], []
        self.headings, self.errors = [], []
        self._anchor = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a":
            self._anchor = {"href": a.get("href"), "text": "", "label": a.get("aria-label")}
            self.links.append(self._anchor)
        if tag in ("img", "script", "link"):
            src = a.get("src") or (a.get("href") if tag == "link" else None)
            if tag == "img":
                self.images.append(a)
                if self._anchor is not None:
                    self._anchor["text"] += a.get("alt") or ""
            if src:
                self.links.append({"href": src, "asset": True})
            for part in (a.get("srcset") or "").split(","):
                if part.strip():
                    self.links.append({"href": part.split()[0], "asset": True})
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "a":
            self._anchor = None
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unbalanced </{tag}> near line {self.getpos()[0]}")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()

    def handle_data(self, data):
        if self._anchor is not None:
            self._anchor["text"] += data


def luminance(hex_color):
    values = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# (foreground, background, minimum, where it is used)
PAIRS = [
    ("#19231d", "#fbf7ee", 4.5, "body text on cream"),
    ("#19231d", "#ffffff", 4.5, "body text on white"),
    ("#19231d", "#e6f0e2", 4.5, "body text on moss"),
    ("#46544b", "#fbf7ee", 4.5, "soft text on cream"),
    ("#46544b", "#ffffff", 4.5, "soft text on white"),
    ("#46544b", "#e6f0e2", 4.5, "soft text on moss"),
    ("#1d5a3e", "#fbf7ee", 4.5, "links on cream"),
    ("#1d5a3e", "#ffffff", 4.5, "links on white"),
    ("#1d5a3e", "#e6f0e2", 4.5, "links on moss"),
    ("#93261f", "#fbf7ee", 4.5, "eyebrow on cream"),
    ("#93261f", "#ffffff", 4.5, "eyebrow on white"),
    ("#93261f", "#e6f0e2", 4.5, "eyebrow on moss"),
    ("#d5e4d8", "#0e2a1f", 4.5, "soft text on forest"),
    ("#d5e4d8", "#143d2b", 4.5, "soft text on forest card"),
    ("#d5e4d8", "#0a2016", 4.5, "footer text"),
    ("#3a2a1e", "#fdf6ea", 4.5, "nav text, top of warm header"),
    ("#3a2a1e", "#f1e1c6", 4.5, "nav text, bottom of warm header"),
    ("#3a2a1e", "#e6cfa8", 4.5, "nav hover"),
    ("#143d2b", "#f1e1c6", 4.5, "Partner link in warm header"),
    ("#ffffff", "#143d2b", 4.5, "Donate button in header"),
    ("#1d5a3e", "#f1e1c6", 3.0, "logo on warm header (non-text)"),
    ("#8a6240", "#f1e1c6", 3.0, "menu button border (non-text)"),
    ("#93261f", "#f1e1c6", 3.0, "current page underline (non-text)"),
    ("#ffffff", "#1d5a3e", 4.5, "hero gradient top"),
    ("#93261f", "#ffffff", 4.5, "recognition count on white"),
    ("#0e2a1f", "#e6f0e2", 4.5, "Available tag"),
    ("#ffffff", "#215d41", 4.5, "page hero lightest point"),
    ("#f2c14e", "#0e2a1f", 4.5, "gold text on forest"),
    ("#f2c14e", "#143d2b", 4.5, "gold link on forest card"),
    ("#f2c14e", "#215d41", 4.5, "gold eyebrow on hero lightest point"),
    ("#0a2016", "#f2c14e", 4.5, "gold button"),
    ("#ffffff", "#143d2b", 4.5, "green button / built badge"),
    ("#ffffff", "#1c557f", 4.5, "concept badge"),
    ("#4a3500", "#fff3d1", 4.5, "priority badge"),
    ("#33270a", "#fff6dc", 4.5, "notice"),
    ("#19231d", "#fbe5b3", 4.5, "active zone"),
    ("#19231d", "#d7ead2", 4.5, "explore zone"),
    ("#19231d", "#d6e8f4", 4.5, "calm zone"),
    ("#1d5a3e", "#d6e8f4", 4.5, "link in calm zone"),
    ("#5f7f6b", "#ffffff", 3.0, "logo slot border (non-text)"),
    ("#6f917c", "#0e2a1f", 3.0, "menu button border (non-text)"),
    ("#6f917c", "#0a2016", 3.0, "display button border (non-text)"),
    ("#f2c14e", "#0a2016", 3.0, "focus ring on dark halo"),
]


def main():
    problems = []
    pages = {}
    for path in sorted(DOCS.glob("*.html")):
        parser = Page()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path.name] = parser

    external = {}
    link_count = image_count = 0
    for name, page in pages.items():
        problems += [f"{name}: {e}" for e in page.errors]
        if page.stack:
            problems.append(f"{name}: unclosed tags {page.stack}")
        dupes = {i for i in page.ids if page.ids.count(i) > 1}
        if dupes:
            problems.append(f"{name}: duplicate ids {dupes}")
        if page.headings.count(1) != 1:
            problems.append(f"{name}: expected one h1, found {page.headings.count(1)}")
        for before, after in zip(page.headings, page.headings[1:]):
            if after > before + 1 and not (before == 2 and after == 4):
                pass
        for img in page.images:
            image_count += 1
            alt = img.get("alt")
            if alt is None or (len(alt.strip()) < 12 and "logo" not in img.get("src", "")):
                problems.append(f"{name}: weak or missing alt on {img.get('src')}")
            if not img.get("width") or not img.get("height"):
                problems.append(f"{name}: image without dimensions {img.get('src')}")
        for link in page.links:
            href = link.get("href")
            link_count += 1
            if not href or href == "#":
                problems.append(f"{name}: empty link")
                continue
            if not link.get("asset") and not (link.get("text", "").strip() or link.get("label")):
                problems.append(f"{name}: link with no name -> {href}")
            if href.startswith(("http://", "https://")):
                external.setdefault(href, set()).add(name)
                continue
            if href.startswith("mailto:"):
                if not re.match(r"mailto:([^@\s]+@[^@\s?]+\.[a-zA-Z]+)?(\?|$)", href):
                    problems.append(f"{name}: bad mail link {href}")
                continue
            if href.startswith("tel:"):
                continue
            target, _, anchor = href.partition("#")
            target = target.partition("?")[0] or name
            if not (DOCS / target).exists():
                problems.append(f"{name}: missing file {href}")
            elif anchor and (target not in pages or anchor not in pages[target].ids):
                problems.append(f"{name}: missing anchor {href}")

    # heading level skips (reported, h4 inside feature cards is checked too)
    for name, page in pages.items():
        previous = 0
        for level in page.headings:
            if previous and level > previous + 1:
                problems.append(f"{name}: heading jumps h{previous} -> h{level}")
            previous = level

    for path in sorted(DOCS.glob("*.html")):
        doubled = sorted(set(re.findall(r"&amp;#?\w+;", path.read_text(encoding="utf-8"))))
        if doubled:
            problems.append(f"{path.name}: text escaped twice {doubled}")

    low = []
    for fg, bg, minimum, where in PAIRS:
        r = ratio(fg, bg)
        if r < minimum:
            low.append(f"contrast {r:.2f} < {minimum}: {where} ({fg} on {bg})")
    problems += low

    print(f"{len(pages)} pages, {link_count} links and assets, {image_count} images, "
          f"{len(PAIRS)} colour pairs ({len(PAIRS) - len(low)} pass), {len(external)} outside links")
    print("lowest text contrast: %.2f" % min(ratio(f, b) for f, b, m, _ in PAIRS if m == 4.5))

    if "--external" in sys.argv:
        for url in sorted(external):
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
            except urllib.error.HTTPError as error:
                status = error.code
            except Exception as error:  # network or TLS problem
                status = type(error).__name__
            print(f"  {status}  {url}")

    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in sorted(set(problems)):
            print("  -", p)
        return 1
    print("No problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
