"""
src/scraper.py  —  WEBSITE SCRAPER
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


def scrape_website(url: str) -> dict | None:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    print(f"\n🌐 [SCRAPER] Fetching: {url}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Could not fetch URL: {e}")
        return None

    html = resp.text
    soup = BeautifulSoup(html, "html.parser")

    def get_meta(name, attr="name"):
        tag = soup.find("meta", attrs={attr: lambda x: x and x.lower() == name})
        return tag.get("content", "NOT FOUND").strip() if tag else "NOT FOUND"

    def get_og(prop):
        tag = soup.find("meta", property=f"og:{prop}")
        return tag.get("content", "NOT FOUND") if tag else "NOT FOUND"

    def get_twitter(name):
        tag = soup.find("meta", attrs={"name": f"twitter:{name}"})
        return tag.get("content", "NOT FOUND") if tag else "NOT FOUND"

    title = (soup.title.string or "").strip() if soup.title else "NOT FOUND"

    can_tag = soup.find("link", attrs={"rel": lambda x: x and "canonical" in x})
    canonical = can_tag.get("href", "NOT FOUND").strip() if can_tag else "NOT FOUND"

    headings = {
        lvl: [h.get_text(strip=True) for h in soup.find_all(lvl)]
        for lvl in ("h1", "h2", "h3", "h4")
    }

    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    body_text = " ".join(soup.get_text(separator=" ", strip=True).split())[:4000]

    all_imgs = soup.find_all("img")
    imgs_missing_alt = [
        img.get("src", "no-src")
        for img in all_imgs
        if not img.get("alt", "").strip()
    ]

    domain = urlparse(url).netloc
    internal, external = set(), set()
    empty_anchors = 0

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("mailto:", "tel:", "javascript:")):
            continue
        if href == "#" or href.startswith("#"):
            empty_anchors += 1
            continue
        full = urljoin(url, href)
        (internal if urlparse(full).netloc == domain else external).add(full)

    schema_tags = soup.find_all("script", attrs={"type": "application/ld+json"})

    html_tag = soup.find("html")
    lang = html_tag.get("lang", "NOT FOUND") if html_tag else "NOT FOUND"

    page_size_kb = round(len(html.encode("utf-8")) / 1024, 1)

    print(f"   ✅ Done  ({page_size_kb} KB)")

    return {
        "url":                      url,
        "is_https":                 url.startswith("https://"),
        "page_size_kb":             page_size_kb,
        "lang":                     lang,
        "title":                    title,
        "title_length":             len(title),
        "meta_description":         get_meta("description"),
        "meta_description_length":  len(get_meta("description")) if get_meta("description") != "NOT FOUND" else 0,
        "meta_keywords":            get_meta("keywords"),
        "robots_meta":              get_meta("robots"),
        "viewport_meta":            get_meta("viewport"),
        "canonical_url":            canonical,
        "og_title":                 get_og("title"),
        "og_description":           get_og("description"),
        "og_image":                 get_og("image"),
        "og_type":                  get_og("type"),
        "og_url":                   get_og("url"),
        "twitter_card":             get_twitter("card"),
        "twitter_title":            get_twitter("title"),
        "h1_tags":                  headings["h1"],
        "h2_tags":                  headings["h2"][:15],
        "h3_tags":                  headings["h3"][:15],
        "h4_tags":                  headings["h4"][:10],
        "total_images":             len(all_imgs),
        "images_missing_alt_count": len(imgs_missing_alt),
        "images_missing_alt_sample":imgs_missing_alt[:10],
        "internal_links_count":     len(internal),
        "external_links_count":     len(external),
        "empty_anchor_count":       empty_anchors,
        "has_schema":               len(schema_tags) > 0,
        "schema_count":             len(schema_tags),
        "body_text_sample":         body_text,
    }


def format_scraped_data(data: dict) -> str:
    return "\n".join([
        "── TECHNICAL ─────────────────────────────────────",
        f"URL:               {data['url']}",
        f"HTTPS:             {'Yes' if data['is_https'] else 'NO — HTTP only'}",
        f"Page Size:         {data['page_size_kb']} KB",
        f"HTML Lang attr:    {data['lang']}",
        "",
        "── TITLE & META ──────────────────────────────────",
        f"Title:             {data['title']}",
        f"Title Length:      {data['title_length']} characters",
        f"Meta Description:  {data['meta_description']}",
        f"Meta Desc Length:  {data['meta_description_length']} characters",
        f"Meta Keywords:     {data['meta_keywords']}",
        f"Robots Meta:       {data['robots_meta']}",
        f"Viewport Meta:     {data['viewport_meta']}",
        f"Canonical URL:     {data['canonical_url']}",
        "",
        "── OPEN GRAPH ────────────────────────────────────",
        f"OG Title:          {data['og_title']}",
        f"OG Description:    {data['og_description']}",
        f"OG Image:          {data['og_image']}",
        f"OG Type:           {data['og_type']}",
        f"OG URL:            {data['og_url']}",
        "",
        "── TWITTER CARD ──────────────────────────────────",
        f"Twitter Card:      {data['twitter_card']}",
        f"Twitter Title:     {data['twitter_title']}",
        "",
        "── HEADINGS ──────────────────────────────────────",
        f"H1 ({len(data['h1_tags'])}):  {data['h1_tags']}",
        f"H2 ({len(data['h2_tags'])}): {data['h2_tags']}",
        f"H3 ({len(data['h3_tags'])}): {data['h3_tags']}",
        "",
        "── IMAGES ────────────────────────────────────────",
        f"Total Images:              {data['total_images']}",
        f"Missing Alt Text:          {data['images_missing_alt_count']}",
        f"Missing Alt Sample:        {data['images_missing_alt_sample']}",
        "",
        "── LINKS ─────────────────────────────────────────",
        f"Internal Links:            {data['internal_links_count']}",
        f"External Links:            {data['external_links_count']}",
        f"Empty/# Anchors:           {data['empty_anchor_count']}",
        "",
        "── STRUCTURED DATA ───────────────────────────────",
        f"Schema.org blocks:         {data['schema_count'] if data['has_schema'] else 'None found'}",
        "",
        "── BODY TEXT SAMPLE (first 4000 chars) ───────────",
        data['body_text_sample'],
    ])