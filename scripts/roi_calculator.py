#!/usr/bin/env python3
"""
roi_calculator.py — Marketing ROI & Budget Calculator

Calculates ROI projections, break-even points, and budget allocation
recommendations for marketing campaigns.

Usage:
    python3 scripts/roi_calculator.py --channel google --budget 5000 --aov 150
    python3 scripts/roi_calculator.py --interactive
    python3 scripts/roi_calculator.py --full --budget 10000 --aov 200 --ltv 600
"""

import sys
import argparse
import json
from dataclasses import dataclass, asdict
from typing import Optional


# ─── Industry Benchmark Data ─────────────────────────────────────────────────

CHANNEL_BENCHMARKS = {
    "google_search": {
        "name": "Google Search Ads",
        "avg_cpc": 3.50,
        "avg_ctr": 0.065,           # 6.5%
        "avg_conversion_rate": 0.04, # 4% landing page CVR
        "avg_roas": 2.0,
        "best_roas": 4.5,
        "avg_cpm": None,
        "min_viable_budget": 1500,
        "setup_cost": 0,
        "notes": "High intent traffic, competitive in most niches"
    },
    "meta_ads": {
        "name": "Meta (Facebook/Instagram) Ads",
        "avg_cpc": 1.25,
        "avg_ctr": 0.009,            # 0.9%
        "avg_conversion_rate": 0.02,  # 2%
        "avg_roas": 1.5,
        "best_roas": 3.5,
        "avg_cpm": 12.00,
        "min_viable_budget": 1000,
        "setup_cost": 0,
        "notes": "Great for awareness and retargeting"
    },
    "linkedin_ads": {
        "name": "LinkedIn Ads",
        "avg_cpc": 7.50,
        "avg_ctr": 0.005,
        "avg_conversion_rate": 0.035,
        "avg_roas": 1.8,
        "best_roas": 4.0,
        "avg_cpm": 35.00,
        "min_viable_budget": 3000,
        "setup_cost": 0,
        "notes": "Best for B2B, high CAC but high LTV customers"
    },
    "seo_content": {
        "name": "SEO & Content Marketing",
        "avg_cpc": 0.10,             # Effective CPC after content investment
        "avg_ctr": 0.025,
        "avg_conversion_rate": 0.03,
        "avg_roas": 5.0,
        "best_roas": 15.0,
        "avg_cpm": None,
        "min_viable_budget": 2000,
        "setup_cost": 2000,
        "notes": "Highest long-term ROI, 6-12 month runway needed"
    },
    "email": {
        "name": "Email Marketing",
        "avg_cpc": 0.05,
        "avg_ctr": 0.021,            # Open rate ~21%, CTR ~2.5% of sends
        "avg_conversion_rate": 0.045,
        "avg_roas": 36.0,            # Industry avg: $36 per $1 spent
        "best_roas": 80.0,
        "avg_cpm": 2.00,
        "min_viable_budget": 200,
        "setup_cost": 500,
        "notes": "Highest ROI channel — requires existing list"
    },
    "tiktok_ads": {
        "name": "TikTok Ads",
        "avg_cpc": 1.00,
        "avg_ctr": 0.01,
        "avg_conversion_rate": 0.015,
        "avg_roas": 1.4,
        "best_roas": 3.0,
        "avg_cpm": 9.00,
        "min_viable_budget": 1000,
        "setup_cost": 0,
        "notes": "Best for younger audiences (18-34), strong for DTC"
    },
    "influencer": {
        "name": "Influencer Marketing",
        "avg_cpc": 0.50,
        "avg_ctr": None,
        "avg_conversion_rate": 0.02,
        "avg_roas": 5.2,
        "best_roas": 18.0,
        "avg_cpm": 5.00,
        "min_viable_budget": 1000,
        "setup_cost": 500,
        "notes": "ROI varies wildly by influencer and niche"
    }
}


