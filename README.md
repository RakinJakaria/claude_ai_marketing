# Claude AI Marketing Suite

> **18 commands. 7 agents. Professional-grade marketing intelligence — straight from your terminal.**

The most comprehensive AI marketing toolkit for Claude Code. Audit websites, generate ad copy, build email sequences, calculate ROI, create content strategies, and produce client-ready PDF reports — all without leaving your terminal.

---

## What's Inside

| Category | Count | What you get |
|----------|-------|-------------|
| Claude Code Commands | **18** | Slash commands for every marketing task |
| AI Agents | **7** | Parallel analysis agents for deep audits |
| Python Scripts | **4** | Website analyzer, PDF exporter, ROI calculator, page fetcher |
| Ready-to-Use Templates | **10** | Email sequences, social posts, ad copy, reports, proposals |

---

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/RakinJakaria/claude_ai_marketing.git
cd claude_ai_marketing

# 2. Install
chmod +x install.sh && ./install.sh

# 3. (Optional) Install PDF support
./install.sh --pdf

# 4. Open Claude Code and start using commands
```

Then in Claude Code:
```
/audit https://yourcompetitor.com
```

---

## All 18 Commands

### Core Analysis

#### `/audit <url>`
The flagship command. Run a full **8-dimension marketing audit** with weighted scoring, competitor benchmarks, and a revenue impact estimate.

**Dimensions scored:**
- Copy & Messaging (20%)
- Conversion Optimization (18%)
- SEO & Discoverability (15%)
- Competitive Positioning (12%)
- Brand & Trust Signals (12%)
- Social Proof & Credibility (10%)
- Growth & Retention Strategy (8%)
- Technical Performance (5%)

```
/audit https://competitor.com
```

---

#### `/seo <url>`
Deep SEO analysis: technical checklist, on-page optimization, keyword opportunities, content gap analysis, and a 90-day SEO roadmap.

```
/seo https://yoursite.com
```

---

#### `/funnel <url or description>`
Sales funnel map + gap analysis. Visualizes your full funnel, estimates conversion rates at each stage, calculates revenue leakage, and provides a specific repair list.

```
/funnel https://yoursite.com/pricing
/funnel "SaaS product, free trial → paid, B2B"
```

---

#### `/competitor <url1> <url2>`
Side-by-side competitive intelligence. Profiles each competitor, builds a comparison matrix, identifies white space opportunities, and recommends positioning strategy.

```
/competitor https://you.com https://competitor.com
/competitor "HubSpot CRM space"
```

---

### Content & Copy

#### `/copy <url or pasted text>`
Rewrites your copy using direct-response principles. Provides before/after comparisons, 5 headline variants, CTA rewrites, and power word recommendations.

```
/copy https://yoursite.com
/copy "Our software helps teams collaborate better."
```

---

#### `/landing <product> <audience>`
Generates complete, conversion-optimized **landing page copy from top to bottom** — hero section, benefits, social proof, FAQ, offer stack, and CTA. Ready for a designer.

```
/landing "project management SaaS" "remote startup teams"
/landing "fitness coaching" "busy professionals over 35"
```

---

#### `/content <brand> <niche>`
90-day content strategy with topic clusters, full 30-day calendar, SEO-aligned content briefs for top 3 priority articles, and a distribution plan.

```
/content "Acme HR Software" "HR tech for SMBs"
```

---

#### `/brand <url or description>`
Brand voice analyzer + style guide. Identifies your brand archetype, defines voice attributes with do/don't examples, and produces an AI prompt template to keep all content on-brand.

```
/brand https://yoursite.com
/brand "fintech startup, B2B, professional but approachable"
```

---

### Campaign & Ads

#### `/ads <brand> <goal> <platforms>`
Multi-platform ad copy for Google, Meta, LinkedIn, TikTok, and YouTube. Generates headlines, descriptions, video scripts, and a campaign structure recommendation.

```
/ads "BrightHR" "free trial signups" "Google Meta LinkedIn"
/ads "EcoWear" "sales" "Meta TikTok"
```

---

#### `/email <brand> <goal>`
Complete email sequences with subject lines, preview text, and full body copy. Supports welcome (5 emails), nurture (7), launch (6), re-engagement (4), abandoned (3), and upsell (4) sequences.

```
/email "Acme SaaS" "welcome new trial users"
/email "CoachPro" "launch new course"
/email "RetailBrand" "re-engage cold list"
```

---

#### `/social <brand> <platforms>`
30-day multi-platform content calendar with full Week 1 posts written out, a 5-pillar content framework, engagement strategy, and platform-specific growth tactics.

```
/social "NovaTech" "LinkedIn Instagram"
/social "FitCoach" "Instagram TikTok YouTube"
```

---

#### `/hashtag <niche> <platforms>`
Tiered hashtag strategy (mega/mid/niche) with copy-paste ready sets for each content type, competitor hashtag analysis, and a seasonal hashtag calendar.

```
/hashtag "digital marketing" "Instagram TikTok"
/hashtag "personal finance" "LinkedIn Twitter"
```

---

### Strategy & Planning

#### `/persona <brand> <product>`
Builds 3 detailed customer personas (archetypes) with demographics, psychographics, buying psychology, messaging tailored to each persona, and a day-in-the-life narrative.

```
/persona "LegalDesk" "contract automation software"
/persona "FitCoach" "online coaching program"
```

---

#### `/influencer <brand> <niche>`
Full influencer marketing strategy: tier selection guide, ideal influencer profile, outreach email templates, campaign brief template, and an FTC-compliant measurement framework.

```
/influencer "BeautyBrand" "sustainable beauty"
/influencer "B2B SaaS" "HR tech"
```

---

#### `/ab-test <element> <current copy>`
Generates scientifically structured A/B test hypotheses, 4 variants per element, a prioritized test battery, statistical significance guide, and common testing pitfalls.

```
/ab-test "headline" "The easiest way to manage your team"
/ab-test "CTA button" "Get Started"
/ab-test "email subject" "Your monthly report is ready"
```

---

#### `/roi <campaign_type> <budget>`
ROI projections with full funnel math, revenue scenarios (conservative/realistic/optimistic), break-even analysis, and budget allocation across channels.

```
/roi "google search" "$5,000/month"
/roi "full digital mix" "$15,000 monthly budget AOV $200"
```

---

### Reporting

#### `/report <url>`
Generates a full **client-ready marketing report** — structured like a $2,000–$5,000 agency deliverable. Includes all audit dimensions, 90-day roadmap, and ROI projections. Export to PDF with the script below.

```
/report https://client.com
```

---

#### `/market <url or command>`
The **command hub**. Routes to the right sub-command, or runs a quick 5-dimension marketing overview if no sub-command is specified.

```
/market                          # List all commands
/market https://anysite.com      # Quick overview
```

---

## 7 Parallel Analysis Agents

When you run `/audit`, these 7 agents analyze different dimensions simultaneously:

| Agent | Focuses On |
|-------|-----------|
| `content-agent` | Copy quality, messaging, content depth |
| `seo-agent` | Technical SEO, on-page, keyword strategy |
| `conversion-agent` | CTAs, trust signals, UX friction |
| `competitive-agent` | Positioning, differentiation, market gaps |
| `brand-agent` | Brand identity, E-E-A-T, trust signals |
| `social-agent` | Social presence, engagement, growth gaps |
| `ads-agent` | Paid ad evidence, landing page readiness |

---

## Python Scripts

### `scripts/analyze.py` — Website Marketing Analyzer

Fetches any URL and extracts marketing signals: title, meta, headings, CTAs, trust signals, social links.

```bash
# Quick analysis
python3 scripts/analyze.py https://example.com

