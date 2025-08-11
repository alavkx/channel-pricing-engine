from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional

@dataclass
class Item:
    sku: str
    name: str
    msrp: float
    cogs: float

@dataclass
class Tier:
    name: str
    base_discount: float

@dataclass
class PartnerMetrics:
    sell_through_growth: float
    new_product_mix: float
    merchandising_quality: float
    service_sla_score: float
    staff_certifications: int
    attach_rate: float
    nps: int
    map_compliant: bool
    data_share_on_time: bool

@dataclass
class Partner:
    partner_id: str
    name: str
    tier: str
    metrics: PartnerMetrics

@dataclass
class ProgramConfig:
    tiers: Dict[str, Tier]
    rebate_bands: List[Tuple[int, float]]
    mdf_rate: float
    gm_floor_for_spa: float
    map_ratio: float = 1.0

@dataclass
class Sale:
    channel: str
    sku: str
    quantity: int
    partner_id: Optional[str] = None

@dataclass
class PartnerScore:
    score: int
    earned_rebate: float
    gating_passed: bool
    mdf_rate: float

@dataclass
class SimulationTotals:
    revenue_invoice: float
    rebates: float
    revenue_net: float
    cogs: float
    gross_margin: float
    gross_margin_pct: float
    mdf_accrual: float


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def compute_map(msrp: float, config: ProgramConfig) -> float:
    return round(msrp * config.map_ratio, 2)


def price_at_discount(msrp: float, discount: float) -> float:
    return round(msrp * (1 - discount), 2)


def gating_passed(metrics: PartnerMetrics) -> bool:
    return bool(metrics.map_compliant and metrics.data_share_on_time)


def compute_partner_score(metrics: PartnerMetrics) -> int:
    g = clamp(metrics.sell_through_growth / 0.5, 0, 1) * 25
    n = clamp(metrics.new_product_mix / 0.5, 0, 1) * 15
    m = clamp(metrics.merchandising_quality, 0, 1) * 15
    s = clamp(metrics.service_sla_score, 0, 1) * 10
    c = clamp(metrics.staff_certifications / 5, 0, 1) * 15
    a = clamp(metrics.attach_rate / 0.3, 0, 1) * 10
    p = clamp((metrics.nps + 100) / 200, 0, 1) * 10
    return int(round(g + n + m + s + c + a + p))


def earned_rebate_for_score(score: int, bands: List[Tuple[int, float]]) -> float:
    for threshold, pct in sorted(bands, key=lambda x: -x[0]):
        if score >= threshold:
            return pct
    return 0.0


def score_partner(partner: Partner, config: ProgramConfig) -> PartnerScore:
    score = compute_partner_score(partner.metrics)
    gate = gating_passed(partner.metrics)
    er = earned_rebate_for_score(score, config.rebate_bands) if gate else 0.0
    mdf = config.mdf_rate if gate else 0.0
    return PartnerScore(score=score, earned_rebate=er, gating_passed=gate, mdf_rate=mdf)


def build_price_book(items: Dict[str, Item], config: ProgramConfig) -> Dict[str, Dict[str, float]]:
    out: Dict[str, Dict[str, float]] = {}
    for tier_name, tier in config.tiers.items():
        tier_book: Dict[str, float] = {}
        for sku, item in items.items():
            tier_book[sku] = price_at_discount(item.msrp, tier.base_discount)
        out[tier_name] = tier_book
    return out


def spa_guardrail(msrp: float, cogs: float, base_discount: float, spa_extra_discount: float, expected_rebate: float, gm_floor: float) -> Tuple[bool, float, float, float]:
    total_discount = base_discount + spa_extra_discount
    total_discount = clamp(total_discount, 0.0, 0.9)
    invoice_price = msrp * (1 - total_discount)
    net_price = invoice_price * (1 - expected_rebate)
    if net_price <= 0: return False, 0.0, round(invoice_price,2), round(net_price,2)
    gm_pct = (net_price - cogs) / net_price
    return gm_pct >= gm_floor, round(gm_pct, 4), round(invoice_price, 2), round(net_price, 2)


def simulate_quarter(items: Dict[str, Item], partners: Dict[str, Partner], sales: List[Sale], config: ProgramConfig, baseline_flat_discount: float = 0.25) -> Tuple[SimulationTotals, SimulationTotals, Dict[str, PartnerScore]]:
    partner_scores: Dict[str, PartnerScore] = {pid: score_partner(p, config) for pid, p in partners.items()}
    rev_inv = reb = rev_net = cogs_total = mdf_total = 0.0
    rev_inv_base = rev_net_base = cogs_base = 0.0
    for s in sales:
        item = items[s.sku]
        if s.channel == 'DTC':
            price = compute_map(item.msrp, config)
            rev = price * s.quantity
            cost = item.cogs * s.quantity
            rev_inv += rev; rev_net += rev; cogs_total += cost
            rev_inv_base += rev; rev_net_base += rev; cogs_base += cost
        else:
            partner = partners[s.partner_id] if s.partner_id else None
            if not partner: continue
            tier = config.tiers[partner.tier]
            inv_price = price_at_discount(item.msrp, tier.base_discount)
            rev = inv_price * s.quantity
            cost = item.cogs * s.quantity
            ps = partner_scores[partner.partner_id]
            rebate_amt = rev * ps.earned_rebate
            rev_inv += rev; reb += rebate_amt; rev_net += (rev - rebate_amt); cogs_total += cost
            mdf_total += (rev - rebate_amt) * ps.mdf_rate
            base_price = price_at_discount(item.msrp, baseline_flat_discount)
            revb = base_price * s.quantity
            rev_inv_base += revb; rev_net_base += revb; cogs_base += cost
    gm = rev_net - cogs_total
    gm_pct = (gm / rev_net) if rev_net > 0 else 0.0
    gm_b = rev_net_base - cogs_base
    gm_pct_b = (gm_b / rev_net_base) if rev_net_base > 0 else 0.0
    return SimulationTotals(round(rev_inv,2), round(reb,2), round(rev_net,2), round(cogs_total,2), round(gm,2), round(gm_pct,4), round(mdf_total,2)), SimulationTotals(round(rev_inv_base,2), 0.0, round(rev_net_base,2), round(cogs_base,2), round(gm_b,2), round(gm_pct_b,4), 0.0), partner_scores
