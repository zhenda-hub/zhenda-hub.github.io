"""Build legacy GitHub Pages links from the frozen gh-pages tree, never from drafts."""
from pathlib import Path
from subprocess import check_output
from urllib.parse import quote

base = "https://zhenda-hub.pages.dev/"
paths = check_output(["git", "ls-tree", "-rz", "--name-only", "origin/gh-pages"]).decode().split("\0")
assert "index.html" in paths and "index.xml" in paths
for path in paths:
    if not path.endswith(("index.html", "index.xml")):
        continue
    out = Path("_redirects") / path
    out.parent.mkdir(parents=True, exist_ok=True)
    url = base + quote(path.removesuffix("index.html"))
    if path.endswith(".xml"):
        # RSS readers do not run JavaScript. Publish a final subscription notice.
        page = f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
<channel><title>星图与尘埃 · 订阅地址已更新</title><link>{base}</link>
<description>请更新订阅地址</description><itunes:new-feed-url>{url}</itunes:new-feed-url>
<item><title>请改用新订阅地址</title><link>{url}</link>
<description>本站已迁移，请订阅 {url}</description></item></channel></rss>
"""
    else:
        page = f"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>网站已迁移</title>
<link rel="canonical" href="{url}">
<script>location.replace("{url}" + location.search + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url={url}"></noscript>
<p>网站已迁移，<a href="{url}">前往新地址</a>。</p>
</html>
"""
    out.write_text(page, encoding="utf-8")

# Never redirect unknown project paths such as /fitness/ or closed Pages sites.
Path("_redirects/404.html").write_text(
    '<!doctype html><meta charset="utf-8"><title>404</title><p>页面不存在。</p>', encoding="utf-8"
)
