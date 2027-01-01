# -*- coding: utf-8 -*-
"""
Static site builder for fanslee.com — a backpacker's travel guide site.

Run:  python tools/build.py
Root pages (home, about, contact, legal) sit at the repo root; the China zone
lives in /china/ with relative links one level up. GitHub Pages serves the repo
root, so no build step is needed on the server.

All monetisation is compliant by design:
  * AdSense display units reuse the publisher's existing slots.
  * Affiliate links are hand-assembled long URLs (no short links, no third-party
    link-rewriting scripts).
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent.parent

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
SITE = {
    "name": "fanslee",
    "brand_html": "FANSLEE",
    "brand_sub": "backpacker field notes",
    "tagline": "Backpacker field notes: slow, cheap travel guides with dates on them",
    "base": "https://fanslee.com",
    "email": "hello@fanslee.com",
    "updated": "January 2027",
    # Channel URL used by every "watch" button. Replace with the real channel.
    "youtube": "https://www.youtube.com/@fanslee",
}

# ----------------------------------------------------------------------------
# Videos
# Drop a YouTube video ID (the part after "v=" in the watch URL) into the list
# for a page and the block appears there automatically. Leave the list empty and
# nothing is rendered. Thumbnails come from i.ytimg.com; the player only loads
# after a click, via youtube-nocookie.com.
#   {"id": "dQw4w9WgXcQ", "title": "Crossing Beijing by metro", "note": "4 min"}
# ----------------------------------------------------------------------------
VIDEOS = {
    "index.html": [],
    "china/index.html": [],
    "china/itineraries.html": [],
    "china/transport.html": [],
    "china/destinations.html": [],
}

ADS = {
    "client": "ca-pub-6287873141294419",
    "banner": "1338418855",    # horizontal / auto
    "rect": "6825683285",      # rectangle / auto
}

AFF = {
    # Replace the tracking placeholders with your own affiliate IDs.
    "airalo": "https://www.airalo.com/china-esim?ref=YOUR_AIRALO_REF",
    "nomad": "https://www.nomadesim.com/china?ref=YOUR_NOMAD_REF",
    "trip": "https://www.trip.com/trains/china/?Allianceid=YOUR_ALLIANCE_ID&SID=YOUR_SID",
    "trip_hotel": "https://www.trip.com/hotels/list?city=1&Allianceid=YOUR_ALLIANCE_ID&SID=YOUR_SID",
    "booking": "https://www.booking.com/searchresults.html?ss=China&aid=YOUR_BOOKING_AID",
    "agoda": "https://www.agoda.com/city/beijing-cn.html?cid=YOUR_AGODA_CID",
    "klook": "https://www.klook.com/en-US/city/40-beijing-things-to-do/?aid=YOUR_KLOOK_AID",
    "insurance": "https://www.visitorscoverage.com/?aff=YOUR_INSURANCE_AFF",
}

CHINA_NAV = [
    ("index.html", "China home"),
    ("visa.html", "Visa"),
    ("booking.html", "Flights & hotels"),
    ("money.html", "Money"),
    ("data.html", "Data & apps"),
    ("transport.html", "Getting around"),
    ("itineraries.html", "Routes"),
    ("destinations.html", "Places"),
    ("safety.html", "Safety"),
]

ROOT_NAV = [
    ("index.html", "Home"),
    ("china/index.html", "China"),
    ("china/itineraries.html", "Routes"),
    ("china/destinations.html", "Places"),
    ("links.html", "Links"),
    ("about.html", "About"),
]

IMG = "assets/images/"

# ----------------------------------------------------------------------------
# Small components
# ----------------------------------------------------------------------------
def ad(slot_key="rect"):
    slot = ADS[slot_key]
    return f"""<div class="ad-slot"><span class="ad-label">Advertisement</span>
<ins class="adsbygoogle" style="display:block" data-ad-client="{ADS['client']}"
 data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins>
<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script></div>"""


def cta(title, text, href, label="Check prices", note="", rel="sponsored nofollow noopener"):
    return f"""<div class="cta-band"><div class="wrap"><div>
<h3>{title}</h3><p>{text}</p>{note}</div>
<a class="btn btn-primary" href="{href}" target="_blank" rel="{rel}">{label} &rarr;</a>
</div></div>"""


def next_cards(items):
    """items: [(href, kicker, title), ...] max 2"""
    cells = "".join(
        f'<a class="next-card" href="{h}"><span>{k}</span><h4>{t}</h4></a>' for h, k, t in items
    )
    return f'<div class="next-grid">{cells}</div>'


def video_section(slug, eyebrow="Watch", title="From the camera roll", sub=""):
    """Lite YouTube embeds: thumbnail first, iframe only after a click.
    Renders nothing when no video id is configured for the page."""
    items = [v for v in VIDEOS.get(slug, []) if v.get("id")]
    if not items:
        return ""
    cards = ""
    for v in items:
        note = f'<span class="video-note">{v.get("note", "")}</span>' if v.get("note") else ""
        cards += f"""<figure class="video-item">
<button class="video-frame" data-yt="{v['id']}" aria-label="Play video: {v['title']}">
<img src="https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg" alt="" loading="lazy">
<span class="video-play"></span></button>
<figcaption><b>{v['title']}</b>{note}</figcaption></figure>"""
    lede = f"<p>{sub}</p>" if sub else ""
    return f"""<section class="video-sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">{eyebrow}</div><h2>{title}</h2>{lede}</div></div>
<div class="video-grid">{cards}</div>
</div></section>
<script>
document.querySelectorAll('.video-frame').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var id = b.getAttribute('data-yt');
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&modestbranding=1';
    f.title = b.getAttribute('aria-label');
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    f.allowFullscreen = true;
    b.replaceWith(f);
  }});
}});
</script>"""


HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}/{slug}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}/{slug}">
<meta property="og:site_name" content="{site_name}">
{og_image}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{icon}" type="image/svg+xml">
<link rel="preconnect" href="https://miaoda.feishu.cn">
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{css}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}" crossorigin="anonymous"></script>
{jsonld}
</head>
<body>
<a class="sr" href="#main">Skip to content</a>
<header class="site-head"><div class="head-in">
<a class="brand" href="{home}"><span class="brand-mark">{brand}</span><span class="brand-sub">{brand_sub}</span></a>
<nav class="nav" aria-label="Sections">{nav}</nav>
<a class="head-yt" href="{youtube}" target="_blank" rel="noopener"><span class="dot-yt"></span>YouTube</a>
<a class="head-cta" href="{prep}">Prep checklist</a>
</div></header>
<main id="main">
"""

def footer(p, z):
    """p: prefix to assets and root pages ('../' inside the china zone).
    z: prefix to the china zone from here ('china/' at the root, '' inside it)."""
    return f"""</main>
<footer class="site-foot"><div class="wrap">
<div class="foot-grid">
<div class="foot-brand">
<a class="brand" href="{p}index.html"><span class="brand-mark">{SITE['brand_html']}</span></a>
<p>Backpacker field notes by fanslee: honest, dated guides to travelling cheap and slow, written from the notebook rather than the brochure. China is the first zone; more are being written.</p>
</div>
<div class="foot-col"><h5>China zone</h5><ul>
<li><a href="{z}visa.html">Visa &amp; entry</a></li>
<li><a href="{z}booking.html">Flights &amp; hotels</a></li>
<li><a href="{z}money.html">Payments</a></li>
<li><a href="{z}data.html">eSIM &amp; apps</a></li>
<li><a href="{z}transport.html">Getting around</a></li>
</ul></div>
<div class="foot-col"><h5>Planning</h5><ul>
<li><a href="{z}itineraries.html">7 / 10 / 14-day routes</a></li>
<li><a href="{z}destinations.html">Where to go</a></li>
<li><a href="{z}safety.html">Safety &amp; etiquette</a></li>
<li><a href="{z}index.html#checklist">Prep checklist</a></li>
</ul></div>
<div class="foot-col"><h5>Site</h5><ul>
<li><a href="{p}links.html">All links</a></li>
<li><a href="{SITE['youtube']}" target="_blank" rel="noopener">YouTube channel</a></li>
<li><a href="{p}about.html">About &amp; how this earns</a></li>
<li><a href="{p}contact.html">Contact</a></li>
<li><a href="{p}privacy.html">Privacy policy</a></li>
<li><a href="{p}terms.html">Terms</a></li>
</ul></div>
</div>
<div class="foot-legal">
<p>As an affiliate we may earn a commission when you book through links on this site, at no extra cost to you. Ads are served by Google AdSense. This is a personal travel blog, not a visa agency &mdash; always confirm rules with the official source linked on each page.</p>
<p>&copy; 2027 {SITE['name']} &middot; Updated {SITE['updated']}</p>
</div>
</div></footer>
</body></html>
"""


def build_page(slug, title, desc, body, hero=None, jsonld=None):
    p = "../" if slug.startswith("china/") else ""
    z = "" if p else "china/"
    here = slug.split("/")[-1]
    parts = []
    for h, t in (CHINA_NAV if p else ROOT_NAV):
        cur = ' aria-current="page"' if h == here else ""
        parts.append(f'<a href="{h}"{cur}>{t}</a>')
    nav = "".join(parts)
    og_image = f'<meta property="og:image" content="{SITE["base"]}/{IMG}{hero}">\n' if hero else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    head = HEAD.format(
        title=title, desc=desc, base=SITE["base"], slug=slug, og_image=og_image,
        client=ADS["client"], jsonld=ld, brand=SITE["brand_html"], nav=nav,
        site_name=SITE["name"], css=p + "assets/css/site.css",
        icon=p + "assets/favicon.svg", home=p + "index.html",
        brand_sub=SITE["brand_sub"] if not p else "China zone",
        prep=(p + "index.html#checklist") if p else "china/index.html#checklist",
        youtube=SITE["youtube"],
    )
    if p:
        body = body.replace('src="assets/', 'src="../assets/').replace('href="assets/', 'href="../assets/')
        body = re.sub(r'href="(about|contact|privacy|terms)\.html"', r'href="../\1.html', body)
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    if slug != "index.html":
        body += video_section(slug, "Watch", "From the same trip",
                              "Short clips from this part of the route, filmed on the same days as the guide.")
    return head + body + footer(p, z)


def page_head_html(crumbs, h1, lede, read_time, sources=None, img=None):
    crumb = ' &rsaquo; '.join(f'<a href="{h}">{t}</a>' if h else t for t, h in crumbs)
    src = f'<span>Sources: {sources}</span>' if sources else ""
    hero_img = ""
    if img:
        hero_img = f'<img src="{IMG}{img}" alt="" style="width:100%;aspect-ratio:21/9;object-fit:cover;margin-top:26px;border-radius:3px">'
    return f"""<div class="page-head"><div class="wrap">
<div class="crumbs">{crumb}</div>
<h1>{h1}</h1>
<p class="page-lede">{lede}</p>
<div class="meta-line"><span>Updated {SITE['updated']}</span><span>{read_time} read</span>{src}</div>
{hero_img}
</div></div>"""


