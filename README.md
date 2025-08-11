Channel Pricing Engine

Purpose

- Framework and demo for a reseller pricing program with tiers, earned rebates, MAP gating, MDF accruals, and margin guardrails. Includes a runnable simulation that compares the new model to a flat 25% discount baseline and shows price books, rebates, MDF, and SPA guardrails.

Quick start

1) Requires Python 3.10+
2) Run: `python3 main.py`

What it does

- Builds tiered price books.
- Scores partner value and assigns earned rebate bands (0–10%) gated by MAP/data compliance.
- Calculates MDF accruals.
- Simulates a quarter of sales across DTC and resellers.
- Compares margin vs a legacy flat 25% discount baseline.
- Validates Special Price Agreement (SPA) requests against a minimum gross margin floor.

Files

- `main.py`: entrypoint that runs the demo and prints results.
- `channel_pricing_engine/engine.py`: core pricing and scoring logic.
- `channel_pricing_engine/demo_data.py`: sample items, tiers, partners, and transactions used by the demo.

Customize

- Edit `channel_pricing_engine/demo_data.py` to match your items, costs, tiers, and partner metrics.
- Adjust guardrails and rebate bands in `channel_pricing_engine/engine.py` under `ProgramConfig`.
