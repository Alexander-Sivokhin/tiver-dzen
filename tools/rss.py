# -*- coding: utf-8 -*-
"""RSS-лента для Дзена из site/articles.json.

Отложенная публикация без сервера: в ленту попадают только статьи, у которых
published_at <= сейчас (UTC). Пересобирай ленту по расписанию (GitHub Actions каждые
30 минут — см. templates/rss-workflow.yml) и отдавай site/rss.xml с любого статического
хостинга (GitHub Pages подходит). Дзен сам опрашивает RSS и забирает новое.

Формат — Дзен-совместимый RSS 2.0 с content:encoded и enclosure для обложки.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s.stdout, "reconfigure") else None
import html
import json
import os
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dotenv  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "site" / "articles.json"
OUT = ROOT / "site" / "rss.xml"


def build_rss():
    arts = json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else []
    now = datetime.now(timezone.utc)
    live = [a for a in arts if datetime.fromisoformat(a["published_at"]) <= now]
    live.sort(key=lambda a: a["published_at"], reverse=True)

    site = os.environ.get("SITE_URL", "https://example.com")
    title = os.environ.get("CHANNEL_TITLE", "Блог")
    desc = os.environ.get("CHANNEL_DESCRIPTION", "")
    items = []
    for a in live:
        link = f"{site.rstrip('/')}/articles/{a['slug']}"
        # Дзен: обязательна одна рубрика сайта (первый тег); blogs_only — публикация только в канале,
        # без этого тега материал уходит в «Новости» (news_only) и в канале не появляется.
        tags = a.get("tags", [])
        cats = f"<category>{html.escape(tags[0])}</category>" if tags else ""
        items.append(f"""
  <item>
    <title>{html.escape(a['title'])}</title>
    <link>{link}</link>
    <guid isPermaLink="false">{a['slug']}</guid>
    <pubDate>{format_datetime(datetime.fromisoformat(a['published_at']))}</pubDate>
    <description>{html.escape(a['summary'])}</description>
    {cats}
    <contentType>blogs_only</contentType>
    <enclosure url="{a['cover_url']}" type="image/jpeg"/>
    <content:encoded><![CDATA[<figure><img src="{a['cover_url']}"/></figure>{a['content_html']}]]></content:encoded>
  </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
  <title>{html.escape(title)}</title>
  <link>{site}</link>
  <description>{html.escape(desc)}</description>
  <language>ru</language>
  <lastBuildDate>{format_datetime(now)}</lastBuildDate>{''.join(items)}
</channel>
</rss>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(xml, encoding="utf-8")
    print(f"rss.xml: {len(live)} статей в ленте, {len(arts) - len(live)} ждут своего времени")


if __name__ == "__main__":
    build_rss()