# JSON output (pipe to Claude)
python3 scripts/analyze.py https://example.com --output json

# Detailed summary
python3 scripts/analyze.py https://example.com --full
```

---

### `scripts/pdf_report.py` — PDF Report Exporter

Converts any markdown report to a professional, branded PDF.

```bash
# Basic export
python3 scripts/pdf_report.py --input report.md --output report.pdf

# With client name on cover
python3 scripts/pdf_report.py --input report.md --output report.pdf --brand "Acme Corp"

# Export as HTML (no reportlab needed)
python3 scripts/pdf_report.py --input report.md --output report.html --html
```

---

### `scripts/roi_calculator.py` — ROI Calculator

Standalone ROI calculator with funnel math, revenue projections, and budget allocation.

```bash
# Interactive mode
python3 scripts/roi_calculator.py --interactive

# Single channel
python3 scripts/roi_calculator.py --channel google_search --budget 5000 --aov 150

# Full budget allocation
python3 scripts/roi_calculator.py --full --budget 10000 --aov 200 --goal balanced
```

**Supported channels:** `google_search`, `meta_ads`, `linkedin_ads`, `seo_content`, `email`, `tiktok_ads`, `influencer`

---

### `scripts/fetch_page.py` — Page Content Extractor

Fetches and extracts clean content from any webpage for analysis.

```bash
# Markdown output (best for Claude)
python3 scripts/fetch_page.py https://example.com

