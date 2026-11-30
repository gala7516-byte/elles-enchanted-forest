#!/usr/bin/env python3
"""Builds the site: wraps each file in src/pages with the shared layout and
writes the result to docs/ (the folder that gets published).

    python3 build.py

No third-party packages. Edit the settings below, then rebuild.
"""
import html
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "src" / "pages"
OUT = ROOT / "docs"

# ---------------------------------------------------------------- settings ---
# Public address of the site, used for social sharing and the sitemap.
BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

# Set to False to hide dollar figures and show "Contact us" on every level.
SHOW_AMOUNTS = True

EMAIL = "ellesenchantedforest@gmail.com"
FOUNDATION_EMAIL = "RockyRiverPRF@gmail.com"
CWF_PHONE = "440-360-7370"
FACEBOOK = "https://www.facebook.com/PlaygroundForEveryone/"
# Community West Foundation giving page for the Rocky River Parks and
# Recreation Foundation, with "Elle's Enchanted Forest" preselected.
DONATE_URL = ("https://give.communitywestfoundation.org/give/790588/"
              "?designation=1901482#!/donation/checkout")
DONATE_FALLBACK = "https://give.communitywestfoundation.org/RRPRF"
MAP_URL = ("https://www.google.com/maps/search/?api=1&query="
           "21012+Hilliard+Blvd,+Rocky+River,+OH+44116")

NAV = [
    ("story", "story.html", "Our Story", ""),
    ("playground", "playground.html", "The Playground", ""),
    ("inclusive", "inclusive.html", "Adaptive & Inclusive", ""),
    ("milestones", "milestones.html", "Milestones", ""),
    ("events", "events.html", "Events", ""),
    ("partner", "partner.html", "Partner With Us", "nav-partner"),
    ("donate", "donate.html", "Donate", "nav-donate"),
]

# ------------------------------------------------------------------ images ---
# key: (file without extension, width, height, has small version, alt text)
CONCEPT = {
    "main-entrance": "Concept rendering of the main entrance: a green leaf-patterned canopy between two stone pillars, as an adult walks toward it beside a child using a wheelchair.",
    "main-entrance2": "Concept rendering under the entrance canopy: leaf-patterned steel held up by sculpted tree trunks over a wide paved path.",
    "birds-eye-1": "Concept rendering from above: looping paths around a gazebo, a canopy entrance walk, flower and butterfly shades, and play areas along the far edge.",
    "birds-eye-2": "Concept rendering from above: a connected wooden play village along a blue stream-patterned surface, mushroom play pieces and looping paths.",
    "treehouse": "Concept rendering of a two-level treehouse built into a sculpted trunk, with a pitched roof, ladder and slide.",
    "talking-tree": "Concept rendering of a tall tree sculpture with a gentle face, and a child kneeling beside its roots.",
    "swings": "Concept rendering of a long swing bay with several kinds of seats, including high-backed supportive seats.",
    "spinme-roundabout": "Concept rendering of a ground-level merry-go-round carrying a child in a wheelchair, with an adult standing alongside.",
    "multi-user-see-saw": "Concept rendering of children riding a green multi-seat spring see-saw with tall, enclosing seat backs.",
    "roller-table": "Concept rendering of a child lying on a roller table beneath overhead handholds, with an empty wheelchair parked beside it.",
    "avalanche-slide": "Concept rendering of a wide double slide built into a grassy hill, with a child using a wheelchair near the bottom.",
    "rock-n-ship": "Concept rendering of a boat-shaped glider reached by a level path, with an adult using a wheelchair arriving.",
    "theatre": "Concept rendering from above of an outdoor theater: log-shaped benches and picnic tables facing a white gazebo.",
    "storyland-cottage": "Concept rendering of a small stone play cottage with a thatched roof, and a child running past.",
    "hobbit-forest": "Concept rendering of a large connected play structure with tree canopies, elevated walkways and tube slides.",
    "treehouse-slides": "Concept rendering of two tree-topped towers with green slides, linked by sloped walkways with handrails and a ground-level play panel.",
    "hobbit-hill": "Concept rendering of a round wooden door and windows set into a grassy hill with slides, as a child knocks at the door.",
    "mushroom-patch": "Concept rendering of red-and-white hollow wobble spheres, mushroom stools and a climbing wall.",
    "butterfly": "Concept rendering of a butterfly-shaped see-saw in front of thatched towers joined by ramps.",
    "picnic-area": "Concept rendering of picnic tables under tall shades shaped like flowers and butterfly wings.",
    "daisy-chain-game": "Concept rendering of five flower-shaped buttons on curved posts, with a person playing the light and sound game.",
}
BUILT = {
    "merry-go-round": (480, 360, "The installed wheel-in merry-go-round, its deck set level with blue and green rubber surfacing."),
    "ship-ramp": (480, 360, "The installed boat-shaped glider with a long railed ramp leading to its deck, among autumn trees."),
    "ship": (480, 360, "The installed Rock 'n Ship glider: a cream-colored boat with blue anchors and round portholes."),
    "spinner": (480, 360, "Two red cage-style spinners installed on wood-chip surfacing, with an older play structure behind."),
    "surfacing": (800, 600, "The roller table, a low bed of rollers under overhead loops, on blue and green poured rubber surfacing beside the swing frames."),
    "swings": (800, 600, "New swing frames over blue and green poured rubber surfacing, photographed during installation before seats were hung."),
}


