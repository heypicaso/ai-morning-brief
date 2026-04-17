#!/usr/bin/env python3
"""
AI Morning Brief — Fetches top 10 AI headlines + top 10 AI Art headlines
and generates a clean tabbed HTML dashboard.
Runs daily at 8:00 AM PST via LaunchAgent.
"""

import urllib.request
import xml.etree.ElementTree as ET
import html
import re
import os
import json
import base64
from datetime import datetime

OUTPUT_DIR = os.path.expanduser("~/Projects/ai-news-brief")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "index.html")

def fetch_rss(url):
    """Fetch and parse an RSS feed."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return ET.fromstring(resp.read())

def clean_html(text):
    """Strip HTML tags and decode entities."""
    text = re.sub(r'<[^>]+>', '', text or '')
    return html.unescape(text).strip()

def fetch_from_feeds(feeds, keywords=None):
    """Gather articles from RSS feeds, optionally filtering by keywords."""
    articles = []
    seen_titles = set()

    for feed_url, source_name in feeds:
        try:
            root = fetch_rss(feed_url)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}

            items = root.findall('.//item')
            if not items:
                items = root.findall('.//atom:entry', ns)

            for item in items:
                title = item.findtext('title') or ''
                link = item.findtext('link') or ''
                desc = item.findtext('description') or ''
                pub_date = item.findtext('pubDate') or ''

                if not title:
                    title = item.findtext('atom:title', '', ns)
                if not link:
                    link_el = item.find('atom:link', ns)
                    link = link_el.get('href', '') if link_el is not None else ''
                if not desc:
                    desc = item.findtext('atom:summary', '', ns) or item.findtext('atom:content', '', ns) or ''
                if not pub_date:
                    pub_date = item.findtext('atom:updated', '', ns) or item.findtext('atom:published', '', ns) or ''

                title = clean_html(title)
                desc = clean_html(desc)

                if keywords:
                    is_relevant = source_name == "Google News" or any(
                        kw in (title + ' ' + desc).lower() for kw in keywords
                    )
                else:
                    is_relevant = True

                if title and link and is_relevant:
                    title_key = title.lower()[:60]
                    if title_key not in seen_titles:
                        seen_titles.add(title_key)
                        actual_source = source_name
                        if source_name == "Google News" and " - " in title:
                            parts = title.rsplit(" - ", 1)
                            title = parts[0]
                            actual_source = parts[1]

                        articles.append({
                            "title": title,
                            "link": link,
                            "description": desc[:200] + ('...' if len(desc) > 200 else ''),
                            "source": actual_source,
                            "date": pub_date,
                        })
        except Exception as e:
            print(f"  Warning: Could not fetch {source_name}: {e}")

    return articles[:10]


def get_articles():
    """Gather top AI articles."""
    feeds = [
        ("https://news.google.com/rss/search?q=artificial+intelligence+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://techcrunch.com/category/artificial-intelligence/feed/", "TechCrunch"),
        ("https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "The Verge"),
        ("https://feeds.arstechnica.com/arstechnica/technology-lab", "Ars Technica"),
    ]
    keywords = ['ai ', 'a.i.', 'artificial intelligence', 'machine learning', 'llm',
                'chatgpt', 'openai', 'anthropic', 'claude', 'gemini', 'gpt',
                'neural', 'deep learning', 'generative', 'copilot', 'model']
    return fetch_from_feeds(feeds, keywords)


def get_art_articles():
    """Gather top AI Art / Generative Art articles."""
    feeds = [
        ("https://news.google.com/rss/search?q=AI+art+generative+art+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://news.google.com/rss/search?q=midjourney+OR+stable+diffusion+OR+dall-e+OR+imagen+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://news.google.com/rss/search?q=AI+image+generation+OR+AI+illustration+OR+AI+creative+tools+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://techcrunch.com/category/artificial-intelligence/feed/", "TechCrunch"),
    ]
    keywords = ['ai art', 'generative art', 'midjourney', 'stable diffusion', 'dall-e', 'dalle',
                'imagen', 'flux', 'comfyui', 'automatic1111', 'sd ', 'text-to-image',
                'text to image', 'image generat', 'ai image', 'ai illustrat', 'ai design',
                'creative ai', 'ai photo', 'diffusion model', 'controlnet', 'lora',
                'ai video', 'runway', 'pika', 'sora', 'kling', 'gen-3', 'firefly',
                'adobe ai', 'canva ai', 'ai animation', 'scenario', 'leonardo ai']
    return fetch_from_feeds(feeds, keywords)


def get_tools_articles():
    """Gather top New AI Tools for creative workflows."""
    feeds = [
        ("https://news.google.com/rss/search?q=new+AI+tool+creative+OR+design+OR+artist+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://news.google.com/rss/search?q=AI+plugin+OR+AI+app+launch+creative+workflow+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://news.google.com/rss/search?q=new+AI+tool+3D+OR+animation+OR+illustration+OR+video+editing+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://news.google.com/rss/search?q=AI+tool+photoshop+OR+blender+OR+figma+OR+after+effects+when:1d&hl=en-US&gl=US&ceid=US:en", "Google News"),
        ("https://techcrunch.com/category/artificial-intelligence/feed/", "TechCrunch"),
    ]
    keywords = ['new tool', 'new ai', 'launches', 'launched', 'release', 'announce',
                'plugin', 'addon', 'add-on', 'extension', 'app launch', 'now available',
                'creative tool', 'design tool', 'ai tool', 'workflow', 'productivity',
                'photoshop', 'blender', 'figma', 'after effects', 'premiere', 'davinci',
                'cinema 4d', 'unity', 'unreal', 'procreate', 'illustrator', 'canva',
                'notion ai', 'ai assistant', 'ai feature', 'ai update', 'beta',
                'text to 3d', 'text to video', 'ai editing', 'ai compositing',
                'ai upscal', 'ai remov', 'ai generat', 'ai automat', 'creative ai',
                'ai music', 'ai audio', 'ai voice', 'ai writing']
    return fetch_from_feeds(feeds, keywords)


def generate_favicon():
    """Generate an SVG favicon."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#2563eb"/>
      <stop offset="100%" style="stop-color:#7c3aed"/>
    </linearGradient>
  </defs>
  <rect width="32" height="32" rx="8" fill="url(#g)"/>
  <text x="16" y="22" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="16" fill="white">ai</text>
  <circle cx="6" cy="6" r="2" fill="rgba(255,255,255,0.4)"/>
  <circle cx="26" cy="6" r="1.5" fill="rgba(255,255,255,0.3)"/>
  <circle cx="26" cy="26" r="2" fill="rgba(255,255,255,0.4)"/>
  <line x1="6" y1="6" x2="12" y2="12" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>
  <line x1="26" y1="6" x2="20" y2="12" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>
  <line x1="26" y1="26" x2="20" y2="20" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>
