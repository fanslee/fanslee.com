# fanslee.com — build notes

A static travel-guide site: a backpacker's personal homepage at the root, the
China zone in `china/`, and a link hub at `links.html` for video descriptions.
No framework, no npm — plain HTML built by one Python script.

## Build

```powershell
python tools\build.py        # writes every .html, ads.txt, robots.txt, sitemap.xml
python tools\check.py        # broken local links, missing images, CJK leakage
python tools\optimize_images.py   # resize/recompress assets\images\*.jpg
```

`tools\shot.mjs` takes exact-width screenshots through the DevTools protocol
(plain `chrome --window-size` lies under Windows display scaling):

```powershell
node tools\shot.mjs "file:///D:/Work/D_Soft/Dev/fanslee.com/index.html" out.png 390 844 0
```

Deployment: `.github/workflows/static.yml` publishes the repo root to GitHub
Pages on a push to `main`. Build locally, check, commit — the push is yours to do.

## Adding a YouTube video

1. Copy the video id from the watch URL (`...watch?v=ABC123` → `ABC123`).
2. Open `tools/build.py`, find `VIDEOS`, and add an entry under the page slug:

```python
VIDEOS = {
    "index.html": [
        {"id": "ABC123", "title": "Crossing Beijing by metro", "note": "4 min"},
    ],
    "china/index.html": [],
    ...
}
```

3. Run `python tools\build.py`. The block appears above the footer (on the
   homepage it sits under the guide cards). Empty lists render nothing, so no
   blank boxes ever ship.

How it behaves: the thumbnail comes from `i.ytimg.com`, and the player
(`youtube-nocookie.com`) is only created after a click. That keeps the page
fast, avoids third-party cookies on load, and keeps AdSense happy.

To add the block on a page that is not in `VIDEOS` yet, add its slug (path
relative to the repo root, e.g. `"china/visa.html"`). The homepage is inserted
inline; every other page gets it appended automatically before the footer.

## Filling in the money bits

Everything sits near the top of `tools/build.py`:

- `SITE["youtube"]` — channel URL used by the header link, the "Open the
  channel" band and the footer.
- `AFF` — affiliate destinations. Replace the `YOUR_*` placeholders with your
  own tracking values. Keep the long, hand-built URLs (no short links, no
  third-party link-rewriting scripts). Affiliate anchors render with
  `rel="sponsored nofollow noopener"` automatically.
- `ADS` — AdSense publisher and the two existing ad slots. New ad units are not
  needed for new pages.

## Funnel: site ↔ YouTube

- Site → YouTube: header `YouTube` link, homepage band, footer link, `links.html`.
- YouTube → site: put **one** URL in every description — `https://fanslee.com/links`
  — and it lands on the link hub, where guides sit above the affiliate links.
  Add UTM tags so you can tell video traffic apart:

```
https://fanslee.com/links?utm_source=youtube&utm_medium=description&utm_campaign=china-prep
https://fanslee.com/china/?utm_source=youtube&utm_medium=description&utm_campaign=china-prep
```

Suggested description block:

```
Everything from this video, in one place → https://fanslee.com/links
Free China prep guide (visa, payments, eSIM, trains) → https://fanslee.com/china/
Chapters and prices are listed in the pinned comment.
```

## Content edits

Page copy lives in `tools/build.py` as one function per page (`home_body`,
`visa_body`, …). Edit the text there and rebuild — do not hand-edit the generated
`.html` files, they are overwritten. `assets/css/site.css` holds the whole design
system; images live in `assets/images/`.

Images: destination photos are either original editorial images or Wikimedia
Commons files used under their Creative Commons licences; proportional credit is
described in `about.html`. Keep newly added Commons images under the same rule.