def aside_toc(items, extra_heading="Before you go", extra_items=None):
    toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items)
    extra = ""
    if extra_items:
        lis = "".join(f"<li>{t}</li>" for t in extra_items)
        extra = f'<div class="aside-box"><h5>{extra_heading}</h5><ul>{lis}</ul></div>'
    aff = f"""<div class="aside-box aside-cta"><h5>Data before you land</h5>
<p>A travel eSIM that runs on a foreign network keeps your usual apps working on mobile data. Install it before you fly.</p>
<a class="btn btn-primary" href="{AFF['airalo']}" target="_blank" rel="sponsored nofollow noopener">Compare eSIM plans</a></div>"""
    return f'<aside class="aside"><div class="aside-box"><h5>On this page</h5><ol>{toc}</ol></div>{extra}{aff}</aside>'


def article(body, aside):
    return f'<div class="wrap"><div class="article"><div class="article-body">{body}</div>{aside}</div></div>'


# ----------------------------------------------------------------------------
# ROOT HOME (personal homepage)
# ----------------------------------------------------------------------------
def home_body():
    def card(title, href, img, blurb, kicker):
        return f"""<article class="prep">
<div class="prep-media"><img src="{IMG}{img}" alt="" loading="lazy"><span class="prep-num">{kicker}</span></div>
<div class="prep-body"><h3>{title}</h3><p>{blurb}</p>
<a class="prep-link" href="{href}">Read the guide <span>&rarr;</span></a></div></article>"""

    cards = "".join([
        card("Paperwork first", "china/visa.html", "prep-desk.jpg",
             "Who gets in without a visa, what the 240-hour transit rule covers, and what to carry at the border.", "China &middot; Visa"),
        card("Make your card work", "china/money.html", "pay-qr.jpg",
             "Link a foreign card to Alipay or WeChat Pay, and learn the 200-yuan line where the 3% fee starts.", "China &middot; Money"),
        card("Get online before you land", "china/data.html", "phone-setup.jpg",
             "Google, WhatsApp and Instagram do not load on local networks. Install a travel eSIM at home.", "China &middot; Data"),
        card("Trains, not flights", "china/transport.html", "train.jpg",
             "High-speed rail beats short-haul flights. Your passport is the ticket, stations work like airports.", "China &middot; Rail"),
    ])

    zones = [
        ("01", "China", "9 guides", "Entry rules, booking, payments, eSIM, rail, routes, places and etiquette &mdash; the zone that is finished and checked.", True),
        ("02", "Japan", "soon", "Two months of notes on the Nakasendo, Kyushu buses and the cheapest way to see Kyoto in autumn.", False),
        ("03", "Southeast Asia", "soon", "Overland routes from Chiang Mai to Luang Prabang, visa-on-arrival costs, night buses worth taking.", False),
        ("04", "The Balkans", "soon", "Summer ferries, Bosnia by bus, and where the €30 room actually exists.", False),
    ]
    zone_html = ""
    for idx, name, meta, note, live in zones:
        if live:
            zone_html += (f'<a class="place-row" href="china/index.html"><span class="place-idx">{idx}</span>'
                          f'<span class="place-name">{name}</span><span class="place-days">{meta}</span>'
                          f'<span class="place-note">{note}</span></a>')
        else:
            zone_html += (f'<div class="place-row soon"><span class="place-idx">{idx}</span>'
                          f'<span class="place-name">{name}</span><span class="place-days">{meta}</span>'
                          f'<span class="place-note">{note}</span></div>')

    hero = f"""<section class="hero">
<div class="hero-media"><img src="{IMG}guilin.jpg" alt="Karst peaks along the Li River in Guangxi, southern China"></div>
<div class="hero-in">
<div class="kicker">Backpacker field notes &middot; updated {SITE['updated']}</div>
<h1>One bag, cheap trains, and <em>notes I actually keep</em></h1>
<p class="hero-lede">I'm fanslee. I travel slowly and write down the useful parts: what a rule really says, what a bed really costs, and which app works the moment you land.</p>
<div class="hero-actions">
<a class="btn btn-primary" href="china/index.html">Open the China zone &rarr;</a>
<a class="btn btn-ghost" href="china/visa.html">Start with the paperwork</a>
</div>
<div class="hero-facts">
<div><b>09</b><span>guides in the China zone</span></div>
<div><b>01</b><span>zone finished</span></div>
<div><b>00</b><span>sponsored posts</span></div>
<div><b>2027</b><span>last checked</span></div>
</div>
</div></section>"""

    return hero + f"""
<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Start here</div>
<h2>The four things that go wrong on a first trip</h2>
<p>Not the sights &mdash; the setup. These four guides cover most of the panic I get asked about.</p></div>
<a class="more" href="china/index.html">China zone &rarr;</a></div>
<div class="prep-grid two">{cards}</div>
</div></section>

{video_section("index.html", "Watch", "New on the channel", "Trip footage from the same places these guides cover &mdash; stations, rooms and prices on camera.")}

{cta("Prefer video? Start there.", "The channel carries the same trips in motion: what a 200-yuan room looks like, how the metro gates work, where the queue actually starts. Every description links back to the matching guide.", SITE["youtube"], "Open the channel", rel="noopener")}

<div class="wrap">{ad('banner')}</div>

<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">How these guides are written</div>
<h2>Field notes, with the edges left on</h2></div></div>
<div class="tri">
<div><h4>Every price has a date</h4><p>Fares, fees and ticket prices change. Each page says when it was last checked, and links the operator's own page so you can see the current number.</p></div>
<div><h4>I only recommend what I'd rebook</h4><p>Affiliate links are marked and disclosed. If a service is a waste of money, it does not get a link &mdash; paid or not.</p></div>
<div><h4>Boring details first</h4><p>Visas, SIM cards, ticket machines and toilet paper cause more bad days than any missed viewpoint. Those get the space.</p></div>
</div>
</div></section>

<section class="sec" id="zones"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Zones</div>
<h2>One country at a time, finished before the next</h2>
<p>China is complete. The rest are in the notebook &mdash; published only when they are actually useful.</p></div></div>
<div class="place-list">{zone_html}</div>
</div></section>

{cta("Connectivity is the first thing to sort", "A travel eSIM bought at home keeps maps, messaging and translation working the minute you land. It is the single most useful purchase before a trip.", AFF['airalo'])}

<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">About</div><h2>Who is writing this</h2>
<p>A backpacker who reads primary sources, keeps receipts, and updates pages when the rules move.</p></div></div>
{next_cards([("about.html", "About", "How fanslee travels, and how the site earns"),
             ("contact.html", "Contact", "Corrections, dead links and questions")])}
</div></section>
"""


