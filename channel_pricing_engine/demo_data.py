from .engine import Item, Partner, PartnerMetrics, Tier, ProgramConfig, Sale

def sample_items():
    return {
        'CORE-100': Item(sku='CORE-100', name='Core Unit', msrp=100.0, cogs=50.0),
        'PRO-200': Item(sku='PRO-200', name='Pro Unit', msrp=200.0, cogs=110.0),
        'ACC-30': Item(sku='ACC-30', name='Accessory', msrp=30.0, cogs=12.0),
    }

def sample_config():
    tiers = {
        'Registered': Tier(name='Registered', base_discount=0.15),
        'Authorized': Tier(name='Authorized', base_discount=0.18),
        'Silver': Tier(name='Silver', base_discount=0.22),
        'Gold': Tier(name='Gold', base_discount=0.24),
        'Platinum': Tier(name='Platinum', base_discount=0.26),
    }
    rebate_bands = [
        (90, 0.03),
        (75, 0.02),
        (60, 0.01),
        (0, 0.00),
    ]
    return ProgramConfig(tiers=tiers, rebate_bands=rebate_bands, mdf_rate=0.02, gm_floor_for_spa=0.28, map_ratio=1.0)

def sample_partners():
    return {
        'RSL-LOW': Partner(partner_id='RSL-LOW', name='Reseller Low', tier='Registered', metrics=PartnerMetrics(sell_through_growth=-0.05, new_product_mix=0.10, merchandising_quality=0.40, service_sla_score=0.60, staff_certifications=1, attach_rate=0.05, nps=10, map_compliant=False, data_share_on_time=False)),
        'RSL-MID': Partner(partner_id='RSL-MID', name='Reseller Mid', tier='Silver', metrics=PartnerMetrics(sell_through_growth=0.15, new_product_mix=0.25, merchandising_quality=0.70, service_sla_score=0.80, staff_certifications=3, attach_rate=0.15, nps=40, map_compliant=True, data_share_on_time=True)),
        'RSL-TOP': Partner(partner_id='RSL-TOP', name='Reseller Top', tier='Gold', metrics=PartnerMetrics(sell_through_growth=0.35, new_product_mix=0.60, merchandising_quality=0.95, service_sla_score=0.95, staff_certifications=6, attach_rate=0.35, nps=70, map_compliant=True, data_share_on_time=True)),
    }

def sample_sales():
    sales = []
    sales += [Sale(channel='DTC', sku='CORE-100', quantity=40)]
    sales += [Sale(channel='DTC', sku='ACC-30', quantity=20)]
    sales += [Sale(channel='DTC', sku='PRO-200', quantity=10)]
    for sku, qty in [('CORE-100',50),('ACC-30',30),('PRO-200',5)]:
        sales.append(Sale(channel='RESELLER', sku=sku, quantity=qty, partner_id='RSL-LOW'))
    for sku, qty in [('CORE-100',70),('ACC-30',40),('PRO-200',20)]:
        sales.append(Sale(channel='RESELLER', sku=sku, quantity=qty, partner_id='RSL-MID'))
    for sku, qty in [('CORE-100',100),('ACC-30',50),('PRO-200',40)]:
        sales.append(Sale(channel='RESELLER', sku=sku, quantity=qty, partner_id='RSL-TOP'))
    return sales