@dataclass
class CampaignMetrics:
    channel: str
    monthly_budget: float
    aov: float                      # Average Order Value
    ltv: float                      # Customer Lifetime Value
    current_cvr: Optional[float]    # Current conversion rate (optional)
    close_rate: Optional[float]     # For B2B: lead-to-customer rate

    def calculate(self) -> dict:
        bench = CHANNEL_BENCHMARKS.get(self.channel, {})
        cvr = self.current_cvr or bench.get("avg_conversion_rate", 0.03)
        cpc = bench.get("avg_cpc", 2.00)

        clicks = self.monthly_budget / cpc if cpc else 0
        leads = clicks * cvr
        customers = leads * (self.close_rate or 1.0)  # For direct purchases close_rate=1
        revenue = customers * self.aov
        ltv_revenue = customers * self.ltv

        roas = revenue / self.monthly_budget if self.monthly_budget else 0
        cac = self.monthly_budget / customers if customers else float("inf")
        ltv_cac_ratio = self.ltv / cac if cac and cac != float("inf") else 0
        roi_pct = ((revenue - self.monthly_budget) / self.monthly_budget) * 100

        # Scenarios
        conservative_revenue = revenue * 0.65
        optimistic_revenue = revenue * bench.get("best_roas", roas * 1.5) / max(roas, 0.01) if roas else 0

        return {
            "channel": bench.get("name", self.channel),
            "monthly_budget": self.monthly_budget,
            "funnel": {
                "clicks_visitors": round(clicks),
                "cpc": cpc,
                "conversion_rate": f"{cvr*100:.1f}%",
                "leads_sales": round(leads),
                "close_rate": f"{(self.close_rate or 1.0)*100:.0f}%",
                "customers": round(customers),
                "aov": self.aov,
                "revenue": round(revenue, 2)
            },
            "kpis": {
                "roas": round(roas, 2),
                "roi_pct": round(roi_pct, 1),
                "cac": round(cac, 2) if cac != float("inf") else "N/A",
                "ltv_cac_ratio": round(ltv_cac_ratio, 2),
                "gross_profit": round(revenue - self.monthly_budget, 2)
            },
            "scenarios": {
                "conservative": round(conservative_revenue, 2),
                "realistic": round(revenue, 2),
                "optimistic": round(optimistic_revenue, 2)
            },
            "benchmarks": {
                "industry_avg_roas": bench.get("avg_roas"),
                "best_in_class_roas": bench.get("best_roas"),
                "min_viable_budget": bench.get("min_viable_budget"),
                "notes": bench.get("notes", "")
            }
        }


def format_currency(amount) -> str:
    if amount == "N/A" or amount is None:
        return "N/A"
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return str(amount)


def print_channel_report(metrics: dict):
    """Print a formatted channel ROI report."""
    f = metrics["funnel"]
    k = metrics["kpis"]
    s = metrics["scenarios"]
    b = metrics["benchmarks"]

    print(f"""
{'━'*52}
  {metrics['channel'].upper()}
  Monthly Budget: {format_currency(metrics['monthly_budget'])}
{'━'*52}

Funnel Math:
  Clicks/Visitors:      {f['clicks_visitors']:,}
  Cost per Click:       {format_currency(f['cpc'])}
  Conversion Rate:      {f['conversion_rate']}
  Leads/Sales:          {f['leads_sales']:,}
  Close Rate:           {f['close_rate']}
  Customers:            {f['customers']:,}
  Avg Order Value:      {format_currency(f['aov'])}
  ─────────────────────────────────
  Monthly Revenue:      {format_currency(f['revenue'])}

KPIs:
  ROAS:                 {k['roas']}x
  ROI:                  {k['roi_pct']}%
  Customer CAC:         {format_currency(k['cac'])}
  LTV:CAC Ratio:        {k['ltv_cac_ratio']}:1
  Gross Profit:         {format_currency(k['gross_profit'])}

Revenue Scenarios:
  Conservative (65%):   {format_currency(s['conservative'])}
  Realistic:            {format_currency(s['realistic'])}
  Optimistic:           {format_currency(s['optimistic'])}

Industry Benchmarks:
  Avg ROAS:             {b['industry_avg_roas']}x
  Best-in-class ROAS:   {b['best_in_class_roas']}x
  Min. viable budget:   {format_currency(b['min_viable_budget'])}
  Note: {b['notes']}
{'━'*52}""")


def budget_allocation(total_budget: float, aov: float, ltv: float,
                      goal: str = "balanced") -> dict:
    """Recommend budget split across channels."""
    allocations = {
        "awareness": {
            "meta_ads": 0.30,
            "tiktok_ads": 0.15,
            "seo_content": 0.30,
            "email": 0.10,
            "google_search": 0.15
        },
        "conversion": {
            "google_search": 0.40,
            "meta_ads": 0.25,
            "email": 0.20,
            "seo_content": 0.10,
            "influencer": 0.05
        },
        "balanced": {
            "google_search": 0.30,
            "meta_ads": 0.25,
            "seo_content": 0.20,
            "email": 0.15,
            "tiktok_ads": 0.10
        },
        "b2b": {
            "linkedin_ads": 0.35,
            "seo_content": 0.30,
            "google_search": 0.20,
            "email": 0.15
        }
    }

    split = allocations.get(goal, allocations["balanced"])
    result = {}
    total_projected_revenue = 0

    for channel, pct in split.items():
        budget = total_budget * pct
        m = CampaignMetrics(channel, budget, aov, ltv, None, None)
        calc = m.calculate()
        result[channel] = {
            "name": calc["channel"],
            "budget": round(budget, 2),
            "pct": f"{pct*100:.0f}%",
            "projected_revenue": calc["funnel"]["revenue"],
            "roas": calc["kpis"]["roas"]
        }
        total_projected_revenue += calc["funnel"]["revenue"]

    return {
        "total_budget": total_budget,
        "goal": goal,
        "channels": result,
        "total_projected_revenue": round(total_projected_revenue, 2),
        "blended_roas": round(total_projected_revenue / total_budget, 2)
    }