</svg>"""


def generate_html(articles, art_articles, tools_articles):
    """Generate a full-width two-column tabbed HTML dashboard."""
    now = datetime.now()
    date_str = now.strftime("%A, %B %d, %Y")
    time_str = now.strftime("%I:%M %p PST")

    favicon_svg = generate_favicon()
    favicon_b64 = base64.b64encode(favicon_svg.encode()).decode()

    def render_columns(arts):
        mid = (len(arts) + 1) // 2
        col1 = arts[:mid]
        col2 = arts[mid:]

        def render_cards(items, start_num):
            cards = ""
            for i, a in enumerate(items, start_num):
                cards += f"""
                <a href="{a['link']}" target="_blank" class="card">
                    <div class="card-rank">{i:02d}</div>
                    <div class="card-body">
                        <h2>{a['title']}</h2>
                        <p class="desc">{a['description']}</p>
                        <div class="meta">
                            <span class="source">{a['source']}</span>
                        </div>
                    </div>
                    <div class="card-arrow">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M7 17L17 7M17 7H7M17 7V17"/>
                        </svg>
                    </div>
                </a>"""
            return cards

        c1 = render_cards(col1, 1)
        c2 = render_cards(col2, mid + 1)
        return c1, c2

    ai_col1, ai_col2 = render_columns(articles)
    art_col1, art_col2 = render_columns(art_articles)
    tools_col1, tools_col2 = render_columns(tools_articles)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Morning Brief — {date_str}</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{favicon_b64}">
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}

    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background: #f8f7f4;
        color: #1a1a1a;
        min-height: 100vh;
        -webkit-font-smoothing: antialiased;
    }}

    .container {{
        max-width: 1400px;
        margin: 0 auto;
        padding: 48px 48px 64px;
    }}

    /* Header */
    .header {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        margin-bottom: 0;
        padding-bottom: 24px;
        border-bottom: 2px solid #111;
    }}

    .header-left {{
        display: flex;
        align-items: baseline;
        gap: 24px;
    }}

    .header-label {{
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        color: #fff;
        background: #111;
        padding: 4px 10px;
        border-radius: 3px;
        position: relative;
        top: -2px;
    }}

    .header h1 {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 36px;
        font-weight: 700;
        line-height: 1;
        color: #111;
    }}

    .header-date {{
        font-size: 14px;
        color: #888;
        font-weight: 400;
        white-space: nowrap;
    }}

    .header-date span {{
        color: #555;
        font-weight: 500;
    }}

    /* Tabs */
    .tabs {{
        display: flex;
        gap: 0;
        margin-top: 0;
        margin-bottom: 32px;
        border-bottom: 1px solid #e0ddd8;
    }}

    .tab {{
        padding: 14px 28px;
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        color: #999;
        cursor: pointer;
        border-bottom: 2px solid transparent;
        margin-bottom: -1px;
        transition: all 0.2s ease;
        user-select: none;
    }}

    .tab:hover {{
        color: #555;
    }}

    .tab.active {{
        color: #111;
        border-bottom-color: #111;
    }}

    .tab .tab-count {{
        font-size: 11px;
        font-weight: 500;
        color: #bbb;
        margin-left: 6px;
    }}

    .tab.active .tab-count {{
        color: #888;
    }}

    /* Tab content */
    .tab-content {{
        display: none;
    }}

    .tab-content.active {{
        display: block;
    }}

    /* Two-column layout */
    .columns {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0 56px;
    }}

    .column {{
        min-width: 0;
    }}

    .column:first-child {{
        border-right: 1px solid #e0ddd8;
        padding-right: 56px;
    }}

    /* Cards */
    .card {{
        display: flex;
        align-items: flex-start;
        gap: 16px;
        padding: 20px 0;
        border-bottom: 1px solid #ebe9e4;
        text-decoration: none;
        color: inherit;
        transition: all 0.2s ease;
    }}

    .column .card:first-child {{
        padding-top: 0;
    }}

    .column .card:last-child {{
        border-bottom: none;
    }}

    .card:hover {{
        padding-left: 6px;
    }}

    .card:hover h2 {{
        color: #2563eb;
    }}

    .card:hover .card-arrow {{
        opacity: 1;
        transform: translateX(0);
    }}

    .card-rank {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 28px;
        font-weight: 700;
        color: #e0ddd8;
        min-width: 40px;
        padding-top: 0;
        line-height: 1;
    }}

    .card-body {{
        flex: 1;
    }}

    .card-body h2 {{
        font-size: 19px;
        font-weight: 600;
        line-height: 1.4;
        margin-bottom: 6px;
        transition: color 0.2s;
        color: #1a1a1a;
    }}

    .card-body .desc {{
        font-size: 13px;
        line-height: 1.5;
        color: #777;
        margin-bottom: 8px;
    }}

    .meta {{
        display: flex;
        align-items: center;
        gap: 12px;
    }}

    .source {{
        font-size: 11px;
        font-weight: 600;
        color: #aaa;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }}

    .card-arrow {{
        color: #ccc;
        opacity: 0;
        transform: translateX(-4px);
        transition: all 0.2s ease;
        padding-top: 2px;
        flex-shrink: 0;
    }}

    /* Footer */
    .footer {{
        margin-top: 40px;
        padding-top: 20px;
        border-top: 1px solid #e0ddd8;
        display: flex;
        justify-content: space-between;
        font-size: 11px;
        color: #bbb;
    }}

    .footer span {{
        color: #999;
    }}

    /* Responsive */
    @media (max-width: 900px) {{
        .container {{ padding: 28px 20px 40px; }}
        .header {{ flex-direction: column; gap: 8px; }}
        .header-left {{ gap: 12px; }}
        .header h1 {{ font-size: 28px; }}
        .columns {{ grid-template-columns: 1fr; gap: 0; }}
        .column:first-child {{ border-right: none; padding-right: 0; }}
        .tab {{ padding: 12px 18px; font-size: 12px; }}
    }}
</style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-left">
                <span class="header-label">Daily Intelligence</span>
                <h1>Hi Caso, here is your AI Morning Brief</h1>
            </div>
            <div class="header-date">{date_str} &middot; <span>{time_str}</span></div>
        </div>

        <div class="tabs">
            <div class="tab active" onclick="switchTab('general')">
                AI News <span class="tab-count">{len(articles)}</span>
            </div>
            <div class="tab" onclick="switchTab('art')">
                AI Art &amp; Gen <span class="tab-count">{len(art_articles)}</span>
            </div>
            <div class="tab" onclick="switchTab('tools')">
                New AI Tools <span class="tab-count">{len(tools_articles)}</span>
            </div>
        </div>

        <div id="tab-general" class="tab-content active">
            <div class="columns">
                <div class="column">{ai_col1}</div>
                <div class="column">{ai_col2}</div>
            </div>
        </div>

        <div id="tab-art" class="tab-content">
            <div class="columns">
                <div class="column">{art_col1}</div>
                <div class="column">{art_col2}</div>
            </div>
        </div>

        <div id="tab-tools" class="tab-content">
            <div class="columns">
                <div class="column">{tools_col1}</div>
                <div class="column">{tools_col2}</div>
            </div>
        </div>

        <div class="footer">
            <div>Curated automatically</div>
            <div><span>Google News &middot; TechCrunch &middot; The Verge &middot; Ars Technica</span></div>
        </div>
    </div>

    <script>
        function switchTab(tab) {{
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            const tabs = document.querySelectorAll('.tab');
            if (tab === 'general') {{
                tabs[0].classList.add('active');
                document.getElementById('tab-general').classList.add('active');
            }} else if (tab === 'art') {{
                tabs[1].classList.add('active');
                document.getElementById('tab-art').classList.add('active');
            }} else if (tab === 'tools') {{
                tabs[2].classList.add('active');
                document.getElementById('tab-tools').classList.add('active');
            }}
        }}
    </script>
</body>
</html>"""


if __name__ == "__main__":
    print(f"AI Morning Brief — {datetime.now().strftime('%Y-%m-%d %I:%M %p')}")
    print("Fetching AI headlines...")
    articles = get_articles()
    print(f"  Found {len(articles)} AI articles")

    print("Fetching AI Art headlines...")
    art_articles = get_art_articles()
    print(f"  Found {len(art_articles)} AI Art articles")

    print("Fetching New AI Tools headlines...")
    tools_articles = get_tools_articles()
    print(f"  Found {len(tools_articles)} AI Tools articles")

    html_content = generate_html(articles, art_articles, tools_articles)
    with open(OUTPUT_FILE, "w") as f:
        f.write(html_content)
    print(f"Dashboard saved to {OUTPUT_FILE}")

    os.system(f'open "{OUTPUT_FILE}"')
    print("Opened in browser!")