def figure(kind, name, caption="", eager=False):
    loading = "eager" if eager else "lazy"
    if kind == "concept":
        alt = CONCEPT[name]
        base = f"assets/img/concept/{name}"
        img = (f'<img src="{base}-700.jpg" srcset="{base}-700.jpg 700w, {base}.jpg 1400w" '
               f'sizes="(max-width: 640px) 92vw, 560px" width="700" height="544" '
               f'alt="{html.escape(alt)}" loading="{loading}">')
        badge = '<span class="badge badge-concept">Concept rendering</span> '
        full = f"{base}.jpg"
    else:
        w, h, alt = BUILT[name]
        full = f"assets/img/built/{name}.jpg"
        img = (f'<img src="{full}" width="{w}" height="{h}" alt="{html.escape(alt)}" '
               f'loading="{loading}">')
        badge = '<span class="badge badge-built">Built</span> '
    label = html.unescape(re.sub(r"<[^>]+>", "", caption)).split(".")[0].strip() or "image"
    return (f'<figure><a class="zoom" href="{full}" aria-label="Open larger image: {html.escape(label)}">{img}</a>'
            f'<figcaption>{badge}{caption}</figcaption></figure>')


# ------------------------------------------------------------------- press ---
PRESS = [
    dict(outlet="Northeast Ohio Parent", date="July 17, 2026",
         title="Limitless Play: Accessible Playgrounds",
         url="https://www.northeastohioparent.com/special-needs-3/limitless-play-accessible-playgrounds/",
         text="Features the playground among the region&rsquo;s accessible places to play, and notes a 2021 Cuyahoga County Board of Developmental Disabilities grant that added equipment and accessible pathways.",
         note=""),
    dict(outlet="Cleveland Magazine", date="May 28, 2024",
         title="Art Transforms Rocky River&rsquo;s Public Spaces",
         url="https://clevelandmagazine.com/articles/art-transforms-rocky-rivers-public-spaces",
         text="Points to the colorful tree of hands that honors donors to the inclusive playground.",
         note="Published as partnership content."),
    dict(outlet="Cleveland Magazine", date="January 5, 2023",
         title="Faces of River: Nicke Barille and Harlan Radford",
         url="https://clevelandmagazine.com/articles/faces-of-river-nicke-barille-and-harlan-radford",
         text="Reports that a community swim-a-thon had raised more than $60,000 for the playground, and calls it &ldquo;the only &lsquo;playground for everyone&rsquo; in the area.&rdquo;",
         note="Published as partnership content."),
    dict(outlet="Cleveland.com", date="May 2022",
         title="Major donor needed for Rocky River&rsquo;s Elle&rsquo;s Enchanted Forest inclusive playground",
         url="https://www.cleveland.com/community/2022/05/elles-enchanted-forest-developing-but-needs-a-major-donor.html",
         text="Reports the first phase complete, describes the treehouse-centered second phase, and says the project is looking for a major donor.",
         note="Subscription may be required."),
    dict(outlet="Cleveland.com", date="February 2015",
         title="Rocky River mom wants to build park for children with disabilities",
         url="https://www.cleveland.com/rocky-river/2015/02/rocky_river_mom_wants_to_build.html",
         text="Introduces founder Ann Butler&rsquo;s plan for a playground inspired by her daughter Elle.",
         note=""),
]


