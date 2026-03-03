#!/usr/bin/env python3
"""
analyze.py — Website Marketing Analyzer
Fetches a webpage and extracts key marketing signals for Claude to analyze.

Usage:
    python3 scripts/analyze.py https://example.com
    python3 scripts/analyze.py https://example.com --output json
    python3 scripts/analyze.py https://example.com --full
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


class MarketingParser(HTMLParser):
    """Extracts marketing-relevant signals from HTML."""

    def __init__(self):
        super().__init__()
        self.title = ""
        self.meta = {}
        self.headings = {"h1": [], "h2": [], "h3": []}
        self.links = []
        self.images = []
        self.ctas = []
        self.social_links = []
        self.schema_types = []
        self._current_tag = None
        self._in_title = False
        self._in_script = False
        self._text_buffer = []
        self.all_text = []
        self.forms = []
        self._in_form = False
        self._current_form = {}

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self._current_tag = tag

        if tag == "title":
            self._in_title = True

        elif tag == "script":
            self._in_script = True
            if attrs_dict.get("type") == "application/ld+json":
                pass  # Will capture in data

        elif tag == "meta":
            name = attrs_dict.get("name", attrs_dict.get("property", ""))
            content = attrs_dict.get("content", "")
            if name and content:
                self.meta[name] = content

        elif tag in ("h1", "h2", "h3"):
            self._text_buffer = []

        elif tag == "a":
            href = attrs_dict.get("href", "")
            text = ""  # Will be set on handle_data
            if href:
                self.links.append({"href": href, "text": ""})
                # Detect social links
                social_patterns = ["twitter.com", "x.com", "linkedin.com",
                                   "instagram.com", "facebook.com", "tiktok.com",
                                   "youtube.com", "pinterest.com"]
                for pattern in social_patterns:
                    if pattern in href.lower():
                        self.social_links.append(href)

        elif tag == "img":
            alt = attrs_dict.get("alt", "")
            src = attrs_dict.get("src", "")
            self.images.append({"src": src, "alt": alt, "has_alt": bool(alt)})

        elif tag in ("button", "input"):
            btn_text = attrs_dict.get("value", attrs_dict.get("placeholder", ""))
            btn_type = attrs_dict.get("type", "")
            if btn_type in ("submit", "button") or tag == "button":
                self.ctas.append({
                    "type": tag,
                    "text": btn_text,
                    "class": attrs_dict.get("class", "")
                })

        elif tag == "form":
            self._in_form = True
            self._current_form = {
                "action": attrs_dict.get("action", ""),
                "method": attrs_dict.get("method", "get"),
                "fields": []
            }

        elif tag == "input" and self._in_form:
            field_type = attrs_dict.get("type", "text")
            if field_type not in ("hidden", "submit", "button", "image"):
                self._current_form.get("fields", []).append({
                    "type": field_type,
                    "name": attrs_dict.get("name", ""),
                    "placeholder": attrs_dict.get("placeholder", "")
                })

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

        elif tag == "script":
            self._in_script = False

        elif tag in ("h1", "h2", "h3"):
            text = "".join(self._text_buffer).strip()
            if text:
                self.headings[tag].append(text)
            self._text_buffer = []

        elif tag == "form" and self._in_form:
            self.forms.append(self._current_form)
            self._in_form = False
            self._current_form = {}

    def handle_data(self, data):
        if self._in_script:
            return

        if self._in_title:
            self.title += data

        if self._current_tag in ("h1", "h2", "h3"):
            self._text_buffer.append(data)

        text = data.strip()
        if text and len(text) > 3:
            self.all_text.append(text)


def fetch_page(url: str, timeout: int = 10) -> tuple[str, dict]:
    """Fetch a webpage and return (html_content, response_info)."""
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; MarketingAnalyzer/1.0)",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")
            content = response.read()

            # Try to detect encoding
            encoding = "utf-8"
            if "charset=" in content_type:
                encoding = content_type.split("charset=")[-1].strip()

            html = content.decode(encoding, errors="replace")
            info = {
                "url": response.url,
                "status": response.status,
                "content_type": content_type,
                "content_length": len(content),
                "headers": dict(response.headers)
            }
            return html, info

    except HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error fetching page: {e}", file=sys.stderr)
        sys.exit(1)


def analyze_seo_signals(parser: MarketingParser, url: str) -> dict:
    """Extract and score SEO signals."""
    parsed_url = urlparse(url)

    signals = {
        "title": {
            "present": bool(parser.title),
            "value": parser.title.strip(),
            "length": len(parser.title.strip()),
            "optimal_length": 50 <= len(parser.title.strip()) <= 60
        },
        "meta_description": {
            "present": "description" in parser.meta,
            "value": parser.meta.get("description", ""),
            "length": len(parser.meta.get("description", "")),
            "optimal_length": 140 <= len(parser.meta.get("description", "")) <= 160
        },
        "og_tags": {
            "og_title": "og:title" in parser.meta,
            "og_description": "og:description" in parser.meta,
            "og_image": "og:image" in parser.meta,
        },
        "headings": {
            "h1_count": len(parser.headings["h1"]),
            "h1_values": parser.headings["h1"],
            "h2_count": len(parser.headings["h2"]),
            "h2_values": parser.headings["h2"][:5],  # First 5
            "h3_count": len(parser.headings["h3"]),
            "single_h1": len(parser.headings["h1"]) == 1
        },
        "images": {
            "total": len(parser.images),
            "missing_alt": sum(1 for img in parser.images if not img["has_alt"]),
            "alt_coverage": f"{((len([i for i in parser.images if i['has_alt']]) / max(len(parser.images), 1)) * 100):.0f}%"
        },
        "https": parsed_url.scheme == "https",
        "url_structure": {
            "domain": parsed_url.netloc,
            "path": parsed_url.path,
            "clean_url": not bool(re.search(r'[?&=%]', parsed_url.path))
        }
    }

    return signals


def analyze_conversion_signals(parser: MarketingParser) -> dict:
    """Extract and evaluate conversion-focused signals."""
    # Extract all text to find CTA keywords
    all_text = " ".join(parser.all_text).lower()

    cta_keywords = ["get started", "sign up", "try free", "start free", "buy now",
                    "learn more", "contact us", "get a quote", "book a call",
                    "download", "subscribe", "join", "claim", "get access"]

    cta_found = [kw for kw in cta_keywords if kw in all_text]

    # Trust signals
    trust_keywords = {
        "guarantee": ["guarantee", "money back", "refund"],
        "social_proof": ["customers", "clients", "users", "members", "reviews"],
        "security": ["secure", "ssl", "encrypted", "privacy", "safe"],
        "testimonials": ["testimonial", "review", "said", "helped me", "worked"],
        "awards": ["award", "certified", "accredited", "featured in"]
    }

    trust_signals_found = {}
    for signal, keywords in trust_keywords.items():
        trust_signals_found[signal] = any(kw in all_text for kw in keywords)

    return {
        "ctas_found": cta_found,
        "cta_buttons": parser.ctas[:10],
        "forms": parser.forms,
        "form_count": len(parser.forms),
        "trust_signals": trust_signals_found,
        "social_links": list(set(parser.social_links)),
        "social_platforms_count": len(set(parser.social_links))
    }


def analyze_content_signals(parser: MarketingParser) -> dict:
    """Evaluate content quality signals."""
    all_text = " ".join(parser.all_text)
    word_count = len(all_text.split())
    sentences = re.split(r'[.!?]+', all_text)
    avg_sentence_length = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)

    return {
        "word_count": word_count,
        "content_depth": (
            "substantial" if word_count > 800
            else "moderate" if word_count > 300
            else "thin"
        ),
        "avg_sentence_length": round(avg_sentence_length, 1),
        "heading_structure": {
            "h1": parser.headings["h1"],
            "h2": parser.headings["h2"][:8],
        },
        "has_structured_content": len(parser.headings["h2"]) >= 3
    }


def generate_report(url: str, seo: dict, conversion: dict, content: dict,
                    page_info: dict, full: bool = False) -> str:
    """Generate a readable markdown report."""
    domain = urlparse(url).netloc
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    report = f"""# Marketing Analysis Report
**URL:** {url}
**Domain:** {domain}
**Analyzed:** {now}
**Page Size:** {page_info.get('content_length', 0):,} bytes