# ----------------------------------------------------------------------------
# CHINA ZONE HOME
# ----------------------------------------------------------------------------
def index_body():
    prep_cards = [
        ("01", "Documents &amp; entry", "visa.html", "prep-desk.jpg",
         "Who can enter visa-free, what the 240-hour transit rule really covers, and what to carry at the border.",
         ["30-day visa-free for 50 nationalities", "240-hour transit: 57 countries, 65 ports", "Tourist visa: what to prepare"]),
        ("02", "Flights &amp; hotels", "booking.html", "shanghai.jpg",
         "Which airport, when to book, and the hotel detail most first-timers miss: not every hotel can register a foreign guest.",
         ["Best months and booking window", "Hotels that accept foreign passports", "Neighbourhoods that save you hours"]),
        ("03", "Money &amp; payments", "money.html", "pay-qr.jpg",
         "China is close to cashless. Link a foreign card to Alipay or WeChat Pay before you fly and you will rarely need cash.",
         ["Set up Alipay in 6 steps", "The 200-yuan fee line", "Where cash still wins"]),
        ("04", "Mobile data &amp; apps", "data.html", "phone-setup.jpg",
         "Local networks filter Google, WhatsApp and Instagram. A roaming travel eSIM is the simplest way around it.",
         ["Travel eSIM vs local SIM", "Install before departure", "The 10 apps that replace the rest"]),
        ("05", "Getting around", "transport.html", "train.jpg",
         "High-speed rail replaces short-haul flights. Your passport is your ticket, and stations work like airports.",
         ["Booking on 12306 in English", "Metro, taxi and DiDi", "Airport transfers that are worth it"]),
        ("06", "Safety &amp; etiquette", "safety.html", "temple.jpg",
         "Violent crime is rare; the friction is small stuff: scams, queues, toilets, tipping and photography.",
         ["Six scams and how they start", "Emergency numbers", "Table manners that matter"]),
    ]

    def card(num, title, href, img, blurb, bullets):
        media = (
            f'<div class="prep-media"><img src="{IMG}{img}" alt="" loading="lazy">'
            f'<span class="prep-num">Step {num}</span></div>'
            if img else
            f'<div class="prep-media" style="display:grid;place-items:center;background:linear-gradient(150deg,#f2e9db,#e9dcc7)">'
            f'<span style="font-family:var(--serif);font-size:38px;color:#bf3f28">{num}</span></div>'
        )
        lis = "".join(f"<li>{b}</li>" for b in bullets)
        return f"""<article class="prep">{media}<div class="prep-body">
<h3>{title}</h3><p>{blurb}</p><ul class="prep-list">{lis}</ul>
<a class="prep-link" href="{href}">Full guide <span>&rarr;</span></a></div></article>"""

    cards = "".join(card(*c) for c in prep_cards)

    timeline = [
        ("6&ndash;8 weeks out", "Passport &amp; visa", "Check passport validity (6 months), then confirm whether you qualify for visa-free entry or need a tourist visa."),
        ("4&ndash;6 weeks out", "Flights &amp; beds", "Book long-haul flights, then hotels that can register foreign guests. Rail tickets open about two weeks before travel."),
        ("2 weeks out", "Money &amp; data", "Link a card to Alipay or WeChat Pay, install your eSIM, and download the map and translation apps."),
        ("3 days out", "Tickets &amp; copies", "Book timed entries (Forbidden City, museums), save offline copies of bookings and passport scans."),
        ("Day one", "Land and connect", "Clear immigration with the arrival card, switch on your eSIM, then take the metro or an official taxi queue."),
    ]
    tl = "".join(
        f'<div class="tl-item"><span class="dot"></span><div class="tl-when">{w}</div><h4>{t}</h4><p>{d}</p></div>'
        for w, t, d in timeline
    )

    qa = [
        ("Do I need a visa?", "Most visitors from Europe, Australia, Canada, Japan, Korea and much of South America can stay 30 days visa-free. Everyone else needs a tourist visa, or can use the 240-hour transit rule if they fly on to a third country.", "visa.html"),
        ("Can I use my credit card?", "At hotels and malls, usually yes. At noodle shops and temples, no. Link your card to Alipay or WeChat Pay and almost every QR code works.", "money.html"),
        ("Is Google blocked?", "Yes, on local networks and hotel Wi-Fi. A travel eSIM that routes data through a foreign carrier keeps Google, WhatsApp and Instagram working on mobile data.", "data.html"),
        ("How do I book trains?", "Use the official 12306 site or app in English, or Trip.com. Your passport is your ticket; arrive 30&ndash;45 minutes early for security.", "transport.html"),
        ("How much cash should I carry?", "About 500&ndash;1,000 yuan for small vendors, temples, toilets and taxis that cannot take QR payment. Everything else can be digital.", "money.html"),
        ("When is the best time to visit?", "April&ndash;May and September&ndash;October. Avoid the Spring Festival travel rush and the 1&ndash;7 October national holiday, when trains and sights sell out.", "destinations.html"),
    ]
    qa_html = "".join(
        f'<div class="qa-row"><h4>{q}</h4><p>{a} <a href="{h}">Read the guide</a></p></div>' for q, a, h in qa
    )

    places = [
        ("Beijing &amp; the Great Wall", "3&ndash;4 days", "Imperial set pieces, hutongs, and the wall at Mutianyu 90 minutes out of town."),
        ("Shanghai", "2&ndash;3 days", "The easiest landing city: the Bund, the French Concession, the best coffee in the country."),
        ("Guilin &amp; Yangshuo", "2&ndash;3 days", "Karst peaks, the Li River cruise, rice paddies and bicycles."),
        ("Chengdu", "2&ndash;3 days", "Pandas at opening time, teahouses, and the food that made Sichuan famous."),
        ("Xi'an", "2 days", "Terracotta Army, a city wall you can cycle, the best street food in the north."),
        ("Zhangjiajie", "2&ndash;3 days", "Sandstone pillars, mist, and the vertical views that inspired the movies."),
    ]
    place_html = "".join(
        f'<a class="place-row" href="destinations.html"><span class="place-idx">{i + 1:02d}</span>'
        f'<span class="place-name">{name}</span><span class="place-days">{days}</span>'
        f'<span class="place-note">{note}</span></a>'
        for i, (name, days, note) in enumerate(places)
    )

    checklist = [
        "Passport valid for 6+ months with blank pages",
        "Visa confirmed, or visa-free eligibility double-checked",
        "Return or onward ticket inside your permitted stay",
        "Hotel bookings with the address in English and Chinese",
        "Foreign card linked to Alipay or WeChat Pay, tested",
        "Travel eSIM installed and switched on before departure",
        "Offline map, translation app and VPN (if you use one)",
        "Travel insurance covering medical costs in China",
        "Power bank, universal adapter (220V, type A/C/I)",
        "Tissue pack and hand sanitiser (many toilets lack both)",
        "Copies of passport, visa and bookings saved offline",
        "Emergency numbers saved: 110 police, 120 ambulance, 119 fire",
    ]
    check_html = "".join(f"<li>{c}</li>" for c in checklist)

    hero = f"""<section class="hero">
<div class="hero-media"><img src="{IMG}great-wall.jpg" alt="The Mutianyu section of the Great Wall of China winding over winter mountains"></div>
<div class="hero-in">
<div class="kicker">China travel prep &middot; updated {SITE['updated']}</div>
<h1>Everything you need <em>before</em> you land in China</h1>
<p class="hero-lede">Entry rules, flights, hotels, payments, mobile data and trains &mdash; the whole first-trip setup, in the order you should do it.</p>
<div class="hero-actions">
<a class="btn btn-primary" href="visa.html">Start with documents &rarr;</a>
<a class="btn btn-ghost" href="#timeline">See the 8-week plan</a>
</div>
<div class="hero-facts">
<div><b>50</b><span>visa-free nationalities, 30 days</span></div>
<div><b>240h</b><span>transit without a visa</span></div>
<div><b>&yen;200</b><span>fee-free QR payment limit</span></div>
<div><b>4.5h</b><span>Beijing to Shanghai by rail</span></div>
</div>
</div></section>"""

    return hero + f"""
<section class="sec" id="timeline"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">The order that works</div>
<h2>An eight-week runway to arrival day</h2>
<p>Most first-trip problems come from doing these five things in the wrong order. Work down the list.</p></div></div>
<div class="timeline">{tl}</div>
</div></section>

<section class="sec" id="prep"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Step-by-step guides</div>
<h2>Six things to sort out before you fly</h2>
<p>Each guide is short, sourced, and written for someone who has never been to China.</p></div>
<a class="more" href="visa.html">Start here &rarr;</a></div>
<div class="prep-grid two">{cards}</div>
</div></section>

<div class="wrap">{ad('banner')}</div>

<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Quick answers</div>
<h2>The six questions everyone asks first</h2></div></div>
<div class="qa">{qa_html}</div>
</div></section>

<section class="sec" id="checklist"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Pre-departure checklist</div>
<h2>Twelve items, ticked before boarding</h2>
<p>Print it, or keep the page open on your phone while you pack.</p></div>
<a class="more" href="data.html">Set up your phone &rarr;</a></div>
<div class="facts">
<div><b>110</b><span>police</span></div><div><b>120</b><span>ambulance</span></div><div><b>119</b><span>fire</span></div>
</div>
<ul style="columns:2;column-gap:36px;list-style:none;padding:0;margin:0">{check_html}</ul>
</div></section>

{cta("Sort your phone before the airport", "A travel eSIM installs in minutes at home and keeps maps, messaging and translation working the moment you land.", AFF['airalo'])}

<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Where to go</div>
<h2>Six places worth building a trip around</h2>
<p>Two weeks covers three of them comfortably. More than that and you spend the holiday in transit.</p></div>
<a class="more" href="destinations.html">All destinations &rarr;</a></div>
<div class="place-list">{place_html}</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="sec-head"><div><div class="eyebrow">Next</div><h2>Pick a route, then read the fine print</h2></div></div>
{next_cards([("itineraries.html", "Routes", "7, 10 and 14-day itineraries that actually work"),
             ("safety.html", "On the ground", "Scams, etiquette and what to do in an emergency")])}
</div></section>
"""


# ----------------------------------------------------------------------------
# VISA
# ----------------------------------------------------------------------------
def visa_body():
    countries_eu = ("France, Germany, Italy, Spain, Netherlands, Switzerland, Ireland, Hungary, Austria, Belgium, "
                    "Luxembourg, Poland, Portugal, Greece, Cyprus, Slovenia, Slovakia, Norway, Finland, Denmark, "
                    "Iceland, Andorra, Monaco, Liechtenstein, Bulgaria, Romania, Croatia, Montenegro, North Macedonia, "
                    "Malta, Estonia, Latvia, Sweden, Russia, United Kingdom")
    countries_other = ("Australia, New Zealand, South Korea, Japan, Brunei, Brazil, Argentina, Chile, Peru, Uruguay, "
                       "Saudi Arabia, Oman, Kuwait, Bahrain, Canada")
    body = f"""
<h2 id="three-routes">Three legal ways in</h2>
<p>Almost every visitor enters through one of three doors. Check them in this order &mdash; the first that applies to you is the simplest.</p>
<table>
<thead><tr><th>Route</th><th>Who it covers</th><th>Stay</th><th>Conditions</th></tr></thead>
<tbody>
<tr><td><strong>Visa-free entry</strong></td><td>Ordinary passport holders from 50 countries</td><td>Up to 30 days</td><td>Tourism, business, family visits or transit; no work or study</td></tr>
<tr><td><strong>240-hour transit</strong></td><td>57 countries, entering from one country and flying on to a third</td><td>Up to 10 days</td><td>Confirmed onward ticket; enter at one of 65 approved ports</td></tr>
<tr><td><strong>Tourist visa (L)</strong></td><td>Everyone else</td><td>Per visa, usually 30&ndash;90 days</td><td>Apply before travel at a Chinese embassy or visa centre</td></tr>
</tbody></table>

<h2 id="visa-free">1. Visa-free entry: 50 countries, 30 days</h2>
<p>China's unilateral visa-free policy lets ordinary passport holders from 50 countries enter for up to 30 days without a visa. The 49-country scheme was extended in December 2026 and now runs to <strong>31 December 2028</strong>; Brunei's exemption has no end date.</p>
<p><strong>Europe:</strong> {countries_eu}.</p>
<p><strong>Asia-Pacific, Americas and the Gulf:</strong> {countries_other}.</p>
<div class="callout"><strong>Check the edges</strong>
<p>The 30 days are counted from the day after entry. The policy covers tourism, business, visiting family and transit, but not work, study or journalism. If you hold a non-ordinary passport (diplomatic, service, emergency), different rules apply.</p></div>

<h2 id="transit">2. The 240-hour transit rule</h2>
<p>Citizens of 57 countries can stay up to 10 days without a visa if they are genuinely in transit: arrive from country A, leave to country B, with a confirmed onward ticket. You can travel inside the designated region, and tourism is explicitly allowed during the stay.</p>
<ul>
<li>Enter at one of <strong>65 approved ports</strong> across 24 provinces &mdash; most international airports and several rail and sea ports qualify.</li>
<li>Hong Kong and Macao count as a third region, so London &rarr; Shanghai &rarr; Hong Kong works.</li>
<li>A round trip back to where you started does not qualify. The onward destination must be different from your origin.</li>
<li>Stays cannot be extended, and you cannot convert a transit entry into a work or study permit.</li>
</ul>
<div class="callout jade"><strong>Good to know</strong>
<p>Hainan island runs its own scheme: ordinary passport holders from <strong>81 countries</strong> can stay 30 days visa-free, but only inside Hainan province. The list was expanded in December 2026.</p></div>

<h2 id="tourist-visa">3. Tourist visa: what to prepare</h2>
<p>If neither route above fits, apply for an L visa before you travel. Applications go through the online COVA form and an appointment at the embassy or a visa application centre.</p>
<ul>
<li>Passport valid for at least six months with two blank pages.</li>
<li>Recent photo on a plain light background, sized to the local centre's spec.</li>
<li>Return flight booking and hotel reservations covering every night.</li>
<li>For first-time applicants, some centres also ask for bank statements or employment proof.</li>
<li>Typical processing is four to seven working days; express options cost more.</li>
</ul>
<p>Fees vary by nationality and by how many entries you request. Apply at least a month before departure &mdash; appointments in peak season fill up.</p>

<h2 id="border">At the border</h2>
<ol>
<li>Fill in the arrival card on the plane (or at the kiosk). Keep the address of your first hotel handy.</li>
<li>Immigration fingerprints most foreign visitors on entry; the machines are in the hall before the desks.</li>
<li>Hotels register your stay automatically. If you stay somewhere private, register with the local police station within 24 hours.</li>
<li>Customs allows reasonable personal quantities of medicine, but no fresh food, meat or seeds.</li>
</ol>

<h2 id="sources">Official sources</h2>
<ul>
<li>National Immigration Administration &mdash; visa-free and transit policy pages (nia.gov.cn, English section).</li>
<li>Your nearest Chinese embassy or consulate &mdash; the visa list and fee table for your nationality.</li>
<li>The airline &mdash; some carriers check visa eligibility before boarding and will ask for the onward ticket.</li>
</ul>
<p class="small">Rules change more often than any guide can track. Confirm on the immigration administration site or with your embassy before booking.</p>
"""
    aside = aside_toc(
        [("three-routes", "Three ways in"), ("visa-free", "Visa-free, 50 countries"),
         ("transit", "240-hour transit"), ("tourist-visa", "Tourist visa"),
         ("border", "At the border"), ("sources", "Official sources")],
        "Border kit",
        ["Passport + visa printout", "First hotel address, in Chinese", "Onward ticket screenshot", "Arrival card pen"],
    )
    return page_head_html(
        [("China", "index.html"), ("Visa &amp; entry", None)],
        "Visa and entry: who gets in without one",
        "Fifty nationalities can stay 30 days visa-free, 57 can use the 240-hour transit rule, and everyone else needs a tourist visa. Here is how to pick the right door.",
        "7 min", "National Immigration Administration, embassy notices", "great-wall.jpg"
    ) + article(body, aside) + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("booking.html", "Next step", "Flights and hotels that accept foreign guests"),
         ("money.html", "Also needed", "Payments: linking a foreign card")])