def print_allocation_report(alloc: dict):
    """Print formatted budget allocation report."""
    print(f"""
{'═'*60}
  BUDGET ALLOCATION REPORT
  Total Budget: {format_currency(alloc['total_budget'])}/month
  Strategy: {alloc['goal'].upper()}
{'═'*60}

Channel Breakdown:
{'─'*60}
{'Channel':<28} {'Budget':>10} {'%':>5} {'Projected Rev':>14} {'ROAS':>6}
{'─'*60}""")

    for ch, data in alloc["channels"].items():
        print(f"  {data['name']:<26} {format_currency(data['budget']):>10} {data['pct']:>5} "
              f"{format_currency(data['projected_revenue']):>14} {data['roas']:>5.1f}x")

    print(f"""{'─'*60}
  {'TOTAL':<26} {format_currency(alloc['total_budget']):>10} {'100%':>5} """
          f"""{format_currency(alloc['total_projected_revenue']):>14} """
          f"""{alloc['blended_roas']:>5.1f}x
{'═'*60}

  Blended ROAS: {alloc['blended_roas']}x
  Monthly Gross Profit: {format_currency(alloc['total_projected_revenue'] - alloc['total_budget'])}
  Annual Revenue Projection: {format_currency(alloc['total_projected_revenue'] * 12)}
""")


def interactive_mode():
    """Interactive calculator mode."""
    print("\n" + "═"*52)
    print("  CLAUDE AI MARKETING — ROI CALCULATOR")
    print("═"*52 + "\n")

    print("Available channels:")
    for key, val in CHANNEL_BENCHMARKS.items():
        print(f"  {key:<20} — {val['name']}")

    print("\n" + "─"*52)

    channel = input("Channel (or 'all' for allocation): ").strip().lower()
    budget = float(input("Monthly budget ($): $").strip())
    aov = float(input("Average order value ($): $").strip())
    ltv = float(input("Customer lifetime value ($, or press Enter = 3x AOV): ").strip() or str(aov * 3))

    if channel == "all":
        goal = input("Goal (balanced/conversion/awareness/b2b): ").strip() or "balanced"
        alloc = budget_allocation(budget, aov, ltv, goal)
        print_allocation_report(alloc)
    elif channel in CHANNEL_BENCHMARKS:
        current_cvr_input = input("Current conversion rate % (or Enter for industry avg): ").strip()
        current_cvr = float(current_cvr_input) / 100 if current_cvr_input else None
        m = CampaignMetrics(channel, budget, aov, ltv, current_cvr, None)
        report = m.calculate()
        print_channel_report(report)
    else:
        print(f"Unknown channel: {channel}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Marketing ROI & Budget Calculator"
    )
    parser.add_argument("--channel", choices=list(CHANNEL_BENCHMARKS.keys()),
                        help="Marketing channel")
    parser.add_argument("--budget", type=float, help="Monthly budget in USD")
    parser.add_argument("--aov", type=float, help="Average order value in USD")
    parser.add_argument("--ltv", type=float, help="Customer lifetime value (default: 3x AOV)")
    parser.add_argument("--cvr", type=float, help="Current conversion rate %% (optional)")
    parser.add_argument("--full", action="store_true",
                        help="Show all channels with given budget/AOV")
    parser.add_argument("--goal", choices=["balanced", "conversion", "awareness", "b2b"],
                        default="balanced", help="Allocation strategy goal")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Interactive mode")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    if args.interactive or len(sys.argv) == 1:
        interactive_mode()
        return

    if not args.budget or not args.aov:
        parser.error("--budget and --aov are required (or use --interactive)")

    ltv = args.ltv or (args.aov * 3)

    if args.full:
        alloc = budget_allocation(args.budget, args.aov, ltv, args.goal)
        if args.json:
            print(json.dumps(alloc, indent=2))
        else:
            print_allocation_report(alloc)
    elif args.channel:
        cvr = args.cvr / 100 if args.cvr else None
        m = CampaignMetrics(args.channel, args.budget, args.aov, ltv, cvr, None)
        report = m.calculate()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print_channel_report(report)
    else:
        parser.error("Specify --channel or use --full for all channels")


if __name__ == "__main__":
    main()
