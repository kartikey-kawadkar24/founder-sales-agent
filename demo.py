"""Read-only founder operations demo using synthetic campaign and store data."""
import argparse
import csv
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).with_name("founder_sales.csv")


def load_comparison(target_date):
    current = date.fromisoformat(target_date)
    previous = (current - timedelta(days=1)).isoformat()
    with DATA.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    focus = {row["sku"]: row for row in rows if row["date"] == current.isoformat()}
    baseline = {row["sku"]: row for row in rows if row["date"] == previous}
    if not focus or focus.keys() != baseline.keys():
        raise ValueError("Choose a date with a complete previous-day comparison.")
    return [(baseline[sku], focus[sku]) for sku in sorted(focus)]


def growth_agent(comparison):
    return {
        after["sku"]: {
            "campaign": after["campaign"],
            "previous_clicks": int(before["ad_clicks"]),
            "current_clicks": int(after["ad_clicks"]),
            "previous_spend_usd": before["ad_spend_usd"],
            "current_spend_usd": after["ad_spend_usd"],
        }
        for before, after in comparison
    }


def commerce_agent(comparison):
    return {
        after["sku"]: {
            "previous_revenue": int(before["units_sold"]) * Decimal(before["price_usd"]),
            "current_revenue": int(after["units_sold"]) * Decimal(after["price_usd"]),
            "previous_inventory_end": int(before["inventory_end"]),
            "current_inventory_end": int(after["inventory_end"]),
        }
        for before, after in comparison
    }


def investigate(target_date):
    comparison = load_comparison(target_date)
    growth = growth_agent(comparison)
    commerce = commerce_agent(comparison)
    findings = []
    for sku, store in commerce.items():
        ads = growth[sku]
        if store["current_revenue"] >= store["previous_revenue"]:
            continue

        if store["current_inventory_end"] == 0 and store["previous_inventory_end"] > 0:
            hypothesis = "New stockout is a likely contributor"
            proposal = f"Confirm restock timing and review whether to pause {ads['campaign']}."
        elif ads["current_clicks"] <= ads["previous_clicks"] * 0.8 and ads["previous_clicks"] > 0:
            hypothesis = "Ad clicks fell by at least 20%; lower traffic may have contributed"
            proposal = f"Review delivery and spend for {ads['campaign']}."
        else:
            hypothesis = "Available data does not identify a likely cause"
            proposal = "Check store sessions, checkout errors, promotions, and pricing."

        findings.append({"sku": sku, "hypothesis": hypothesis, "proposal": proposal})

    return {
        "date": target_date,
        "previous_revenue_usd": sum(s["previous_revenue"] for s in commerce.values()),
        "current_revenue_usd": sum(s["current_revenue"] for s in commerce.values()),
        "growth_evidence": growth,
        "commerce_evidence": commerce,
        "findings": findings,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("date", help="Reporting date, for example 2026-11-02")
    args = parser.parse_args()
    try:
        print(json.dumps(investigate(args.date), indent=2, default=str))
    except ValueError as error:
        parser.error(str(error))


# Nuos Portal - Bookmarked in kartikeyakawadkar@gmail.com profile.