# ----------------------------------------------------------------------------
# BOOKING
# ----------------------------------------------------------------------------
def booking_body():
    body = f"""
<h2 id="flights">Flights: timing beats fare hunting</h2>
<p>Long-haul prices to China swing less than people expect. What actually changes your trip is <em>which</em> airport you fly into and how many connections you accept.</p>
<ul>
<li><strong>Book 2&ndash;3 months ahead</strong> for April&ndash;May and September&ndash;October. Peak-season fares firm up much earlier.</li>
<li><strong>Cheapest months</strong> are usually November, early December, late January and March, outside the Spring Festival rush.</li>
<li><strong>Pick your arrival airport</strong>: Beijing has PEK and PKX, Shanghai has PVG and SHA, plus Guangzhou CAN, Chengdu TFU, Kunming KMG.</li>
<li><strong>Direct beats cheap</strong> on a first trip. A 20-hour connection turns day one into a write-off.</li>
</ul>
<div class="callout"><strong>Watch the airport code</strong>
<p>Beijing Capital (PEK) and Beijing Daxing (PKX) are 70 km apart. Shanghai Pudong (PVG) and Hongqiao (SHA) are 60 km apart. A cheap ticket into the wrong airport can cost more in transfers than it saves.</p></div>

<h2 id="hotels">Hotels: the rule most first-timers miss</h2>
<p>Chinese hotels need a licence to register foreign guests. International brands and most four-star-plus properties have it; small domestic chains and cheap guesthouses often do not, and will turn you away at check-in even with a paid booking.</p>
<ul>
<li>Filter for properties that explicitly accept foreign passports, or stick to international brands.</li>
<li>Booking.com and Agoda label this better than domestic apps; Trip.com shows it in the policy section.</li>
<li>Apartment rentals are patchy &mdash; short-stay hosting is restricted in many cities, and building security may refuse entry.</li>
<li>Prices are per room, taxes included. Breakfast is often a 60&ndash;120 yuan add-on worth taking on day one.</li>
</ul>
<table>
<thead><tr><th>City</th><th>Best area for a first visit</th><th>Why</th></tr></thead>
<tbody>
<tr><td>Beijing</td><td>Wangfujing, Gulou or Sanlitun</td><td>Walkable to the Forbidden City; metro lines converge</td></tr>
<tr><td>Shanghai</td><td>The Bund, Jing'an or the Former French Concession</td><td>Riverside walks, cafés, two metro lines within minutes</td></tr>
<tr><td>Xi'an</td><td>Inside the city wall, near the Bell Tower</td><td>Muslim Quarter and the wall are on foot; station is 15 min by metro</td></tr>
<tr><td>Chengdu</td><td>Chunxi Road or Kuanzhai Alley</td><td>Food, teahouses and the panda shuttle all nearby</td></tr>
<tr><td>Guilin</td><td>Two nights in Guilin, two in Yangshuo</td><td>The Li River cruise connects them; Yangshuo is the scenery</td></tr>
</tbody></table>

<h2 id="costs">What a night costs</h2>
<div class="facts">
<div><b>$15&ndash;30</b><span>hostel dorm</span></div>
<div><b>$45&ndash;90</b><span>good three-star</span></div>
<div><b>$100&ndash;240</b><span>four to five star</span></div>
</div>
<p class="small">Indicative 2027 prices for two people or a double room in a major city; Yangshuo and Zhangjiajie run 20&ndash;30% cheaper outside holidays.</p>

<h2 id="book">Where to book</h2>
<ul>
<li><strong>Trip.com</strong> &mdash; the best English-language inventory for Chinese hotels, trains and flights in one place.</li>
<li><strong>Booking.com / Agoda</strong> &mdash; strong for international brands and free-cancellation rates.</li>
<li><strong>Klook</strong> &mdash; attraction tickets and day tours, including timed entry to the Forbidden City and the Great Wall shuttle.</li>
<li><strong>Airline sites</strong> &mdash; book long-haul directly; changes are far easier than through an OTA.</li>
</ul>
<div class="callout jade"><strong>Keep the paperwork</strong>
<p>Save every confirmation as a screenshot and as a PDF. Border officers may ask for the first night's address, and hotel front desks recognise the Chinese name faster than the English one.</p></div>

<h2 id="when">Book in this order</h2>
<ol>
<li>Visa route confirmed (or visa in hand).</li>
<li>Long-haul flights, into the airport you actually want.</li>
<li>Hotels with foreign-guest registration, cancellable rates first.</li>
<li>Rail tickets when the 15-day window opens &mdash; see <a href="transport.html">getting around</a>.</li>
<li>Timed attractions 3&ndash;7 days out, especially the Forbidden City and major museums.</li>
</ol>
"""
    aside = aside_toc(
        [("flights", "Flights"), ("hotels", "Hotels"), ("costs", "Nightly costs"),
         ("book", "Where to book"), ("when", "Booking order")],
        "Booking kit",
        ["Passport names exactly as printed", "Cancellable rates first", "Airport-to-hotel distance", "Screenshot every booking"],
    )
    return page_head_html(
        [("China", "index.html"), ("Flights &amp; hotels", None)],
        "Flights and hotels: book the right ones",
        "Which airport, which month, and why a cheap hotel can refuse you at check-in. The booking decisions that shape the rest of the trip.",
        "6 min", None, "shanghai.jpg"
    ) + article(body, aside) + cta(
        "Compare hotels that accept foreign passports",
        "Filter for foreign-guest registration before you pay, and keep a cancellable rate while you compare neighbourhoods.",
        AFF["trip_hotel"], "Search hotels") + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("money.html", "Next step", "Money: payments that actually work"),
         ("transport.html", "Later", "Trains, metro and airport transfers")])


# ----------------------------------------------------------------------------
# MONEY
# ----------------------------------------------------------------------------
def money_body():
    body = f"""
<h2 id="reality">The reality: almost everything is a QR code</h2>
<p>Street vendors, temples, taxis, museum ticket desks and vending machines all expect a scan. Cash is still legal tender and shops must accept it, but in practice the two wallet apps do 95% of the work: <strong>Alipay</strong> and <strong>WeChat Pay</strong>.</p>
<p>Both now accept foreign credit and debit cards. Set this up at home, before you fly, because verifying a passport on airport Wi-Fi is the single most common first-day delay.</p>

<h2 id="setup">Set up Alipay in six steps</h2>
<ol>
<li>Install Alipay from your app store and register with your home mobile number.</li>
<li>Open <em>Me &rarr; Bank Cards &rarr; Add bank card</em>.</li>
<li>Enter a Visa, Mastercard, Amex, JCB or Discover card number, then confirm the one-time code from your bank.</li>
<li>Complete identity verification with your passport &mdash; photo page, then a selfie.</li>
<li>Set a six-digit payment password.</li>
<li>Test it: buy something small (a coffee, a metro ticket) before you rely on it for a hotel bill.</li>
</ol>
<p>WeChat Pay follows the same pattern through <em>Me &rarr; Services &rarr; Wallet</em>. Most travellers set up both, because a few merchants accept only one.</p>

<h2 id="fees">The 200-yuan line</h2>
<table>
<thead><tr><th>Payment size</th><th>Service fee</th><th>What it means</th></tr></thead>
<tbody>
<tr><td>&yen;200 or less</td><td>None</td><td>Meals, metro, taxis, snacks &mdash; effectively free to pay</td></tr>
<tr><td>Over &yen;200</td><td>3% of the whole amount</td><td>A &yen;300 dinner costs &yen;309; a &yen;1,000 hotel bill costs &yen;1,030</td></tr>
<tr><td>Your own bank</td><td>Its foreign-transaction fee</td><td>Typically 0&ndash;3%, on top of the above</td></tr>
</tbody></table>
<div class="callout"><strong>Cheaper habit</strong>
<p>For anything over &yen;200, tap the physical card at the counter when the merchant takes cards &mdash; no 3% fee. Or split the bill into two payments under &yen;200, which most restaurants will do without complaint.</p></div>

<h2 id="limits">Limits</h2>
<table>
<thead><tr><th></th><th>Alipay</th><th>WeChat Pay</th></tr></thead>
<tbody>
<tr><td>Single payment</td><td>&yen;3,000</td><td>&yen;6,500</td></tr>
<tr><td>Monthly</td><td>&yen;50,000</td><td>&yen;50,000</td></tr>
<tr><td>Yearly</td><td>&yen;60,000</td><td>&yen;65,000</td></tr>
</tbody></table>
<p>Regulators also cap foreign-card spending at <strong>US$5,000 per transaction and US$50,000 per year</strong>. Limits rise with fuller identity verification, and the app page always shows the number that applies to you.</p>

<h2 id="cash">Cash, cards and ATMs</h2>
<ul>
<li>Carry <strong>500&ndash;1,000 yuan</strong> in small notes for temples, tiny shops, rural buses and toilets.</li>
<li>Withdraw at Bank of China or ICBC ATMs; they take foreign cards and print English menus. Airport rates are fine; hotel desks are not.</li>
<li>Counterfeit &yen;100 notes exist &mdash; accept change from staffed tills, not from strangers offering to "help".</li>
<li>UnionPay, Visa and Mastercard work at hotels, malls, airports and high-speed rail counters. Everywhere else, assume QR only.</li>
</ul>

<h2 id="tipping">Tipping and taxes</h2>
<p>Not expected, not customary, and sometimes refused. High-end restaurants add a 10&ndash;15% service charge, which appears on the bill. Taxi drivers do not expect a round-up. Hotel porters appreciate 10&ndash;20 yuan but will not ask.</p>

<h2 id="budget">Daily budget, roughly</h2>
<div class="facts">
<div><b>$45&ndash;70</b><span>hostel, street food, metro</span></div>
<div><b>$90&ndash;160</b><span>three-star, restaurants, some taxis</span></div>
<div><b>$200+</b><span>four-star, guides, private transfers</span></div>
</div>
<p class="small">Per person per day, excluding long-haul flights. Beijing and Shanghai sit at the top of each band; Chengdu, Xi'an and Guilin at the bottom.</p>

<h2 id="scams">Three money scams to recognise</h2>
<ul>
<li><strong>"The meter is broken"</strong> &mdash; at stations and tourist sites. Use the official taxi queue or DiDi instead.</li>
<li><strong>The tea-house invitation</strong> &mdash; a friendly stranger invites you for tea, then a four-figure bill arrives. Walk out before ordering.</li>
<li><strong>The art-student gallery</strong> &mdash; near major sights; ends with pressure to buy "student work" at gallery prices.</li>
</ul>
"""
    aside = aside_toc(
        [("reality", "The QR reality"), ("setup", "Alipay setup"), ("fees", "The 200-yuan line"),
         ("limits", "Limits"), ("cash", "Cash &amp; ATMs"), ("tipping", "Tipping"),
         ("budget", "Daily budget"), ("scams", "Money scams")],
        "Wallet kit",
        ["Two wallet apps, both tested", "One card that works abroad", "&yen;500&ndash;1,000 in cash", "Bank app for one-time codes"],
    )
    return page_head_html(
        [("China", "index.html"), ("Money &amp; payments", None)],
        "Money: pay for anything with a foreign card",
        "Link your card to Alipay or WeChat Pay before you fly, learn the 200-yuan fee line, and carry just enough cash for the corners that still want it.",
        "8 min", "Platform help centres, Shanghai municipal guide", "chengdu.jpg"
    ) + article(body, aside) + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("data.html", "Next step", "Data &amp; apps: get online before you land"),
         ("safety.html", "Also read", "Scams, etiquette and emergencies")])