---

## SEO Signals

### Title Tag
- Present: {'✓' if seo['title']['present'] else '✗'}
- Value: `{seo['title']['value'][:80]}`
- Length: {seo['title']['length']} chars {'✓ (optimal)' if seo['title']['optimal_length'] else '⚠ (adjust to 50-60)'}

### Meta Description
- Present: {'✓' if seo['meta_description']['present'] else '✗'}
- Value: `{seo['meta_description']['value'][:120]}`
- Length: {seo['meta_description']['length']} chars {'✓ (optimal)' if seo['meta_description']['optimal_length'] else '⚠ (adjust to 140-160)'}

### Open Graph
- og:title: {'✓' if seo['og_tags']['og_title'] else '✗'}
- og:description: {'✓' if seo['og_tags']['og_description'] else '✗'}
- og:image: {'✓' if seo['og_tags']['og_image'] else '✗'}

### Heading Structure
- H1: {seo['headings']['h1_count']} found {'✓ (ideal: 1)' if seo['headings']['single_h1'] else '⚠'}
"""
    if seo['headings']['h1_values']:
        for h1 in seo['headings']['h1_values']:
            report += f"  - `{h1}`\n"

    report += f"""- H2: {seo['headings']['h2_count']} found
- H3: {seo['headings']['h3_count']} found