# Marketing signals summary
python3 scripts/fetch_page.py https://example.com --format summary

# JSON for programmatic use
python3 scripts/fetch_page.py https://example.com --format json

# Batch mode (one URL per line)
cat urls.txt | python3 scripts/fetch_page.py --batch
```

---

## Templates

Ready-to-customize templates — no starting from scratch:

```
templates/
├── email/
│   ├── welcome_sequence.md      — 5-email onboarding sequence
│   ├── nurture_sequence.md      — 7-email lead nurture
│   └── launch_sequence.md       — 6-email product launch
├── social/
│   ├── linkedin_posts.md        — 5 LinkedIn post templates + carousel structure
│   ├── twitter_posts.md         — 6 X/Twitter templates + thread structure
│   └── instagram_captions.md    — 5 caption templates + Reels script framework
├── ads/
│   ├── google_ads.md            — RSA templates for SaaS, Service, E-com, B2B
│   └── meta_ads.md              — 6 Meta ad templates + video script structure
└── reports/
    ├── audit_report_template.md — Full agency-quality audit report
    └── proposal_template.md     — 3-tier pricing proposal template
```

---

## Installation Options

```bash
# Local install (current project only)
./install.sh

# Global install (all Claude Code projects)
./install.sh --global

# With PDF support
./install.sh --pdf
./install.sh --global --pdf

# Uninstall
./uninstall.sh
./uninstall.sh --global
./uninstall.sh --all
```

---

## Requirements

**Claude Code commands:** No requirements — pure markdown.

**Python scripts:**
- Python 3.8+ (stdlib only for `analyze.py`, `fetch_page.py`, `roi_calculator.py`)
- `reportlab` for PDF export: `pip install reportlab`

```bash
pip install -r requirements.txt
```

---

## Project Structure

```
claude_ai_marketing/
├── .claude/
│   └── commands/              # 18 slash command prompts
│       ├── market.md
│       ├── audit.md
│       ├── copy.md
│       ├── email.md
│       ├── social.md
│       ├── seo.md
│       ├── funnel.md
│       ├── persona.md
│       ├── competitor.md
│       ├── ads.md
│       ├── brand.md
│       ├── content.md
│       ├── report.md
│       ├── hashtag.md
│       ├── roi.md
│       ├── landing.md
│       ├── influencer.md
│       └── ab-test.md
├── agents/                    # 7 specialized analysis agents
│   ├── content-agent.md
│   ├── seo-agent.md
│   ├── conversion-agent.md
│   ├── competitive-agent.md
│   ├── brand-agent.md
│   ├── social-agent.md
│   └── ads-agent.md
├── scripts/                   # 4 Python utility scripts
│   ├── analyze.py
│   ├── pdf_report.py
│   ├── roi_calculator.py
│   └── fetch_page.py
├── templates/                 # 10 ready-to-use templates
│   ├── email/
│   ├── social/
│   ├── ads/
│   └── reports/
├── install.sh
├── uninstall.sh
├── requirements.txt
└── README.md
```

---

## Who Is This For?

- **Agency owners** — Analyze prospects before discovery calls, deliver polished reports
- **Freelance marketers** — Scale your output with AI-powered research and copy
- **Founders / solopreneurs** — Audit your own marketing and fix the highest-impact gaps
- **Growth marketers** — Run structured experiments with the `/ab-test` command
- **Content creators** — Plan and systemize your content strategy across platforms

---

## Comparison vs. Similar Tools

| Feature | This Suite | Competitor |
|---------|-----------|------------|
| Slash commands | **18** | 14 |
| AI agents | **7** | 5 |
| Audit dimensions | **8** | 6 |
| Email templates | **3 sequences** | 3 sequences |
| Social templates | **3 platforms** | Limited |
| Ad copy templates | **6 formats + 8 platforms** | Limited |
| ROI calculator | **✓ (Python + command)** | ✗ |
| Customer persona builder | **✓** | ✗ |
| Influencer strategy | **✓** | ✗ |
| A/B test generator | **✓** | ✗ |
| Landing page copy generator | **✓** | ✗ |
| Brand voice analyzer | **✓** | ✗ |
| Hashtag strategy | **✓** | ✗ |
| PDF export (Python) | **✓** | ✓ |
| Proposal template | **✓** | ✗ |

---

## License

MIT License — free to use, modify, and distribute.

---

## Contributing

PRs welcome. If you build a new command or improve an existing one, please:
1. Follow the existing command structure
2. Include clear input/output documentation
3. Test with a real-world example

---

*Built for Claude Code by [RakinJakaria](https://github.com/RakinJakaria)*