# ----------------------------------------------------------------------------
# DATA
# ----------------------------------------------------------------------------
def data_body():
    body = f"""
<h2 id="blocked">What is actually blocked</h2>
<p>On Chinese networks &mdash; home broadband, hotel Wi-Fi, local SIM data &mdash; Google (search, Gmail, Maps, Drive), WhatsApp, Instagram, Facebook, YouTube, X and most Western news sites do not load. Apple's App Store, Bing and Microsoft services generally work.</p>
<p>This is not a reason to cancel the trip. It is a reason to sort out connectivity <em>before</em> you leave, because the workarounds are much harder to install once you are inside.</p>

<h2 id="options">Three ways to get online</h2>
<table>
<thead><tr><th>Option</th><th>How it behaves</th><th>Best for</th></tr></thead>
<tbody>
<tr><td><strong>Travel eSIM</strong></td><td>Data routes through a foreign carrier, so your usual apps work on mobile data</td><td>Most visitors; simplest setup</td></tr>
<tr><td><strong>Home carrier roaming</strong></td><td>Same effect as an eSIM, often pricier per GB</td><td>Short trips, existing packages</td></tr>
<tr><td><strong>Local SIM</strong></td><td>Cheap data, real Chinese number, but filtered and needs passport registration</td><td>Long stays; app verification that needs a +86 number</td></tr>
</tbody></table>
<div class="callout"><strong>The one rule</strong>
<p>Install and activate your eSIM at home, on your own Wi-Fi. Foreign eSIMs often cannot be downloaded once you are in mainland China, and airport Wi-Fi needs an SMS code you may not receive.</p></div>

<h2 id="esim">Choosing an eSIM</h2>
<p>Plans for China are competitive: expect roughly <strong>US$5&ndash;25</strong> for a 7&ndash;30 day package with 5&ndash;20 GB, and US$20&ndash;70 for unlimited options. Prices move constantly, so compare at checkout rather than trusting a list.</p>
<ul>
<li>Check that the plan says "China mainland" and lists China Unicom or China Telecom as the local network.</li>
<li>Prefer providers that state data is routed outside mainland China &mdash; that is what keeps Google and WhatsApp working.</li>
<li>Travel eSIMs are data-only. They do not give you a Chinese phone number, so app registrations needing SMS still fail.</li>
<li>Keep your home SIM active (with roaming for texts) to receive bank and app verification codes.</li>
</ul>

<h2 id="setup">Setup, in order</h2>
<ol>
<li>Buy and install the eSIM at home; label it clearly in your phone settings.</li>
<li>Turn on data roaming for that line, but leave it off until you land.</li>
<li>Before flying, screenshot your hotel address and download offline maps for each city.</li>
<li>On landing, enable the eSIM and test: open a Google search, send a WhatsApp message.</li>
<li>If you also use a VPN, install and test it at home &mdash; availability changes and it is a backup, not a plan.</li>
</ol>

<h2 id="apps">The ten apps that replace everything else</h2>
<table>
<thead><tr><th>App</th><th>What it does</th></tr></thead>
<tbody>
<tr><td>Alipay</td><td>Payments, metro QR, translate, taxis &mdash; the closest thing to a single super-app</td></tr>
<tr><td>WeChat</td><td>Messaging, payments, mini-programs for attractions and restaurants</td></tr>
<tr><td>Amap (Gaode)</td><td>Best local navigation, English mode included; far better than Google in China</td></tr>
<tr><td>Apple Maps</td><td>Works well for transit directions in major cities</td></tr>
<tr><td>DiDi</td><td>Ride-hailing with an English interface and foreign card support</td></tr>
<tr><td>Trip.com</td><td>Hotels, trains, flights, attraction tickets in English</td></tr>
<tr><td>12306</td><td>Official rail booking; passport-linked, English version available</td></tr>
<tr><td>Dianping / Meituan</td><td>Restaurant reviews and food delivery; Chinese-only, worth the effort</td></tr>
<tr><td>Baidu Translate</td><td>Camera translation of menus and signs; works offline with a pack</td></tr>
<tr><td>Pleco</td><td>Best Chinese dictionary, handwriting and camera lookup</td></tr>
</tbody></table>

<h2 id="wifi">Wi-Fi, power and plugs</h2>
<ul>
<li>Hotel Wi-Fi is universal and usually free, but filtered. Treat it as "email and maps", not "Instagram".</li>
<li>Power is <strong>220V, 50Hz</strong>, with type A, C and I sockets. Bring a universal adapter; most phones charge fine.</li>
<li>Bring a power bank &mdash; you will run maps and translation all day, and rental kiosks are rare outside malls.</li>
<li>Public charging stations in airports need a Chinese app account more often than not.</li>
</ul>
"""
    aside = aside_toc(
        [("blocked", "What is blocked"), ("options", "Three options"), ("esim", "Choosing an eSIM"),
         ("setup", "Setup order"), ("apps", "Ten apps"), ("wifi", "Wi-Fi &amp; power")],
        "Phone kit",
        ["eSIM installed at home", "Offline maps per city", "Translation app + offline pack", "Power bank, adapter"],
    )
    return page_head_html(
        [("China", "index.html"), ("Mobile data &amp; apps", None)],
        "Mobile data: get online before you land",
        "Google, WhatsApp and Instagram do not load on local networks. A travel eSIM that routes data abroad fixes it, if you install it before you fly.",
        "7 min", "Provider plan pages, carrier documentation", "train.jpg"
    ) + article(body, aside) + cta(
        "Compare China eSIM plans",
        "Data-only plans that keep your usual apps working on mobile data. Install at home, activate on landing.",
        AFF["airalo"], "See eSIM plans") + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("transport.html", "Next step", "Getting around: trains, metro, taxis"),
         ("itineraries.html", "Then", "Pick a route that fits your days")])


# ----------------------------------------------------------------------------
# TRANSPORT
# ----------------------------------------------------------------------------
def transport_body():
    body = f"""
<h2 id="rail">High-speed rail is the default</h2>
<p>China's high-speed network replaces most short-haul flights. Trains are punctual, comfortable and city-centre to city-centre, which usually beats a 90-minute airport process.</p>
<table>
<thead><tr><th>Route</th><th>Fastest time</th><th>Second class, approx.</th></tr></thead>
<tbody>
<tr><td>Beijing &ndash; Shanghai</td><td>4h 18m</td><td>&yen;553</td></tr>
<tr><td>Beijing &ndash; Xi'an</td><td>4h 20m</td><td>&yen;515</td></tr>
<tr><td>Shanghai &ndash; Hangzhou</td><td>45m</td><td>&yen;73</td></tr>
<tr><td>Chengdu &ndash; Chongqing</td><td>1h 10m</td><td>&yen;154</td></tr>
<tr><td>Guilin &ndash; Guangzhou</td><td>2h 30m</td><td>&yen;215</td></tr>
</tbody></table>
<p class="small">Indicative 2027 fares, second class. Business and first class cost roughly 1.6&times; and 3&times;.</p>

<h2 id="booking">Booking with a passport</h2>
<ol>
<li>Register on <strong>12306</strong> (official, has an English interface) with your passport name exactly as printed.</li>
<li>Tickets open about <strong>15 days</strong> before departure; popular weekend trains sell out within hours.</li>
<li>Pay with an international card or Alipay. You receive an e-ticket &mdash; there is nothing to collect.</li>
<li>At the station, scan the passport itself at the gate. Staff can also look you up at a counter.</li>
<li>Allow <strong>30&ndash;45 minutes</strong> before departure: bag scan, ID check, then a long walk to the platform.</li>
</ol>
<div class="callout"><strong>If 12306 rejects your card</strong>
<p>Trip.com books the same trains with a markup of a few yuan and takes foreign cards reliably. It also handles changes in English, which the official app does not always do well.</p></div>

<h2 id="city">Inside the city</h2>
<ul>
<li><strong>Metro</strong> &mdash; every big city has one, signed in English, fares &yen;3&ndash;10. Buy at the machine or scan the transport QR inside Alipay.</li>
<li><strong>Taxis</strong> &mdash; flag fall &yen;13&ndash;14, then &yen;2.3&ndash;2.6/km. Use the official queue, never a driver who approaches you inside the terminal.</li>
<li><strong>DiDi</strong> &mdash; the local ride-hailing app, English interface, foreign cards accepted. Cheaper than taxis and no language barrier.</li>
<li><strong>Bike share</strong> &mdash; Meituan and HelloBike are everywhere; you need the app and a deposit-free account.</li>
<li><strong>Buses</strong> &mdash; cheap but signage is Chinese-only; skip unless you are staying a while.</li>
</ul>

<h2 id="airport">Airport transfers</h2>
<table>
<thead><tr><th>City</th><th>Option</th><th>Cost / time</th></tr></thead>
<tbody>
<tr><td>Shanghai PVG</td><td>Maglev to Longyang Road, then metro</td><td>&yen;50, 8 min + metro</td></tr>
<tr><td>Shanghai PVG</td><td>Metro line 2 all the way</td><td>&yen;8, 60&ndash;80 min</td></tr>
<tr><td>Beijing PEK</td><td>Airport Express to Dongzhimen</td><td>&yen;25, 25 min</td></tr>
<tr><td>Beijing PKX</td><td>Daxing Airport Express</td><td>&yen;35, 20 min to Caoqiao</td></tr>
<tr><td>Any city</td><td>Official taxi rank</td><td>&yen;100&ndash;200 to the centre</td></tr>
</tbody></table>

<h2 id="luggage">Practical notes</h2>
<ul>
<li>Luggage racks on trains fill fast; board early if you travel with a large case.</li>
<li>Station security bans lighters, knives and full water bottles &mdash; drink or ditch before the scanner.</li>
<li>Food on board is basic; buy noodles or baozi in the station concourse.</li>
<li>Keep your passport on you at all times; it is your ticket, your ID and your hotel key.</li>
</ul>
"""
    aside = aside_toc(
        [("rail", "High-speed rail"), ("booking", "Booking"), ("city", "In the city"),
         ("airport", "Airport transfers"), ("luggage", "Practical notes")],
        "Travel kit",
        ["Passport in a pocket, not a bag", "12306 or Trip.com account", "Metro QR set up in Alipay", "Station arrival 45 min early"],
    )
    return page_head_html(
        [("China", "index.html"), ("Getting around", None)],
        "Getting around: trains, metro and taxis",
        "High-speed rail, passport-as-ticket, metro QR codes and the airport transfers that are actually worth paying for.",
        "6 min", "12306, operator fare tables", "train.jpg"
    ) + article(body, aside) + cta(
        "Book trains and transfers in English",
        "Same trains as the official app, foreign cards accepted, changes handled without a Chinese phone number.",
        AFF["trip"], "Search trains") + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("itineraries.html", "Next step", "Routes: 7, 10 and 14 days"),
         ("destinations.html", "Also", "Where to go, and when")])