### Images
- Total: {seo['images']['total']}
- Missing alt text: {seo['images']['missing_alt']} {'✓' if seo['images']['missing_alt'] == 0 else '⚠'}
- Alt text coverage: {seo['images']['alt_coverage']}

### Technical
- HTTPS: {'✓' if seo['https'] else '✗ CRITICAL'}
- Clean URL structure: {'✓' if seo['url_structure']['clean_url'] else '⚠'}

---

## Conversion Signals

### CTAs Detected
"""
    if conversion['ctas_found']:
        for cta in conversion['ctas_found']:
            report += f"- ✓ `{cta}`\n"
    else:
        report += "- ✗ No clear CTAs detected\n"

    report += f"""
### Forms
- Form count: {conversion['form_count']}
"""
    for i, form in enumerate(conversion['forms'][:3], 1):
        report += f"- Form {i}: {len(form.get('fields', []))} fields (method: {form.get('method', 'unknown')})\n"

    report += "\n### Trust Signals\n"
    for signal, present in conversion['trust_signals'].items():
        report += f"- {'✓' if present else '✗'} {signal.replace('_', ' ').title()}\n"

    report += f"""
### Social Presence
- Social links found: {conversion['social_platforms_count']}
"""
    for link in conversion['social_links'][:6]:
        report += f"  - {link}\n"

    report += f"""
---

## Content Signals

- Word count: {content['word_count']} words ({content['content_depth']} content)
- Avg sentence length: {content['avg_sentence_length']} words
- Structured content: {'✓' if content['has_structured_content'] else '✗'}

---

## Quick Recommendations

"""
    recs = []

    if not seo['title']['optimal_length']:
        recs.append(f"Optimize title tag length (currently {seo['title']['length']} chars, aim for 50-60)")
    if not seo['meta_description']['present']:
        recs.append("Add a compelling meta description (140-160 chars)")
    if seo['headings']['h1_count'] != 1:
        recs.append(f"Fix H1 tag: found {seo['headings']['h1_count']}, should have exactly 1")
    if seo['images']['missing_alt'] > 0:
        recs.append(f"Add alt text to {seo['images']['missing_alt']} images")
    if not seo['og_tags']['og_image']:
        recs.append("Add og:image meta tag for social sharing")
    if not conversion['ctas_found']:
        recs.append("Add clear, action-oriented CTAs")
    if not conversion['trust_signals']['social_proof']:
        recs.append("Add social proof (reviews, customer count, testimonials)")
    if content['word_count'] < 300:
        recs.append(f"Thin content ({content['word_count']} words) — expand to 800+ words")

    if recs:
        for i, rec in enumerate(recs, 1):
            report += f"{i}. {rec}\n"
    else:
        report += "Site has solid technical marketing foundations.\n"

    report += "\n---\n*Generated by Claude AI Marketing Suite — Run `/audit` for full analysis*\n"

    return report


def main():
    parser = argparse.ArgumentParser(description="Analyze a website's marketing signals")
    parser.add_argument("url", help="Website URL to analyze")
    parser.add_argument("--output", choices=["text", "json"], default="text",
                        help="Output format (default: text)")
    parser.add_argument("--full", action="store_true",
                        help="Include full extracted text in output")
    parser.add_argument("--timeout", type=int, default=10,
                        help="Request timeout in seconds")

    args = parser.parse_args()

    # Ensure URL has a scheme
    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    print(f"Fetching {url}...", file=sys.stderr)
    html, page_info = fetch_page(url, timeout=args.timeout)

    print("Parsing marketing signals...", file=sys.stderr)
    mparser = MarketingParser()
    mparser.feed(html)

    seo = analyze_seo_signals(mparser, url)
    conversion = analyze_conversion_signals(mparser)
    content = analyze_content_signals(mparser)

    if args.output == "json":
        result = {
            "url": url,
            "analyzed_at": datetime.now().isoformat(),
            "page_info": {k: v for k, v in page_info.items() if k != "headers"},
            "seo": seo,
            "conversion": conversion,
            "content": content
        }
        print(json.dumps(result, indent=2))
    else:
        report = generate_report(url, seo, conversion, content, page_info, args.full)
        print(report)


if __name__ == "__main__":
    main()
