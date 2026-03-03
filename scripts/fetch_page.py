#!/usr/bin/env python3
"""
fetch_page.py — Lightweight page fetcher for marketing analysis.

Fetches a webpage and extracts clean text, metadata, and structural
information for AI-powered marketing analysis.

Usage:
    python3 scripts/fetch_page.py https://example.com
    python3 scripts/fetch_page.py https://example.com --format markdown
    python3 scripts/fetch_page.py https://example.com --extract all
    cat url.txt | python3 scripts/fetch_page.py --batch
"""

import sys
import json
import re
import argparse
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse, urljoin
from html.parser import HTMLParser
from datetime import datetime


# Tags to skip entirely (don't extract text from these)
SKIP_TAGS = {"script", "style", "noscript", "head", "nav", "footer",
             "aside", "iframe", "svg", "path", "canvas"}

# Block-level tags (add newlines around their content)
BLOCK_TAGS = {"p", "div", "section", "article", "main", "header",
              "h1", "h2", "h3", "h4", "h5", "h6", "li", "td", "th",
              "blockquote", "pre", "code"}


class TextExtractor(HTMLParser):
    """Extracts clean readable text from HTML."""

    def __init__(self):
        super().__init__()
        self._skip = 0
        self._current_tag = ""
        self.text_parts = []
        self.title = ""
        self._in_title = False
        self.meta = {}
        self.headings = []
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self._current_tag = tag

        if tag in SKIP_TAGS:
            self._skip += 1
            return

        if tag == "title":
            self._in_title = True

        if tag == "meta":
            name = attrs.get("name", attrs.get("property", ""))
            content = attrs.get("content", "")
            if name and content:
                self.meta[name] = content

        if tag in BLOCK_TAGS:
            self.text_parts.append("\n")

        if tag in ("h1", "h2", "h3", "h4"):
            level = int(tag[1])
            self._current_tag = f"h{level}"

        if tag == "a" and attrs.get("href"):
            self.links.append({
                "href": attrs["href"],
                "text": ""
            })

        if tag == "img":
            self.images.append({
                "src": attrs.get("src", ""),
                "alt": attrs.get("alt", ""),
                "title": attrs.get("title", "")
            })

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
            return
        if tag == "title":
            self._in_title = False
        if tag in BLOCK_TAGS:
            self.text_parts.append("\n")

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title += data
            return

        text = data.strip()
        if not text:
            return

        # Record headings
        if self._current_tag in ("h1", "h2", "h3", "h4"):
            level = int(self._current_tag[1])
            self.headings.append({
                "level": level,
                "text": text,
                "tag": self._current_tag
            })

        self.text_parts.append(text + " ")

    def get_clean_text(self) -> str:
        """Return cleaned extracted text."""
        raw = "".join(self.text_parts)
        # Collapse multiple whitespace/newlines
        text = re.sub(r' {2,}', ' ', raw)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()