# ----------------------------------------------------------------------------
# ITINERARIES
# ----------------------------------------------------------------------------
def itineraries_body():
    body = f"""
<h2 id="rule">One rule before you plan</h2>
<p>China is the size of a continent. Every extra city costs you half a day of transit. As a working rule: <strong>three cities in seven days, four in ten, five in fourteen</strong> &mdash; and only if the rail links are fast.</p>

<h2 id="seven">7 days: Beijing, Xi'an, Shanghai</h2>
<table>
<thead><tr><th>Day</th><th>Plan</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>1</td><td>Land in Beijing, walk Wangfujing, early night</td><td>Beat jet lag with daylight, not naps</td></tr>
<tr><td>2</td><td>Forbidden City, Jingshan Park, hutongs</td><td>Book timed entry days ahead; closed Mondays</td></tr>
<tr><td>3</td><td>Mutianyu Great Wall, cable car up, toboggan down</td><td>Leave 7am; the 8&ndash;10am crowd is brutal</td></tr>
<tr><td>4</td><td>Morning train to Xi'an, city wall at sunset</td><td>4h 20m; cycle the wall for &yen;45</td></tr>
<tr><td>5</td><td>Terracotta Army, Muslim Quarter food</td><td>Army is 40 min by bus; go at opening</td></tr>
<tr><td>6</td><td>Train to Shanghai, the Bund at dusk</td><td>6h; or fly 2h 15m</td></tr>
<tr><td>7</td><td>Former French Concession, Yu Garden, fly home</td><td>PVG is 45&ndash;60 min from the centre</td></tr>
</tbody></table>

<h2 id="ten">10 days: add Chengdu</h2>
<p>Same start, then Beijing &rarr; Xi'an &rarr; Chengdu &rarr; Shanghai. Three extra nights buy you pandas, teahouses and Sichuan food, at the cost of one more travel day.</p>
<ul>
<li><strong>Day 6&ndash;7:</strong> Xi'an to Chengdu, 3h 30m by rail. Pandas early on day 7.</li>
<li><strong>Day 8:</strong> Leshan Buddha day trip, or a slow day in People's Park teahouses.</li>
<li><strong>Day 9&ndash;10:</strong> Fly Chengdu to Shanghai, 2h 40m; finish with the Bund and a museum.</li>
</ul>

<h2 id="fourteen">14 days: the classic loop</h2>
<p>Beijing &rarr; Xi'an &rarr; Chengdu &rarr; Guilin/Yangshuo &rarr; Shanghai, or swap Guilin for Zhangjiajie if you want mountains over rivers.</p>
<table>
<thead><tr><th>Stop</th><th>Nights</th><th>Why</th></tr></thead>
<tbody>
<tr><td>Beijing</td><td>3</td><td>Forbidden City, Great Wall, hutongs</td></tr>
<tr><td>Xi'an</td><td>2</td><td>Terracotta Army, city wall, Muslim Quarter</td></tr>
<tr><td>Chengdu</td><td>2</td><td>Pandas, teahouses, Sichuan food</td></tr>
<tr><td>Guilin &amp; Yangshuo</td><td>3</td><td>Li River cruise, karst cycling, rice terraces</td></tr>
<tr><td>Shanghai</td><td>2</td><td>Bund, museums, easy exit</td></tr>
<tr><td>Transit days</td><td>2</td><td>Rail and flights between the above</td></tr>
</tbody></table>

<h2 id="season">Season notes</h2>
<ul>
<li><strong>April&ndash;May:</strong> best all-round. Mild, green, occasional rain in the south.</li>
<li><strong>September&ndash;October:</strong> dry and clear in the north; book early for the October holiday.</li>
<li><strong>July&ndash;August:</strong> hot and crowded; head north or to the mountains.</li>
<li><strong>November&ndash;March:</strong> cold in Beijing, mild in the south, few crowds, cheapest hotels.</li>
<li><strong>Avoid:</strong> the Spring Festival travel rush and 1&ndash;7 October, when half the country moves.</li>
</ul>
"""
    aside = aside_toc(
        [("rule", "The one rule"), ("seven", "7 days"), ("ten", "10 days"),
         ("fourteen", "14 days"), ("season", "Season notes")],
        "Route kit",
        ["Rail times between cities", "One rest day per week", "Book timed entries early", "Leave the last day free"],
    )
    return page_head_html(
        [("China", "index.html"), ("Routes", None)],
        "Routes: 7, 10 and 14 days that actually work",
        "Three cities in a week, four in ten days, five in two weeks &mdash; with the real rail times and the days you should not book anything.",
        "6 min", None, "guilin.jpg"
    ) + article(body, aside) + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("destinations.html", "Next", "Where to go, and when to go"),
         ("transport.html", "Also", "How the trains actually work")])


# ----------------------------------------------------------------------------
# DESTINATIONS
# ----------------------------------------------------------------------------
def destinations_body():
    places = [
        ("Beijing &amp; the Great Wall", "great-wall.jpg", "3&ndash;4 days",
         "Imperial set pieces &mdash; Forbidden City, Temple of Heaven, hutongs &mdash; plus the wall at Mutianyu, 90 minutes out of town. Best April&ndash;May and September&ndash;October.",
         "Fly into PEK or PKX; the wall is a day trip, not a base."),
        ("Shanghai", "shanghai.jpg", "2&ndash;3 days",
         "The easiest landing city: the Bund, the Former French Concession, world-class museums and the best coffee in the country. Add a Hangzhou day trip on the 45-minute train.",
         "Best for first-timers who want a soft landing and a fast exit."),
        ("Guilin &amp; Yangshuo", "guilin.jpg", "2&ndash;3 days",
         "Karst peaks, the Li River cruise from Guilin to Yangshuo, and cycling through rice paddies. April&ndash;October; the cruise is best in higher water.",
         "Sleep two nights in Yangshuo, not Guilin."),
        ("Chengdu", "chengdu.jpg", "2&ndash;3 days",
         "Pandas at opening time, teahouses in People's Park, and the food that made Sichuan famous. Mild year round, hazy in winter.",
         "Book the panda base for 7:30am; they nap by ten."),
        ("Xi'an", None, "2 days",
         "Terracotta Army, the Ming city wall you can cycle in 90 minutes, and the Muslim Quarter for the best street food in the north.",
         "Everything inside the wall is walkable; stay near the Bell Tower."),
        ("Zhangjiajie", None, "2&ndash;3 days",
         "The sandstone pillars that inspired floating mountains in the movies. Misty, vertical and genuinely vertiginous; April&ndash;October.",
         "Base in Wulingyuan village, not the city."),
    ]
    cards = ""
    for name, img, days, blurb, tip in places:
        media = (f'<div class="prep-media"><img src="{IMG}{img}" alt="" loading="lazy"></div>'
                 if img else '<div class="prep-media" style="display:grid;place-items:center;background:linear-gradient(150deg,#f2e9db,#e9dcc7)"><span style="font-family:var(--serif);font-size:26px;color:#bf3f28">&#9670;</span></div>')
        cards += f"""<article class="prep">{media}<div class="prep-body">
<h3>{name}</h3><p class="small" style="margin:0 0 4px;letter-spacing:.12em;text-transform:uppercase;font-size:10.5px">{days}</p>
<p>{blurb}</p><p class="small" style="margin:0"><strong>Tip:</strong> {tip}</p>
</div></article>"""

    body = f"""
<h2 id="how">How to choose</h2>
<p>First trip, ten days or fewer: pick <strong>Beijing + Shanghai</strong> and add Xi'an if you want the history. Two weeks: add Guilin or Chengdu. Two weeks and a taste for mountains: swap a city for Zhangjiajie.</p>
<div class="wrap" style="padding:0"><div class="prep-grid" style="grid-template-columns:repeat(2,1fr)">{cards}</div></div>

<h2 id="season">When to go, by place</h2>
<table>
<thead><tr><th>Place</th><th>Best months</th><th>Avoid</th></tr></thead>
<tbody>
<tr><td>Beijing</td><td>April&ndash;May, September&ndash;October</td><td>July&ndash;August heat; Spring Festival</td></tr>
<tr><td>Shanghai</td><td>March&ndash;May, October&ndash;November</td><td>Plum-rain June; typhoon season August</td></tr>
<tr><td>Guilin / Yangshuo</td><td>April&ndash;June, September&ndash;October</td><td>January fog; July crowds</td></tr>
<tr><td>Chengdu</td><td>March&ndash;June, September&ndash;November</td><td>Winter haze</td></tr>
<tr><td>Xi'an</td><td>April&ndash;May, September&ndash;October</td><td>Summer heat, winter smog</td></tr>
<tr><td>Zhangjiajie</td><td>April&ndash;June, September&ndash;October</td><td>Ice in January; holiday crowds</td></tr>
</tbody></table>

<h2 id="skip">What first-timers can skip</h2>
<ul>
<li><strong>Four cities in seven days.</strong> You will remember the stations, not the sights.</li>
<li><strong>Yangtze cruises under four nights.</strong> The good stretch is longer than a weekend.</li>
<li><strong>Shopping malls and theme parks</strong> &mdash; unless you are travelling with children, in which case Shanghai Disney is genuinely well run.</li>
<li><strong>Tibet and Xinjiang on a first trip</strong> &mdash; both need permits, guides and extra lead time. Worth doing, but not in a ten-day loop.</li>
</ul>
"""
    aside = aside_toc(
        [("how", "How to choose"), ("season", "When to go"), ("skip", "What to skip")],
        "Place kit",
        ["Two nights minimum per city", "Check museum closing days", "Book rooftop or river views early", "Keep one flexible day"],
    )
    return page_head_html(
        [("China", "index.html"), ("Where to go", None)],
        "Where to go: six places worth a trip",
        "Beijing, Shanghai, Guilin, Chengdu, Xi'an and Zhangjiajie &mdash; how long each deserves, the best months, and the one tip that changes the visit.",
        "5 min", None, "shanghai.jpg"
    ) + article(body, aside) + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("itineraries.html", "Next", "Turn these places into a route"),
         ("booking.html", "Also", "Book hotels that accept foreign guests")])


