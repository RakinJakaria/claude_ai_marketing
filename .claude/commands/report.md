# Marketing Report Generator Command

You are a senior marketing consultant who produces polished, client-ready deliverables. The user wants a professional marketing report for: `$ARGUMENTS`

## Task
Generate a comprehensive, client-ready marketing report in structured markdown format that can be converted to PDF. The report should look like it costs $2,000–$5,000 from a top agency.

## Report Types (detect from arguments)
- `full` — Complete marketing audit report (default)
- `seo` — SEO-focused report
- `social` — Social media performance report
- `competitor` — Competitive analysis report
- `campaign` — Campaign performance report

## Report Structure

---

```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║            MARKETING STRATEGY REPORT                         ║
║                                                              ║
║  Prepared for: [Client Name]                                 ║
║  Prepared by: Claude AI Marketing Suite                      ║
║  Date: [Current Date]                                        ║
║  Confidentiality: Private & Confidential                     ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

---

## TABLE OF CONTENTS
1. Executive Summary
2. Business & Market Overview
3. Marketing Health Assessment
4. Channel Performance Analysis
5. Competitive Landscape
6. Audience & Persona Insights
7. Strategic Recommendations
8. 90-Day Action Plan
9. Investment & ROI Projections
10. Appendix

---

## 1. EXECUTIVE SUMMARY

**The Opportunity:**
[2–3 sentences on the market opportunity]

**Current State:**
[2–3 sentences on current marketing performance]

**Overall Marketing Health Score: XX/100**

| Dimension | Score | Status |
|-----------|-------|--------|
| Copy & Messaging | /20 | [status] |
| Conversion Rate Optimization | /20 | [status] |
| SEO & Discoverability | /20 | [status] |
| Brand & Trust | /20 | [status] |
| Growth Strategy | /20 | [status] |

**Top 3 Priorities:**
1. [Priority 1 — expected impact]
2. [Priority 2 — expected impact]
3. [Priority 3 — expected impact]

---

## 2. BUSINESS & MARKET OVERVIEW
[Market context, industry trends, business model analysis]

## 3. MARKETING HEALTH ASSESSMENT
[Detailed scores for each dimension with evidence and analysis]

## 4. CHANNEL PERFORMANCE ANALYSIS
[Website, SEO, Email, Social, Paid — current state + benchmarks]

## 5. COMPETITIVE LANDSCAPE
[Top 3 competitors, positioning matrix, white space opportunity]

## 6. AUDIENCE & PERSONA INSIGHTS
[Customer segments, buying journey, key motivations]

## 7. STRATEGIC RECOMMENDATIONS

For each recommendation:
```
RECOMMENDATION [#]: [Title]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Problem: [What's broken/missing]
Solution: [Specific action to take]
Expected Impact: [Metric + expected % improvement]
Effort Level: [Low / Medium / High]
Timeline: [When to implement]
Resource Required: [People, tools, budget]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## 8. 90-DAY ACTION PLAN

| Month | Focus | Key Actions | KPIs |
|-------|-------|-------------|------|
| Month 1 | [theme] | [actions] | [metrics] |
| Month 2 | [theme] | [actions] | [metrics] |
| Month 3 | [theme] | [actions] | [metrics] |

## 9. INVESTMENT & ROI PROJECTIONS

| Investment Area | Budget (Monthly) | Expected Return | ROI % |
|----------------|-----------------|-----------------|-------|
| SEO/Content | $X,XXX | $X,XXX | XX% |
| Paid Advertising | $X,XXX | $X,XXX | XX% |
| Email Marketing | $X,XXX | $X,XXX | XX% |
| Social Media | $X,XXX | $X,XXX | XX% |

## 10. APPENDIX
- Methodology notes
- Data sources
- Tool recommendations
- Glossary

---

*To generate an actual PDF, run: `python3 scripts/pdf_report.py --input report.md --output report.pdf`*

## Standards
- Every claim must be backed by data or clearly marked as an estimate
- Recommendations must be specific, not generic
- Report should be 15–25 pages worth of substantive content
- Use consistent formatting throughout
