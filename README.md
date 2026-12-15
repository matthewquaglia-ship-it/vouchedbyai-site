# vouchedbyai-site
Vouched By AI website (vouchedbyai.com)

## Prices

Prices come from the report server's price list (`/prices.json`, edited at `/admin/prices`).
`prices.json` here is the latest copy. `.github/workflows/prices.yml` runs hourly, and straight
away when the server asks: it fetches `PRICES_URL` (a repository variable, set once the server
is live), then `tools/apply_prices.py` writes the prices, sale banner, crossed-out prices and
Buy links into the pages as plain text. Don't hand-edit text inside the price markers.