# ----------------------------------------------------------------------------
# SAFETY
# ----------------------------------------------------------------------------
def safety_body():
    body = f"""
<h2 id="risk">The honest risk picture</h2>
<p>Violent crime against visitors is rare, and cities feel safe at night. The friction is administrative and social: scams built on friendliness, queues that are not queues, toilets without paper, and a language barrier that makes small problems feel large.</p>

<h2 id="scams">Six scams and how they start</h2>
<ul>
<li><strong>The tea invitation.</strong> A well-dressed stranger practises English, suggests a traditional tea house, and a four-figure bill appears. Leave before ordering.</li>
<li><strong>The art student.</strong> Near the Bund or Wangfujing: a student invites you to an exhibition that ends in a hard sell.</li>
<li><strong>Fake taxi at the terminal.</strong> Drivers approach you inside arrivals. Ignore them; use the official rank or DiDi.</li>
<li><strong>The "closed" attraction.</strong> A rickshaw driver says the museum is closed today and offers a tour instead. Check opening hours yourself.</li>
<li><strong>Money switching.</strong> Short-change tricks at small stalls; count your change slowly.</li>
<li><strong>Friendship requests online.</strong> Investment or crypto "opportunities" from someone you met travelling &mdash; always a scam.</li>
</ul>

<h2 id="emergency">If something goes wrong</h2>
<table>
<thead><tr><th>Number</th><th>Service</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>110</td><td>Police</td><td>English-speaking officers in major cities; ask for a translator</td></tr>
<tr><td>120</td><td>Ambulance</td><td>Payment expected at the hospital; insurance reclaims later</td></tr>
<tr><td>119</td><td>Fire</td><td>&mdash;</td></tr>
<tr><td>12308</td><td>Consular helpline</td><td>Your embassy's emergency line is usually faster</td></tr>
</tbody></table>
<div class="callout"><strong>Insurance is not optional</strong>
<p>Public hospitals treat foreigners, but payment comes first and international clinics are expensive. A policy with medical evacuation is the difference between an inconvenience and a catastrophe.</p></div>

<h2 id="health">Health and water</h2>
<ul>
<li>Tap water is not drinkable. Hotels provide kettles and bottled water; restaurants serve boiled tea safely.</li>
<li>Street food is generally fine where locals queue &mdash; high turnover beats empty stalls.</li>
<li>Pharmacies are everywhere and staff will help with a translation app; bring your own prescriptions in original packaging.</li>
<li>Air quality in northern winters can be poor; sensitive travellers should check daily AQI.</li>
</ul>

<h2 id="etiquette">Etiquette that actually matters</h2>
<ul>
<li><strong>Queue properly</strong> at metros and ticket desks; cutting in gets loudly corrected.</li>
<li><strong>Two hands</strong> for receiving a business card, gift or cup of tea.</li>
<li><strong>Chopsticks</strong> stay out of rice bowls upright; do not tap them on the rim.</li>
<li><strong>No tipping</strong> &mdash; it can cause confusion outside hotels and upscale restaurants.</li>
<li><strong>Ask before photographing people</strong>, and never photograph officials, police or military.</li>
<li><strong>Temples</strong>: cover shoulders, keep voices low, do not point at statues with one finger.</li>
<li><strong>Toilets</strong>: carry tissue and sanitiser; squat toilets are standard outside malls and hotels.</li>
</ul>

<h2 id="practical">Small practicalities</h2>
<ul>
<li>Smoking is banned indoors in most cities, and enforced in airports and stations.</li>
<li>Bring a translation app with an offline pack &mdash; menus and taxi drivers rarely have English.</li>
<li>Save your hotel's name and address in Chinese characters; show the phone rather than pronounce it.</li>
<li>Cash for temples, rural buses and toilets; QR for everything else.</li>
</ul>
"""
    aside = aside_toc(
        [("risk", "Risk picture"), ("scams", "Six scams"), ("emergency", "Emergencies"),
         ("health", "Health &amp; water"), ("etiquette", "Etiquette"), ("practical", "Practicalities")],
        "Safety kit",
        ["Insurance policy number saved", "Embassy number in contacts", "Hotel address in Chinese", "Tissue and sanitiser"],
    )
    return page_head_html(
        [("China", "index.html"), ("Safety &amp; etiquette", None)],
        "Safety, scams and the etiquette that matters",
        "China is safer than its headlines suggest. The real risks are small: friendly scams, queues, toilets, and a language barrier at the wrong moment.",
        "7 min", None, "chengdu.jpg"
    ) + article(body, aside) + cta(
        "Travel insurance that pays hospitals directly",
        "Public hospitals ask for payment first. A policy with medical cover and evacuation turns a crisis into an inconvenience.",
        AFF["insurance"], "Compare cover") + f'<div class="wrap">{ad("banner")}</div>' + next_cards(
        [("money.html", "Also read", "Money scams and the 200-yuan line"),
         ("visa.html", "Before that", "Entry rules and the border")])


# ----------------------------------------------------------------------------
# LINKS (link-in-bio hub for video descriptions)
# ----------------------------------------------------------------------------
def links_body():
    def row(href, title, meta, sponsored=False):
        rel = ' target="_blank" rel="sponsored nofollow noopener"' if sponsored else ""
        tag = ' <span class="tag-sp">ad</span>' if sponsored else ""
        return (f'<a class="link-btn" href="{href}"{rel}><b>{title}{tag}</b>'
                f'<span>{meta} &rarr;</span></a>')

    guides = "".join([
        row("china/index.html", "China prep: the full setup", "9 guides"),
        row("china/visa.html", "Visa and entry", "who gets in"),
        row("china/money.html", "Payments with a foreign card", "Alipay &amp; WeChat"),
        row("china/data.html", "Mobile data and eSIM", "get online"),
        row("china/transport.html", "Trains, metro and taxis", "how to move"),
        row("china/itineraries.html", "7 / 10 / 14-day routes", "pick one"),
    ])
    book = "".join([
        row(AFF["trip_hotel"], "Hotels that accept foreign passports", "Trip.com", True),
        row(AFF["trip"], "High-speed rail tickets in English", "Trip.com", True),
        row(AFF["klook"], "Attraction tickets and day tours", "Klook", True),
    ])
    online = "".join([
        row(AFF["airalo"], "China eSIM plans", "Airalo", True),
        row(AFF["nomad"], "China data plans", "Nomad", True),
        row(AFF["insurance"], "Travel insurance with medical cover", "compare", True),
    ])
    body = f"""
<div class="page-head"><div class="wrap">
<div class="crumbs"><a href="index.html">Home</a> &rsaquo; Links</div>
<h1>Every link, in one place</h1>
<p class="page-lede">This is the page I put in video descriptions and social bios. Free guides first, then the booking and connectivity services I actually use on the road.</p>
<div class="meta-line"><span>Updated {SITE['updated']}</span><span>Affiliate links are marked</span></div>
</div></div>

<section class="sec"><div class="wrap" style="max-width:720px">
<h2 class="mt0">Free guides</h2>
<div class="link-hub">{guides}</div>

<h2>Book and pay <span class="h-sub">affiliate</span></h2>
<div class="link-hub">{book}</div>

<h2>Stay online and covered <span class="h-sub">affiliate</span></h2>
<div class="link-hub">{online}</div>

<h2>Elsewhere</h2>
<div class="link-hub">
<a class="link-btn" href="{SITE['youtube']}" target="_blank" rel="noopener"><b>YouTube channel</b><span>videos &rarr;</span></a>
<a class="link-btn" href="contact.html"><b>Email me</b><span>{SITE['email']} &rarr;</span></a>
<a class="link-btn" href="about.html"><b>How this site earns</b><span>disclosure &rarr;</span></a>
</div>

<p class="disclosure" style="max-width:60ch">Links marked <em>ad</em> are affiliate links: if you book through one I may earn a commission at no extra cost to you. They never change what gets recommended &mdash; the guides are free either way.</p>
</div></section>
"""
    return body


# ----------------------------------------------------------------------------
# ABOUT / CONTACT / LEGAL
# ----------------------------------------------------------------------------
def about_body():
    body = f"""
<h2 id="what">What this site is</h2>
<p>I'm fanslee. I travel with one bag, sleep in cheap rooms, take the slow bus when it saves a night's fare, and keep a notebook of what actually worked. This site is that notebook, cleaned up and dated.</p>
<p>It started with China, because that's where the gap was widest: the rules are clear enough in Chinese and almost unusable in English, and half the English advice online is three policies out of date. So the China zone is complete &mdash; nine guides covering entry, booking, money, data, trains, routes, places and etiquette.</p>
<p>Other countries follow the same rule: published only when a zone is finished, never padded out to look bigger.</p>

<h2 id="voice">How I travel</h2>
<ul>
<li><strong>Cheap, not grim.</strong> A &yen;200 room with a private bathroom and a metro stop beats a &yen;900 hotel with a view of a car park.</li>
<li><strong>Early, not rushed.</strong> First entry slot at the pandas, first train after rush hour, last hour at the museum.</li>
<li><strong>Cash and cards both.</strong> Never rely on one payment method in a country that has moved on from both.</li>
<li><strong>Read the primary source.</strong> Immigration offices, operator fare tables and platform help pages &mdash; then write down what they say, with a date.</li>
</ul>

<h2 id="money">How the site earns</h2>
<p>Two disclosed streams, both compliant and neither of them hidden:</p>
<ul>
<li><strong>Display advertising</strong> through Google AdSense. Ads are labelled and never sit inside a set of instructions.</li>
<li><strong>Affiliate links</strong> to booking and connectivity services &mdash; hotels, trains, eSIMs, insurance. If you book through one I may earn a commission, at no extra cost to you.</li>
</ul>
<p>Commission never decides what gets recommended. If something is a waste of money for a backpacker, it isn't on the page. I don't run paid placements, sponsored posts, link-insertion scripts or code that rewrites outbound links.</p>

<h2 id="standards">Editorial standards</h2>
<ul>
<li>Prices are indicative and carry the month they were checked; operator pages are linked so you can see the current number.</li>
<li>Rules that move often &mdash; visas, payment limits, eSIM policies &mdash; are described with the date of the last check.</li>
<li>Corrections are made on the page and noted, not quietly deleted.</li>
<li>I'm not a visa agent, a travel agency or a lawyer, and I can't advise on individual cases.</li>
</ul>

<h2 id="photos">Photography</h2>
<p>Visuals are either original editorial images made for this site, or photographs from Wikimedia Commons used under the licence stated on the original file page. They show real places for orientation; they are not advertising for any business shown.</p>

<h2 id="contact">Corrections</h2>
<p>Spotted something out of date, or a link that died? Use the <a href="contact.html">contact page</a>. A correction with a source link gets fixed fastest.</p>
"""
    aside = f'<aside class="aside"><div class="aside-box"><h5>On this page</h5><ol><li><a href="#what">What this is</a></li><li><a href="#voice">How I travel</a></li><li><a href="#money">How it earns</a></li><li><a href="#standards">Editorial standards</a></li><li><a href="#photos">Photography</a></li><li><a href="#contact">Corrections</a></li></ol></div></aside>'
    return page_head_html(
        [("Home", "index.html"), ("About", None)],
        "About: a backpacker's notebook, not a brochure",
        "Who writes this, how the guides are checked, and the two disclosed ways the site earns money.",
        "4 min"
    ) + article(body, aside) + next_cards(
        [("contact.html", "Feedback", "Send a correction"),
         ("privacy.html", "Legal", "Privacy and cookies")])


