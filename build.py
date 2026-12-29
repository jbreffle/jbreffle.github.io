# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build static redirects and an Atom feed for the old GitHub Pages address."""

import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import Request, urlopen

SITE = "https://blog.jbreffle.workers.dev"
OLD_SITE = "https://jbreffle.github.io"
ATOM = "{http://www.w3.org/2005/Atom}"
POSTS = (
    "2023/02/08/twitter-lists",
    "2024/02/06/acx-2023-prediction-contest",
    "2024/02/11/monkeytype-analysis",
)
APPS = {
    "monkeytype-app": "monkeytype",
    "acx-app": "acx-prediction-contest",
    "nh-48-app": "nh-48",
    "mortality-curve-app": "mortality-curve",
}


def routes() -> dict[str, str]:
    pages = {
        "index.html": "/",
        "apps.html": "/apps/",
        "apps/index.html": "/apps/",
        "apps/mortality-curve/evidence/index.html": "/apps/mortality-curve/evidence/",
        "apps/mortality-curve/scenarios/index.html": "/apps/mortality-curve/scenarios/",
    }
    for page in ("about", "archive", *POSTS):
        pages[f"{page}.html"] = f"/{page}"
    for alias, app in APPS.items():
        pages[f"{alias}.html"] = pages[f"apps/{app}/index.html"] = f"/apps/{app}/"
    return pages


def redirect(path: str | None) -> str:
    # The fallback assigns pathname on a fixed origin, even for paths starting //.
    url = SITE + (path or "/")
    if path is None:
        hint = '<meta name="robots" content="noindex">'
        fallback = "destination.pathname = location.pathname;"
    else:
        hint = f'<link rel="canonical" href="{url}">'
        fallback = ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>This page has moved</title>
  {hint}
  <script>
    const destination = new URL("{url}");
    {fallback}
    destination.search = location.search;
    destination.hash = location.hash;
    location.replace(destination.href);
  </script>
  <noscript><meta http-equiv="refresh" content="0; url={url}"></noscript>
</head>
<body><p><a href="{url}">Continue to Jordan’s website</a></p></body>
</html>
"""


def legacy_feed(data: bytes) -> bytes:
    """Keep subscriber IDs stable while links and content point to the live site."""
    root = ET.fromstring(data)
    entries = root.findall(f"{ATOM}entry")
    feed_id = root.find(f"{ATOM}id")
    self_link = root.find(f"{ATOM}link[@rel='self']")
    if (
        root.tag != f"{ATOM}feed"
        or not entries
        or feed_id is None
        or feed_id.text != SITE + "/feed.xml"
        or self_link is None
        or self_link.get("href") != feed_id.text
    ):
        raise ValueError("Expected the live site's nonempty Atom feed")
    feed_id.text = OLD_SITE + "/feed.xml"
    self_link.set("href", feed_id.text)
    for entry in entries:
        link = entry.find(f"{ATOM}link[@rel='alternate']")
        uid = entry.find(f"{ATOM}id")
        if (
            link is None
            or not link.get("href", "").startswith(SITE + "/")
            or uid is None
            or not (uid.text or "").startswith(SITE + "/")
        ):
            raise ValueError("Unexpected post link or identifier")
        uid.text = OLD_SITE + (uid.text or "").removeprefix(SITE)
    ET.register_namespace("", ATOM[1:-1])
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build(output: Path, feed: bytes) -> None:
    atom = legacy_feed(feed)
    for name, path in routes().items():
        file = output / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(redirect(path), encoding="utf-8")
    (output / "404.html").write_text(redirect(None), encoding="utf-8")
    (output / "feed.xml").write_bytes(atom)


if __name__ == "__main__":
    source = SITE + "/feed.xml"
    request = Request(
        source,
        headers={
            "User-Agent": "jbreffle-feed-mirror/1.0 (+https://github.com/jbreffle/jbreffle.github.io)",
            "Accept": "application/atom+xml, application/xml",
        },
    )
    with urlopen(request, timeout=30) as response:
        data = response.read(5_000_001)
        if (
            response.geturl() != source
            or response.status != 200
            or len(data) > 5_000_000
        ):
            raise ValueError("Unexpected feed response")
    build(Path("_site"), data)
