"""Our sum for gate 1 (inputs: Anthropic 424B4, 0001628280-26-074944). Run: python3 own_sums.py
Assumes the filing's "channel partners" are the cloud marketplaces (our reading, to be fact-checked)."""
revenue_9m26 = 33.242          # $bn, nine months to 30 Sep 2026
market_share = (0.435, 0.445)  # "approximately 44%" sold through cloud marketplaces
fee_rise = (4.75, 4.85)        # "$4.8 billion increase in fees paid to channel partners"
fees_9m25 = (0.0, 0.322)       # at most all of 9M25 sales, marketing and partnerships ($322m)
low = (fee_rise[0] + fees_9m25[0]) / (market_share[1] * revenue_9m26)
high = (fee_rise[1] + fees_9m25[1]) / (market_share[0] * revenue_9m26)
print(f"fee as a share of marketplace sales: {low:.0%} to {high:.0%}")