def contact_body():
    body = f"""
<h2 id="email">Email</h2>
<p>Write to <strong>{SITE['email']}</strong> (plain text, no forms &mdash; we read everything, and we do not add you to a list).</p>

<h2 id="fastest">What gets a fast answer</h2>
<ul>
<li><strong>Corrections</strong> &mdash; the page, the sentence, and the official source that contradicts it.</li>
<li><strong>Dead or changed links</strong> &mdash; the page and the link.</li>
<li><strong>Accessibility issues</strong> &mdash; device, browser, and what went wrong.</li>
</ul>

<h2 id="not">What we cannot help with</h2>
<ul>
<li>Individual visa cases, appeals or invitations. Ask the embassy or an accredited agency.</li>
<li>Booking problems &mdash; contact the hotel, airline or platform directly; they can actually change your reservation.</li>
<li>Requests to publish sponsored posts, paid links or third-party scripts. The answer is no.</li>
</ul>
<p class="small">Typical reply time is two to three working days.</p>
"""
    aside = f'<aside class="aside"><div class="aside-box"><h5>On this page</h5><ol><li><a href="#email">Email</a></li><li><a href="#fastest">Fast answers</a></li><li><a href="#not">What we cannot do</a></li></ol></div></aside>'
    return page_head_html(
        [("China", "index.html"), ("Contact", None)],
        "Contact",
        "Corrections, broken links and accessibility reports get a reply. Visa cases and sponsored posts do not.",
        "1 min"
    ) + article(body, aside)


def privacy_body():
    body = f"""
<p>This policy explains what data this site collects and who processes it. Last updated {SITE['updated']}.</p>

<h2 id="collect">What we collect</h2>
<ul>
<li><strong>No accounts.</strong> There is no login, no newsletter and no comment system.</li>
<li><strong>Server logs</strong> kept by our host (GitHub Pages) may include IP address, user agent and requested page for security and abuse purposes.</li>
<li><strong>Emails</strong> you send us are kept only as long as needed to answer.</li>
</ul>

<h2 id="ads">Advertising and cookies</h2>
<p>We use Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this and other websites.</p>
<ul>
<li>Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and other sites on the internet.</li>
<li>You can opt out of personalised advertising at <a href="https://adssettings.google.com" rel="nofollow noopener" target="_blank">Google Ads Settings</a>.</li>
<li>You can opt out of third-party vendor cookies at <a href="https://www.aboutads.info/choices/" rel="nofollow noopener" target="_blank">aboutads.info</a>.</li>
<li>For visitors in the EEA, UK and Switzerland, a consent message is shown before personalised ads are served.</li>
</ul>

<h2 id="aff">Affiliate links</h2>
<p>Some outbound links are affiliate links. When you click one, the partner may set a cookie so that a later booking is attributed to us. These cookies are set by the partner, not by us, and expire according to the partner's own policy. Affiliate partners include travel booking platforms, eSIM providers and insurance comparison services.</p>

<h2 id="analytics">Analytics</h2>
<p>This site does not run a third-party analytics tracker. Aggregate traffic figures come from the hosting provider and AdSense reporting, both of which are anonymised or aggregated.</p>

<h2 id="rights">Your rights</h2>
<p>Depending on where you live, you may have rights to access, correct or delete personal data, and to object to processing. Because we hold almost no personal data, most requests are best directed to Google for advertising data. For anything else, write to {SITE['email']}.</p>

<h2 id="children">Children</h2>
<p>The site is written for a general audience and is not directed at children under 13. We do not knowingly collect data from children.</p>

<h2 id="changes">Changes</h2>
<p>Material changes to this policy will be reflected in the date at the top of this page.</p>
"""
    return page_head_html([("Start here", "index.html"), ("Privacy", None)],
                          "Privacy policy", "What this site collects, how Google AdSense cookies work, and how affiliate links are attributed.", "4 min") \
        + f'<div class="wrap"><div class="article"><div class="article-body">{body}</div></div></div>'


def terms_body():
    body = f"""
<p>By using this site you agree to these terms. Last updated {SITE['updated']}.</p>

<h2 id="info">Information, not advice</h2>
<p>Content is provided for general information. It is not legal, immigration, financial or medical advice, and it is not a substitute for the official rules of the country you are travelling to or from. Visa, payment and transport rules change; always confirm with the official source.</p>

<h2 id="accuracy">Accuracy</h2>
<p>We check prices and rules against operator pages before publishing and mark the month of the last review. Even so, errors happen. The site is provided "as is", without warranties of any kind.</p>

<h2 id="affiliate">Affiliate disclosure</h2>
<p>Some links are affiliate links, marked with <code>rel="sponsored"</code>. We may earn a commission on bookings made through them, at no additional cost to you. This never determines what we recommend.</p>

<h2 id="liability">Limitation of liability</h2>
<p>To the extent permitted by law, we are not liable for losses arising from use of this site, including missed transport, refused entry, booking errors or reliance on outdated information.</p>

<h2 id="external">External links</h2>
<p>We link to third-party sites we do not control. Their terms and privacy policies apply once you leave this site.</p>

<h2 id="ip">Intellectual property</h2>
<p>Text on this site is ours. Photographs are used under the licences credited in the image files' metadata where applicable. You may quote short excerpts with a link back; do not republish whole pages.</p>

<h2 id="changes">Changes</h2>
<p>We may update these terms. The date above reflects the current version.</p>
"""
    return page_head_html([("Start here", "index.html"), ("Terms", None)],
                          "Terms of use", "Information not advice, affiliate disclosure, accuracy and liability.", "3 min") \
        + f'<div class="wrap"><div class="article"><div class="article-body">{body}</div></div></div>'


# ----------------------------------------------------------------------------
# Build
# ----------------------------------------------------------------------------
PAGES = [
    ("index.html", "fanslee — backpacker field notes",
     "Slow, cheap travel guides with dates on them. China is the first finished zone: entry rules, booking, payments, eSIM, rail and routes.",
     home_body, "guilin.jpg"),
    ("china/index.html", "China travel prep — fanslee",
     "Visa, flights, hotels, payments, eSIM and trains: the full first-trip setup for visiting China, in the order you should do it.",
     index_body, "great-wall.jpg"),
    ("china/visa.html", "Visa and entry: who gets in without one — fanslee",
     "50 nationalities can stay 30 days visa-free, 57 can use the 240-hour transit rule. How to pick the right door into China.",
     visa_body, "great-wall.jpg"),
    ("china/booking.html", "Flights and hotels that accept foreign guests — fanslee",
     "Which airport, which month, and why a cheap hotel can refuse you at check-in in China.",
     booking_body, "shanghai.jpg"),
    ("china/money.html", "Payments in China with a foreign card — fanslee",
     "Link Alipay or WeChat Pay to a foreign card, learn the 200-yuan fee line, and know where cash still wins.",
     money_body, "pay-qr.jpg"),
    ("china/data.html", "Mobile data, eSIM and apps for China — fanslee",
     "Google and WhatsApp do not load on Chinese networks. A travel eSIM installed before you fly fixes it.",
     data_body, "phone-setup.jpg"),
    ("china/transport.html", "Trains, metro and taxis in China — fanslee",
     "High-speed rail, passport-as-ticket, metro QR codes and airport transfers worth paying for.",
     transport_body, "train.jpg"),
    ("china/itineraries.html", "7, 10 and 14-day China routes — fanslee",
     "Three cities in a week, four in ten days, five in two weeks, with real rail times.",
     itineraries_body, "guilin.jpg"),
    ("china/destinations.html", "Where to go in China: six places — fanslee",
     "Beijing, Shanghai, Guilin, Chengdu, Xi'an and Zhangjiajie: how long each deserves and the best months.",
     destinations_body, "chengdu.jpg"),
    ("china/safety.html", "Safety, scams and etiquette in China — fanslee",
     "The real risks are small: friendly scams, queues, toilets and a language barrier at the wrong moment.",
     safety_body, "temple.jpg"),
    ("links.html", "All links — fanslee", "Every link from the videos in one place: free China guides, booking, eSIM and insurance links.", links_body, None),
    ("about.html", "About — fanslee", "A backpacker's notebook: who writes this, how the guides are checked, and how the site earns.", about_body, None),
    ("contact.html", "Contact — fanslee", "Corrections, broken links and accessibility reports get a reply.", contact_body, None),
    ("privacy.html", "Privacy policy — fanslee", "What this site collects, Google AdSense cookies, and affiliate attribution.", privacy_body, None),
    ("terms.html", "Terms of use — fanslee", "Information not advice, affiliate disclosure, accuracy and liability.", terms_body, None),
]

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" fill="#17140f"/>
<path d="M14 44c8-4 12-12 18-18s10-8 18-10" stroke="#bf3f28" stroke-width="5" fill="none" stroke-linecap="round"/>
<circle cx="47" cy="45" r="5" fill="#f2e9cd"/>
</svg>"""

ADS_TXT = "google.com, pub-6287873141294419, DIRECT, f08c47fec0942fa0\n"

ROBOTS = f"""User-agent: *
Allow: /
Disallow: /old/
Disallow: /tools/

Sitemap: {SITE['base']}/sitemap.xml
"""


def main():
    for slug, title, desc, fn, hero in PAGES:
        body = fn()
        ld = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "fanslee",
            "url": SITE["base"] + "/",
            "description": SITE["tagline"],
        }
        html = build_page(slug, title, desc, body, hero=hero, jsonld=ld)
        target = ROOT / slug
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        print("built", slug, len(html), "bytes")

    (ROOT / "ads.txt").write_text(ADS_TXT, encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS, encoding="utf-8")

    urls = "".join(
        f'<url><loc>{SITE["base"]}/{slug}</loc><changefreq>monthly</changefreq>'
        f'<priority>{"1.0" if slug == "index.html" else "0.8"}</priority></url>'
        for slug, *_ in PAGES
    )
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    (ROOT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    print("built ads.txt, robots.txt, sitemap.xml, favicon")

if __name__ == "__main__":
    main()