def fetch(url: str, timeout: int = 15) -> tuple[str, dict]:
    """Fetch URL with appropriate headers."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "identity",  # Don't request compressed response
        "Cache-Control": "no-cache",
    }

    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            content_type = resp.headers.get("Content-Type", "text/html")

            # Detect encoding from Content-Type or use UTF-8
            encoding = "utf-8"
            if "charset=" in content_type:
                try:
                    encoding = content_type.split("charset=")[-1].split(";")[0].strip()
                except Exception:
                    encoding = "utf-8"

            html = raw.decode(encoding, errors="replace")
            info = {
                "final_url": resp.url,
                "status": resp.status,
                "content_type": content_type,
                "size_bytes": len(raw),
                "headers": {
                    "server": resp.headers.get("Server", ""),
                    "x_powered_by": resp.headers.get("X-Powered-By", ""),
                    "cache_control": resp.headers.get("Cache-Control", ""),
                }
            }
            return html, info

    except HTTPError as e:
        return "", {"error": f"HTTP {e.code}: {e.reason}", "status": e.code}
    except URLError as e:
        return "", {"error": f"Connection failed: {e.reason}", "status": 0}
    except Exception as e:
        return "", {"error": str(e), "status": 0}


def extract_to_markdown(html: str, url: str) -> str:
    """Convert HTML to a clean markdown-like text format."""
    parser = TextExtractor()
    parser.feed(html)

    parsed_url = urlparse(url)
    domain = parsed_url.netloc

    lines = []
    lines.append(f"# {parser.title.strip() or domain}")
    lines.append(f"> URL: {url}")
    lines.append(f"> Extracted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # Meta summary
    if parser.meta:
        lines.append("## Meta Information")
        important_meta = ["description", "keywords", "og:title", "og:description",
                          "twitter:title", "twitter:description"]
        for key in important_meta:
            if key in parser.meta:
                lines.append(f"**{key}:** {parser.meta[key]}")
        lines.append("")

    # Headings outline
    if parser.headings:
        lines.append("## Page Structure (Headings)")
        for h in parser.headings[:20]:
            indent = "  " * (h["level"] - 1)
            lines.append(f"{indent}{'#' * h['level']} {h['text']}")
        lines.append("")

    # Main content
    lines.append("## Page Content")
    lines.append(parser.get_clean_text()[:6000])  # Limit to 6000 chars
    lines.append("")

    # Links summary
    if parser.links:
        external_links = [l for l in parser.links
                          if l["href"].startswith("http")
                          and domain not in l["href"]]
        if external_links:
            lines.append("## External Links")
            for link in external_links[:10]:
                lines.append(f"- {link['href']}")
            lines.append("")

    return "\n".join(lines)


def extract_marketing_summary(html: str, url: str) -> dict:
    """Extract key marketing signals as structured data."""
    parser = TextExtractor()
    parser.feed(html)

    text = parser.get_clean_text()
    parsed_url = urlparse(url)

    # Check for common marketing elements in text
    def contains_any(text: str, keywords: list) -> bool:
        t = text.lower()
        return any(kw.lower() in t for kw in keywords)

    return {
        "url": url,
        "domain": parsed_url.netloc,
        "title": parser.title.strip(),
        "meta_description": parser.meta.get("description", ""),
        "og_title": parser.meta.get("og:title", ""),
        "og_description": parser.meta.get("og:description", ""),
        "headings": parser.headings[:15],
        "total_images": len(parser.images),
        "images_with_alt": sum(1 for i in parser.images if i["alt"]),
        "signals": {
            "has_pricing": contains_any(text, ["price", "pricing", "$", "plan", "subscription"]),
            "has_testimonials": contains_any(text, ["testimonial", "review", "said", "helped"]),
            "has_guarantee": contains_any(text, ["guarantee", "money back", "refund"]),
            "has_cta": contains_any(text, ["get started", "sign up", "try free", "buy now"]),
            "has_social_proof": contains_any(text, ["customers", "clients", "users", "members"]),
            "has_about": contains_any(text, ["about us", "our story", "who we are"]),
            "has_blog": contains_any(text, ["blog", "article", "insights", "resources"]),
            "has_faq": contains_any(text, ["faq", "frequently asked", "questions"]),
        },
        "text_preview": text[:1000],
        "word_count": len(text.split()),
        "external_links": [
            l["href"] for l in parser.links
            if l["href"].startswith("http")
            and parsed_url.netloc not in l["href"]
        ][:10],
        "social_links": [
            l["href"] for l in parser.links
            if any(s in l["href"] for s in [
                "twitter.com", "x.com", "linkedin.com", "instagram.com",
                "facebook.com", "tiktok.com", "youtube.com"
            ])
        ]
    }


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and extract webpage content for marketing analysis"
    )
    parser.add_argument("url", nargs="?", help="URL to fetch")
    parser.add_argument("--format", choices=["text", "markdown", "json", "summary"],
                        default="markdown", help="Output format")
    parser.add_argument("--timeout", type=int, default=15, help="Request timeout (seconds)")
    parser.add_argument("--batch", action="store_true",
                        help="Read URLs from stdin, one per line")

    args = parser.parse_args()

    urls = []
    if args.batch:
        urls = [line.strip() for line in sys.stdin if line.strip()]
    elif args.url:
        urls = [args.url]
    else:
        parser.print_help()
        sys.exit(1)

    results = []
    for url in urls:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        print(f"Fetching: {url}", file=sys.stderr)
        html, info = fetch(url, timeout=args.timeout)

        if "error" in info:
            print(f"Error: {info['error']}", file=sys.stderr)
            if args.batch:
                continue
            sys.exit(1)

        if args.format == "markdown":
            print(extract_to_markdown(html, url))
        elif args.format == "json":
            result = extract_marketing_summary(html, url)
            result["fetch_info"] = info
            results.append(result)
        elif args.format == "summary":
            s = extract_marketing_summary(html, url)
            print(f"\n{'─'*50}")
            print(f"Title: {s['title']}")
            print(f"Description: {s['meta_description'][:120]}")
            print(f"Word count: {s['word_count']}")
            print(f"Images: {s['total_images']} ({s['images_with_alt']} with alt)")
            print("\nMarketing Signals:")
            for signal, present in s["signals"].items():
                icon = "✓" if present else "✗"
                print(f"  {icon} {signal.replace('_', ' ').title()}")
            print(f"\nHeadings ({len(s['headings'])}):")
            for h in s["headings"][:8]:
                print(f"  {'  ' * (h['level']-1)}H{h['level']}: {h['text']}")
        else:
            # Plain text
            p = TextExtractor()
            p.feed(html)
            print(p.get_clean_text())

    if args.format == "json" and results:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))


if __name__ == "__main__":
    main()