def press_cards():
    cards = []
    for p in PRESS:
        note = f'<p class="partner-note">{p["note"]}</p>' if p["note"] else ""
        cards.append(
            f'<article class="card press-card"><p class="outlet">{p["outlet"]}</p>'
            f'<p class="date">{p["date"]}</p><h3>{p["title"]}</h3><p>{p["text"]}</p>{note}'
            f'<a class="more" href="{p["url"]}" rel="noopener">Read at {p["outlet"]}'
            f'<span class="sr-only">: {p["title"]}</span> &rarr;</a></article>')
    return '<div class="grid g3">' + "".join(cards) + "</div>"


# ------------------------------------------------------------------- tiers ---
CORE = [
    "Logo and link on the campaign website",
    "Logo in the annual report, posters and brochure",
    "Named in the sponsor press release",
    "Logo on official T-shirts, event booklet and event banners",
    "Name on the donor plaque in the park",
]
# (id, name, amount, lead-in, benefits)
TIERS = [
    ("founding", "Enchanted Founding Partner", "$500,000",
     "Every Helping Hero benefit and main-stage recognition, plus:",
     ["A uniquely designed area of the park carrying your name and logo",
      "A life-size founding tree at the entrance, engraved with your name and logo",
      "A speaking opportunity at the campaign ceremony",
      "A dedicated press announcement"]),
    ("forever", "Forever After Partner", "$250,000",
     "Every Helping Hero benefit and main-stage recognition, plus:",
     ["A life-size founding tree at the entrance, engraved with your name and logo",
      "Three benches dedicated to your organization",
      "A dedicated press announcement"]),
    ("shooting", "Shooting Star Partner", "$100,000",
     "Every Helping Hero benefit and main-stage recognition, plus:",
     ["Two pieces of play equipment dedicated to your organization"]),
    ("blissful", "Blissful Believer Partner", "$75,000",
     "Every Helping Hero benefit, plus:",
     ["Main-stage recognition at campaign events",
      "One piece of play equipment dedicated to your organization"]),
    ("hero", "Helping Hero Partner", "$50,000",
     "Every Playful Pal benefit, plus:",
     ["Logo in digital ads, print ads and email",
      "Booth space at campaign events"]),
    ("pal", "Playful Pal Partner", "$10,000", "Includes:", CORE),
]


def mail(subject, body=""):
    from urllib.parse import quote
    url = f"mailto:{EMAIL}?subject={quote(subject)}"
    if body:
        url += f"&body={quote(body)}"
    return html.escape(url)


def tier_cards():
    out = []
    for tid, name, amount, lead, benefits in TIERS:
        shown = amount if SHOW_AMOUNTS else "Contact us"
        items = "".join(f"<li>{b}</li>" for b in benefits)
        link = mail(f"Partnership inquiry: {name}",
                    f"Hello,\n\nWe would like to talk about the {name} level.\n\n"
                    "Organization:\nName and title:\nBest time to reach us:\n")
        button = (f'<a class="btn {"btn-gold" if tid == "founding" else "btn-line"}" href="{link}">'
                  f'Contact us<span class="sr-only"> about the {name} level</span></a>')
        if tid == "founding":
            out.append(
                f'<article class="tier founding"><div><p class="eyebrow">Lead partnership</p><h3>{name}</h3>'
                f'<p class="amount">{shown}</p><p>For the organization that wants its name on the finished forest.</p>{button}</div>'
                f'<div><p class="plus">{lead}</p><ul>{items}</ul></div></article>')
        else:
            out.append(
                f'<article class="tier"><h3>{name}</h3><p class="amount">{shown}</p>'
                f'<p class="plus">{lead}</p><ul>{items}</ul>{button}</article>')
    return '<div class="tiers">' + "".join(out) + "</div>"


