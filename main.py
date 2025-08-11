from channel_pricing_engine.demo_data import sample_items, sample_config, sample_partners, sample_sales
from channel_pricing_engine.engine import build_price_book, simulate_quarter, spa_guardrail
import csv

items = sample_items()
config = sample_config()
partners = sample_partners()
sales = sample_sales()

price_book = build_price_book(items, config)
proposed, baseline, partner_scores = simulate_quarter(items, partners, sales, config)

with open('price_book.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['level', 'product', 'price'])
    for tier_name, book in price_book.items():
        for sku in sorted(book.keys()):
            w.writerow([tier_name, sku, f"{book[sku]:.2f}"])

with open('partners.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['partner', 'name', 'score', 'met_requirements', 'credit_percent', 'marketing_fund_percent'])
    for pid, ps in partner_scores.items():
        p = partners[pid]
        w.writerow([p.partner_id, p.name, ps.score, 'yes' if ps.gating_passed else 'no', f"{ps.earned_rebate*100:.2f}", f"{ps.mdf_rate*100:.2f}"])

with open('results.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['scenario', 'billed_revenue', 'credits', 'revenue_after_credits', 'costs', 'profit', 'profit_percent', 'marketing_fund'])
    w.writerow(['proposed', f"{proposed.revenue_invoice:.2f}", f"{proposed.rebates:.2f}", f"{proposed.revenue_net:.2f}", f"{proposed.cogs:.2f}", f"{proposed.gross_margin:.2f}", f"{proposed.gross_margin_pct*100:.2f}", f"{proposed.mdf_accrual:.2f}"])
    w.writerow(['baseline_25_discount', f"{baseline.revenue_invoice:.2f}", f"{0.0:.2f}", f"{baseline.revenue_net:.2f}", f"{baseline.cogs:.2f}", f"{baseline.gross_margin:.2f}", f"{baseline.gross_margin_pct*100:.2f}", f"{0.0:.2f}"])

spa_cases = [
    ('RSL-TOP', 'PRO-200', 0.05),
    ('RSL-MID', 'CORE-100', 0.05),
]

with open('spa_checks.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['partner', 'product', 'extra_discount_percent', 'approved', 'price', 'net_price', 'profit_percent', 'profit_floor_percent'])
    for pid, sku, extra in spa_cases:
        partner = partners[pid]
        item = items[sku]
        ps = partner_scores[pid]
        tier = config.tiers[partner.tier]
        ok, gm_pct, inv_price, net_price = spa_guardrail(item.msrp, item.cogs, tier.base_discount, extra, ps.earned_rebate, config.gm_floor_for_spa)
        w.writerow([pid, sku, f"{extra*100:.2f}", 'yes' if ok else 'no', f"{inv_price:.2f}", f"{net_price:.2f}", f"{gm_pct*100:.2f}", f"{config.gm_floor_for_spa*100:.2f}"])
