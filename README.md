# Old blog links

[Jordan’s blog and apps](https://blog.jbreffle.workers.dev/) are hosted on Cloudflare.
GitHub Pages keeps previous links working. Known pages have a canonical link,
a browser redirect that carries query strings and fragments, and a fallback
for visitors without JavaScript. Other paths use a custom 404 page.

Run `uv run build.py` to generate `_site/` from the redirects and the public
Atom feed. Only that directory goes to Pages. Existing feed subscribers
keep their original post IDs and get links to the live posts.

After publishing or editing a blog post, run **Actions → Publish redirects
and feed → Run workflow** on `main` to update the old feed. If the live
address changes, update `SITE` in `build.py` and the two independent
project redirects in Monkeytype and ACX.