def compare_table():
    order = list(reversed(TIERS))  # smallest to largest, left to right
    head = "".join(
        f'<th scope="col">{t[1].replace(" Partner", "")}'
        + (f"<span>{t[2]}</span>" if SHOW_AMOUNTS else "") + "</th>" for t in order)
    yes = '<span class="yes" aria-hidden="true"></span><span class="sr-only">Included</span>'
    no = '<span class="no" aria-hidden="true">&ndash;</span><span class="sr-only">Not listed</span>'
    rows = [(label, [yes] * 6) for label in CORE]
    rows += [
        ("Logo in digital ads, print ads and email", [no] + [yes] * 5),
        ("Booth space at campaign events", [no] + [yes] * 5),
        ("Main-stage recognition", [no, no] + [yes] * 4),
        ("Dedicated recognition in the park", [no, no, "1 equipment piece", "2 equipment pieces", "Founding tree and 3 benches", "Founding tree and named area"]),
        ("Dedicated press announcement", [no] * 4 + [yes] * 2),
        ("Speaking opportunity at ceremony", [no] * 5 + [yes]),
    ]
    body = "".join(
        f'<tr><th scope="row">{label}</th>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
        for label, cells in rows)
    return ('<div class="table-scroll" role="region" aria-label="Partnership benefits compared" tabindex="0">'
            '<table class="compare"><caption class="sr-only">Benefits included at each partnership level</caption>'
            f'<thead><tr><th scope="col">Benefit</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def logo_wall():
    slots = [("xl", 1, "Enchanted Founding Partner", "Your logo here"),
             ("lg", 2, "Forever After Partner", "Your logo here"),
             ("md", 1, "Shooting Star Partner", "Your logo here"),
             ("md", 1, "Blissful Believer Partner", "Your logo here"),
             ("md", 1, "Helping Hero Partner", "Your logo here"),
             ("sm", 4, "Playful Pal Partner", "Your logo here")]
    items = []
    for size, count, level, text in slots:
        items += [f'<li class="slot {size}" style="margin:0"><b>{text}</b><span>{level}</span></li>'] * count
    return ('<ul class="logo-wall" style="list-style:none;padding:0" '
            'aria-label="Reserved logo positions for campaign partners">' + "".join(items) + "</ul>")


# ------------------------------------------------------------------ layout ---
def layout(meta, body):
    current = meta.get("nav", "")
    links = []
    for key, href, label, cls in NAV:
        attrs = f' class="{cls}"' if cls else ""
        if key == current:
            attrs += ' aria-current="page"'
        links.append(f'<li><a href="{href}"{attrs}>{html.escape(label)}</a></li>')
    slug = meta["slug"]
    title = meta["title"]
    desc = meta["description"]
    social = ""
    if BASE_URL:
        page_url = f"{BASE_URL}/" if slug == "index.html" else f"{BASE_URL}/{slug}"
        social = (f'<link rel="canonical" href="{page_url}">\n'
                  f'<meta property="og:url" content="{page_url}">\n'
                  f'<meta property="og:image" content="{BASE_URL}/assets/img/brand/share-card.png">\n'
                  '<meta name="twitter:card" content="summary_large_image">\n')
    # The 404 page can be served from any path, so it needs an absolute base.
    base = ""
    if slug == "404.html" and BASE_URL:
        base = f'<base href="{BASE_URL}/">\n'
    robots = '<meta name="robots" content="noindex">\n' if slug == "404.html" else ""
    nav_html = "".join(links)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Elle&#x27;s Enchanted Forest">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
{social}<meta name="theme-color" content="#0e2a1f">
<link rel="icon" type="image/png" href="assets/img/brand/favicon.png">
<link rel="apple-touch-icon" href="assets/img/brand/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap">
<link rel="stylesheet" href="assets/css/site.css">
<script>(function(c){{c.add('js');try{{if(localStorage.getItem('eef-large-text')==='1')c.add('large-text');if(localStorage.getItem('eef-calm')==='1')c.add('calm');}}catch(e){{}}}})(document.documentElement.classList);</script>
<script src="assets/js/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div class="utility"><div class="wrap">
<p>A playground for everyone &middot; Rocky River, Ohio</p>
<div class="display-tools" role="group" aria-label="Display options">
<button type="button" data-toggle="large-text" aria-pressed="false">Larger text</button>
<button type="button" data-toggle="calm" aria-pressed="false">Calm view</button>
</div></div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="index.html"><img class="keep" src="assets/img/brand/logo-wide-white.png" width="171" height="56" alt="Elle&#x27;s Enchanted Forest, playground for everyone. Home"></a>
<button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul>{nav_html}</ul></nav>
</div></header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer"><div class="wrap">
<div class="cols">
<div><a class="brand-foot" href="index.html"><img class="keep" src="assets/img/brand/logo-stacked-white.png" width="150" height="207" loading="lazy" alt="Elle&#x27;s Enchanted Forest logo: a spreading tree with a heart in its trunk. Home"></a></div>
<div><h2>Explore</h2><ul>
<li><a href="story.html">Our story</a></li><li><a href="playground.html">The playground</a></li>
<li><a href="inclusive.html">Adaptive &amp; inclusive design</a></li><li><a href="milestones.html">Milestones</a></li>
<li><a href="events.html">Events</a></li></ul></div>
<div><h2>Give</h2><ul>
<li><a href="donate.html">Donate</a></li><li><a href="partner.html">Partner with us</a></li>
<li><a href="partner.html#levels">Partnership levels</a></li><li><a href="accessibility.html">Website accessibility</a></li></ul></div>
<div><h2>Contact</h2><ul>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><a href="{FACEBOOK}" rel="noopener">Follow us on Facebook</a></li>
<li><a href="{MAP_URL}" rel="noopener">City Hall Park, 21012 Hilliard Blvd, Rocky River, OH 44116</a></li></ul></div>
</div>
<div class="fine">
<p>Led by the Elle&rsquo;s Enchanted Forest team. <strong>Fiscal structure:</strong> gifts are received by the Rocky River Parks and Recreation Foundation, a 501(c)(3) organization (EIN 34-1957339), with the Community West Foundation serving as its fiscal agent.</p>
<p>&copy; 2026 Elle&rsquo;s Enchanted Forest. Concept renderings: Little Tikes Commercial and ParkPlay Solutions; custom products are shown as conceptual.</p>
</div>
</div></footer>
</body>
</html>
"""


TOKENS = {
    "EMAIL": EMAIL,
    "FOUNDATION_EMAIL": FOUNDATION_EMAIL,
    "CWF_PHONE": CWF_PHONE,
    "FACEBOOK": FACEBOOK,
    "DONATE_URL": html.escape(DONATE_URL),
    "DONATE_FALLBACK": DONATE_FALLBACK,
    "MAP_URL": html.escape(MAP_URL),
}


def render(body):
    body = re.sub(r"\{\{(concept|built):([a-z0-9-]+)(\|(.*?))?\}\}",
                  lambda m: figure(m.group(1), m.group(2), m.group(4) or ""), body, flags=re.S)
    body = re.sub(r"\{\{mail:(.*?)(\|(.*?))?\}\}",
                  lambda m: mail(m.group(1), (m.group(3) or "").replace("\\n", "\n")), body)
    for name, fn in (("PRESS", press_cards), ("TIERS", tier_cards),
                     ("COMPARE", compare_table), ("LOGOWALL", logo_wall)):
        if "{{" + name + "}}" in body:
            body = body.replace("{{" + name + "}}", fn())
    for key, value in TOKENS.items():
        body = body.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{[^}]*\}\}", body)
    if leftover:
        raise SystemExit(f"Unknown placeholder(s): {leftover}")
    return body


def main():
    built = []
    for path in sorted(PAGES.glob("*.html")):
        source = path.read_text(encoding="utf-8")
        match = re.match(r"\s*<!--meta(.*?)-->", source, flags=re.S)
        if not match:
            raise SystemExit(f"{path.name} is missing its <!--meta ... --> header")
        meta = dict(re.findall(r'(\w+)="([^"]*)"', match.group(1)))
        meta["slug"] = path.name
        body = render(source[match.end():])
        (OUT / path.name).write_text(layout(meta, body), encoding="utf-8")
        built.append(path.name)
    (OUT / ".nojekyll").write_text("")
    if BASE_URL:
        urls = "".join(
            f"<url><loc>{BASE_URL}/{'' if n == 'index.html' else n}</loc></url>"
            for n in built if n != "404.html")
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
    print(f"Built {len(built)} pages into {OUT}: {', '.join(built)}")


if __name__ == "__main__":
    main()
